
# -*- coding: utf-8 -*-
"""
Screen buffer and diff-based renderer for TUI applications.

The ``ScreenBuffer`` holds a 2D grid of styled cells. ``ScreenRenderer``
compares the current buffer to the previously-drawn one and emits only the
rows that changed, using ANSI cursor addressing so we never have to clear
the whole screen between frames.

For throughput, cell writes short-circuit common ASCII values and cache
wide-char widths; ``fill`` and the renderer's snapshot avoid per-cell object
allocation on the hot path.
"""

import re
import sys
from functools import lru_cache
from typing import List, Optional, Tuple

from ascii_colors.constants import ANSI
from ascii_colors.rich.text import wcswidth

_ANSI_SGR = re.compile(r"\x1b\[([0-9;]*)m")
_ANSI_TERM = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
_ANSI_TERM_CHARS = "ABCDEFGHJKSTfmnsulh"

# Wide-character ranges that are ALWAYS 1-cell wide in every terminal we target.
# Checking these integer ranges is far cheaper than calling wcswidth per cell.
_ALWAYS_NARROW_RANGES = (
    (0x0000, 0x007F),   # ASCII
    (0x0080, 0x00FF),   # Latin-1 supplement
    (0x2500, 0x257F),   # Box Drawing (─│┌┐└┘├┤┬┴┼╭╮╰╯═║╔╗╚╝)
    (0x2580, 0x259F),   # Block Elements (█▀▄░▒▓)
    (0x25A0, 0x25FF),   # Geometric Shapes (▸◄●○■□▲▼◆◇)
    (0x2600, 0x26FF),   # Misc Symbols (☀☁☂ etc — mostly narrow)
    (0x2800, 0x28FF),   # Braille Patterns
)


@lru_cache(maxsize=512)
def _char_width_cached(char: str) -> int:
    """Cached East-Asian width lookup; hot path for widget drawing."""
    return wcswidth(char)


def char_width(char: str) -> int:
    """Return display width using cheap range shortcuts for narrow blocks."""
    n = len(char)
    if n == 0:
        return 0
    if n == 1:
        cp = ord(char)
        for lo, hi in _ALWAYS_NARROW_RANGES:
            if lo <= cp <= hi:
                return 1
    return _char_width_cached(char)


def is_wide(char: str) -> bool:
    """Fast check for East-Asian wide (2-cell) characters."""
    return char_width(char) >= 2


class Cell:
    """A single character cell with an attached SGR style prefix."""

    __slots__ = ("char", "style")

    def __init__(self, char: str = " ", style: str = ""):
        self.char = char
        self.style = style

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, Cell)
            and self.char == other.char
            and self.style == other.style
        )


class ScreenBuffer:
    """A 2D grid of styled characters."""

    def __init__(self, width: int, height: int):
        self.width = max(1, width)
        self.height = max(1, height)
        self.cells: List[List[Cell]] = [
            [Cell() for _ in range(self.width)] for _ in range(self.height)
        ]

    # ------------------------------------------------------------------ shapes
    def resize(self, width: int, height: int) -> None:
        width = max(1, width)
        height = max(1, height)
        new_cells = [[Cell() for _ in range(width)] for _ in range(height)]
        for y in range(min(height, self.height)):
            for x in range(min(width, self.width)):
                new_cells[y][x] = self.cells[y][x]
        self.width = width
        self.height = height
        self.cells = new_cells

    def clear(self) -> None:
        for row in self.cells:
            for cell in row:
                cell.char = " "
                cell.style = ""

    # --------------------------------------------------------------- primitives
    def _erase_wide_conflict(self, x: int, y: int) -> None:
        """Avoid leaving orphan wide-char halves behind when we overwrite a cell."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        cell = self.cells[y][x]
        current = cell.char
        if current == "":
            # Right half of a wide char - blank its left neighbour.
            if x > 0:
                left = self.cells[y][x - 1]
                left.char = " "
                left.style = ""
            return
        if current and is_wide(current) and x + 1 < self.width:
            right = self.cells[y][x + 1]
            if right.char == "":
                right.char = " "
                right.style = ""

    def set_cell(self, x: int, y: int, char: str, style: str = "") -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        self._erase_wide_conflict(x, y)
        cell = self.cells[y][x]
        cell.char = char
        cell.style = style

    def put(self, x: int, y: int, text: str, style: str = "") -> int:
        """Draw plain text (no embedded ANSI). Returns cells consumed."""
        if not text or not (0 <= y < self.height):
            return 0
        cx = x

        # Fast path: pure ASCII is guaranteed 1 cell/byte and needs no
        # wide-char conflict handling beyond repairing an orphan right half
        # left behind by a previously-drawn CJK char whose left neighbour we
        # now overwrite.
        if text.isascii():
            width = self.width
            row = self.cells[y]
            for ch in text:
                if cx < 0:
                    cx += 1
                    continue
                if cx >= width:
                    break
                cell = row[cx]
                prev = cell.char
                if prev == "":
                    if cx > 0:
                        row[cx - 1].char = " "
                        row[cx - 1].style = ""
                elif len(prev) == 1 and ord(prev) >= 0x1100 and cx + 1 < width:
                    if is_wide(prev):
                        row[cx + 1].char = " "
                        row[cx + 1].style = ""
                cell.char = ch
                cell.style = style
                cx += 1
            return max(0, cx - x - max(0, -x))

        consumed = 0
        for ch in text:
            cw = char_width(ch)
            if cw <= 0:
                continue
            if cx < 0:
                cx += cw
                continue
            if cx + cw > self.width:
                break
            self.set_cell(cx, y, ch, style)
            if cw >= 2 and cx + 1 < self.width:
                self.cells[y][cx + 1].char = ""
                self.cells[y][cx + 1].style = style
            cx += cw
            consumed += cw
        return consumed


    def fill(self, x: int, y: int, w: int, h: int, char: str = " ", style: str = "") -> None:
        """Fill a rectangle with a single character.

        Optimized for bulk fills (opaque box clearing). Common cases skip the
        per-cell wide-char check and only repair stray wide-char halves when
        the previous content was non-trivial.
        """
        if not char or w <= 0 or h <= 0:
            return
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        if x0 >= x1 or y0 >= y1:
            return

        # The character we're writing: pre-compute its width once.
        cw_in = char_width(char)
        is_single = cw_in == 1
        write = char
        wide_marker = "" if cw_in >= 2 else None
        for yy in range(y0, y1):
            row = self.cells[yy]
            for xx in range(x0, x1):
                cell = row[xx]
                prev = cell.char
                # Repair any wide-char fragments we're overwriting.
                if prev == "":
                    if xx > 0:
                        left = row[xx - 1]
                        left.char = " "
                        left.style = ""
                elif prev and not is_single:
                    # Only the slow path needs the width check.
                    pass
                elif prev and is_wide(prev) and xx + 1 < self.width:
                    right = row[xx + 1]
                    if right.char == "":
                        right.char = " "
                        right.style = ""
                cell.char = write
                cell.style = style
                if not is_single and xx + 1 < self.width:
                    row[xx + 1].char = ""
                    row[xx + 1].style = style

    def hline(self, x: int, y: int, w: int, char: str = "─", style: str = "") -> None:
        """Draw a horizontal line of ``char`` starting at (x, y)."""
        if w > 0 and char:
            self.put(x, y, char * w, style)

    def vline(self, x: int, y: int, h: int, char: str = "│", style: str = "") -> None:
        """Draw a vertical line of ``char`` starting at (x, y)."""
        if not (0 <= x < self.width) or not char or h <= 0:
            return
        y0 = max(0, y)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            self.set_cell(x, yy, char, style)

    def box(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        chars: dict,
        style: str = "",
    ) -> None:
        """Draw a border using a border-charset dict (see ``tui.borders``)."""
        if w < 2 or h < 2 or not chars or not chars.get("h"):
            return
        tl = chars.get("tl", "┌")
        tr = chars.get("tr", "┐")
        bl = chars.get("bl", "└")
        br = chars.get("br", "┘")
        hz = chars.get("h", "─")
        vt = chars.get("v", "│")
        right, bottom = x + w - 1, y + h - 1
        self.set_cell(x, y, tl, style)
        self.set_cell(right, y, tr, style)
        self.set_cell(x, bottom, bl, style)
        self.set_cell(right, bottom, br, style)
        for i in range(1, w - 1):
            self.set_cell(x + i, y, hz, style)
            self.set_cell(x + i, bottom, hz, style)
        for j in range(1, h - 1):
            self.set_cell(x, y + j, vt, style)
            self.set_cell(right, y + j, vt, style)

    def draw_text(
        self,
        x: int,
        y: int,
        text: str,
        style: str = "",
        max_width: Optional[int] = None,
    ) -> int:
        """Draw text with optional embedded ANSI SGR sequences."""
        if not text or not (0 <= y < self.height):
            return 0
        limit = self.width if max_width is None else min(self.width, max(0, x) + max_width)
        cx = x
        consumed = 0
        i = 0
        n = len(text)
        current_style = style

        while i < n and cx < limit:
            if text[i : i + 2] in ("\x1b[", "\033["):
                m = _ANSI_SGR.match(text, i)
                if m:
                    params = m.group(1)
                    if params in ("", "0"):
                        current_style = style
                    else:
                        current_style = current_style + m.group(0)
                    i = m.end()
                    continue
                j = i + 2
                while j < n and text[j] not in _ANSI_TERM_CHARS:
                    j += 1
                if j < n:
                    j += 1
                i = j
                continue

            ch = text[i]
            j = i + 1
            while j < n:
                nxt = text[j]
                cp = ord(nxt)
                if cp in (0xFE0E, 0xFE0F, 0x200B, 0x200C, 0x200D) or (0x0300 <= cp <= 0x036F):
                    ch += nxt
                    j += 1
                else:
                    break

            cw = char_width(ch)
            if cw <= 0:
                i = j
                continue
            if cx < 0:
                i = j
                cx += cw
                continue
            if cx + cw > limit:
                break
            self.set_cell(cx, y, ch, current_style)
            if cw >= 2 and cx + 1 < self.width:
                self.cells[y][cx + 1].char = ""
                self.cells[y][cx + 1].style = current_style
            cx += cw
            consumed += cw
            i = j

        return consumed

    # -------------------------------------------------------- wrapped drawing
    @staticmethod
    def width_of(text: str) -> int:
        """Return visible width of ``text`` (ANSI codes stripped)."""
        return wcswidth(_ANSI_TERM.sub("", text))

    def _styled_cells(self, text: str, base_style: str = ""):
        """Tokenize styled text into ``(char, width, style)`` triples."""
        result: List[Tuple[str, int, str]] = []
        current_style = base_style
        i = 0
        n = len(text)
        while i < n:
            if text[i : i + 2] in ("\x1b[", "\033["):
                m = _ANSI_SGR.match(text, i)
                if m:
                    params = m.group(1)
                    if params in ("", "0"):
                        current_style = base_style
                    else:
                        current_style = current_style + m.group(0)
                    i = m.end()
                    continue
                j = i + 2
                while j < n and text[j] not in _ANSI_TERM_CHARS:
                    j += 1
                if j < n:
                    j += 1
                i = j
                continue
            ch = text[i]
            j = i + 1
            while j < n:
                nxt = text[j]
                cp = ord(nxt)
                if cp in (0xFE0E, 0xFE0F, 0x200B, 0x200C, 0x200D) or (0x0300 <= cp <= 0x036F):
                    ch += nxt
                    j += 1
                else:
                    break
            cw = char_width(ch)
            if cw > 0:
                result.append((ch, cw, current_style))
            i = j
        return result

    def draw_wrapped(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        text: str,
        style: str = "",
        align: str = "left",
    ) -> int:
        """Word-wrap styled text inside the rectangle (x, y, w, h)."""
        if w <= 0 or h <= 0 or not text:
            return 0
        cells = self._styled_cells(text, style)
        if not cells:
            return 0

        lines: List[List[Tuple[str, int, str]]] = []
        current: List[Tuple[str, int, str]] = []
        current_w = 0

        def newline():
            nonlocal current, current_w
            lines.append(current)
            current = []
            current_w = 0

        i = 0
        n_cells = len(cells)
        while i < n_cells:
            ch, cw, st = cells[i]
            if ch == "\n":
                newline()
                i += 1
                continue
            if ch in (" ", "\t"):
                if current:
                    current.append((" ", 1, st))
                    current_w += 1
                i += 1
                continue
            word: List[Tuple[str, int, str]] = []
            word_w = 0
            while i < n_cells and cells[i][0] not in (" ", "\t", "\n"):
                word.append(cells[i])
                word_w += cells[i][1]
                i += 1
            if current and current_w + word_w > w:
                newline()
            for c, cw_, st_ in word:
                if current_w + cw_ > w and current:
                    newline()
                current.append((c, cw_, st_))
                current_w += cw_

        if current:
            lines.append(current)

        drawn = 0
        for row_idx, line in enumerate(lines[:h]):
            line_w = sum(cw for _, cw, _ in line)
            if align == "center":
                start_x = x + max(0, (w - line_w) // 2)
            elif align == "right":
                start_x = x + max(0, w - line_w)
            else:
                start_x = x
            cx = start_x
            for ch, cw, st in line:
                if cx + cw > x + w:
                    break
                self.set_cell(cx, y + row_idx, ch, st)
                if cw >= 2 and cx + 1 < x + w:
                    self.cells[y + row_idx][cx + 1].char = ""
                    self.cells[y + row_idx][cx + 1].style = st
                cx += cw
            drawn += 1
        return drawn

    # -------------------------------------------------------------------- rows
    def render_rows(self) -> List[str]:
        """Produce one ANSI-encoded string per row (self-contained).

        Only cells whose style is a valid ANSI SGR sequence are emitted with
        that style. Anything else (a color *name* like ``"cyan"``, a stray
        markup fragment, a typo) is treated as "no style" so raw text like
        ``cyan`` can never leak onto the screen via the row serializer.
        """
        rows: List[str] = []
        for row in self.cells:
            parts: List[str] = []
            current_style = ""
            for cell in row:
                if cell.char == "":
                    continue
                cell_style = cell.style
                if cell_style and not cell_style.startswith("\x1b"):
                    cell_style = ""
                if cell_style != current_style:
                    if current_style:
                        parts.append(ANSI.color_reset)
                    if cell_style:
                        parts.append(cell_style)
                    current_style = cell_style
                parts.append(cell.char)
            if current_style:
                parts.append(ANSI.color_reset)
            rows.append("".join(parts))
        return rows


class ScreenRenderer:
    """Write terminal-friendly, synchronized screen updates.

    Rendering happens at span granularity instead of repainting every changed
    row in full. DEC mode 2026 brackets each frame on supporting terminals, so
    a frame is presented atomically and does not visibly tear while several
    spans are being updated.
    """

    def __init__(self, stream=None, *, synchronized_output: bool = True):
        self.stream = stream or sys.stdout
        self.synchronized_output = synchronized_output
        self._prev_cells: List[List[Tuple[str, str]]] = []

    def set_stream(self, stream) -> None:
        self.stream = stream
        self._prev_cells = []

    @staticmethod
    def _snapshot(buffer: ScreenBuffer) -> List[List[Tuple[str, str]]]:
        # Tuples are cheaper to compare than Cell objects and don't allocate
        # 6300+ throwaway objects on every dirty frame.
        return [
            [(cell.char, cell.style) for cell in row]
            for row in buffer.cells
        ]

    def _encode_span(
        self,
        row: List[Cell],
        start: int,
        end: int,
    ) -> str:
        """Encode ``row[start:end]`` without leaking non-ANSI style names."""
        parts: List[str] = []
        current_style = ""
        for cell in row[start:end]:
            char = cell.char
            if char == "":
                continue
            style = cell.style
            if style != current_style:
                if style and not style.startswith("\x1b"):
                    style = ""
                if current_style:
                    parts.append(ANSI.color_reset)
                if style:
                    parts.append(style)
                current_style = style
            parts.append(char)
        if current_style:
            parts.append(ANSI.color_reset)
        return "".join(parts)

    def draw(self, buffer: ScreenBuffer, force: bool = False) -> None:
        """Snapshot + diff paint the buffer (compatibility entry point)."""
        self.draw_snapshot(self._snapshot(buffer), force=force)


    def draw_snapshot(
        self,
        snapshot: List[List[Tuple[str, str]]],
        force: bool = False,
    ) -> None:
        """Paint a pre-built ``(char, style)`` snapshot with per-row positioning.

        Every changed row is emitted as ``\\033[<row>;1H`` followed by its
        encoded content. Nothing relies on ``\\n`` / ``\\r\\n`` newlines or on
        terminal auto-wrap behaviour, which is critical because:

        * Filling a row to its exact width places the cursor at the *next*
          row when DEC auto-wrap is enabled; a subsequent newline would
          then skip a row and shift all content down.
        * Some terminals do not reset the column on ``\\n`` alone.

        Explicit cursor addressing removes both hazards at the cost of one
        short escape per changed row — which is negligible.
        """
        prev = self._prev_cells
        height = len(snapshot)
        shape_changed = (
            len(prev) != height
            or any(
                len(previous) != len(current)
                for previous, current in zip(prev, snapshot)
            )
        )
        repaint_all = force or shape_changed or not prev

        # Cell-level diffing.  Row-level diffing re-emitted the whole row
        # whenever a single cell changed (spinner tick, cursor blink, one
        # keystroke), producing needless output and visible flicker.  Here
        # we compute the minimal changed column span per row and repaint
        # only that slice.
        row_spans = [None] * height
        if not repaint_all:
            any_changed = False
            for y in range(height):
                if y >= len(prev):
                    row_spans[y] = (0, len(snapshot[y]))
                    any_changed = True
                    continue
                a = prev[y]
                b = snapshot[y]
                if a == b:
                    continue
                any_changed = True
                n = min(len(a), len(b))
                start = 0
                while start < n and a[start] == b[start]:
                    start += 1
                end = n
                while end > start and a[end - 1] == b[end - 1]:
                    end -= 1
                if len(a) != len(b):
                    # Width change: extend the span so any stale tail cells
                    # (or newly added columns) are repainted / blanked.
                    start = min(start, n)
                    end = max(len(a), len(b))
                row_spans[y] = (start, end)
            if not any_changed:
                self._prev_cells = snapshot
                return

        out: List[str] = []
        if repaint_all:
            # Clear the whole screen first so stale cells from a previous
            # layout can never leak through, then position explicitly per row.
            out.append("\033[2J")

        for y in range(height):
            if repaint_all:
                out.append(f"\033[{y + 1};1H")
                out.append(self._encode_row(snapshot[y], None, True))
                continue
            span = row_spans[y]
            if span is None:
                continue
            start, end = span
            if start >= end:
                continue
            row = snapshot[y]
            if end > len(row):
                # Shrunk row: pad with blank cells so the tail is cleared.
                row = row + [(" ", "")] * (end - len(row))
            if start == 0 and end == len(row):
                out.append(f"\033[{y + 1};1H")
                out.append(self._encode_row(row, None, True))
            else:
                # Reset SGR so a mid-line span never inherits a leftover
                # style from the previous frame's output.
                out.append("\033[0m")
                out.append(f"\033[{y + 1};{start + 1}H")
                out.append(self._encode_cells(row, start, end))

        self._prev_cells = snapshot
        if self.synchronized_output:
            self.stream.write("\033[?2026h")
        self.stream.write("".join(out))
        if self.synchronized_output:
            self.stream.write("\033[?2026l")
        try:
            self.stream.flush()
        except Exception:
            pass


    def _encode_row(
        self,
        row: List[Tuple[str, str]],
        previous: Optional[List[Tuple[str, str]]],
        repaint_all: bool,
    ) -> str:
        """Encode one row. If a row is mostly changed we emit it whole (one
        cursor move per row); for sparse changes we keep the column-level
        compression at the cost of intra-row cursor moves."""
        width = len(row)
        if repaint_all or previous is None:
            return self._encode_cells(row, 0, width)

        changed: List[int] = []
        for x in range(width):
            if x >= len(previous) or row[x] != previous[x]:
                changed.append(x)
        if not changed:
            # Row is unchanged but caller asked for a contiguous block; emit
            # the row's current cells so the stream stays contiguous.
            return self._encode_cells(row, 0, width)

        # Sparse case: encode compressed spans.
        cells = row  # for readability

        # Decide between "rewrite whole row" and "sparse spans". Rule of
        # thumb: if >30% of cells changed, rewriting the row is cheaper than
        # 5+ cursor-move sequences.
        if len(changed) * 3 >= width * 2:
            return self._encode_cells(row, 0, width)

        parts: List[str] = []
        spans: List[Tuple[int, int]] = []
        start = end = changed[0]
        for x in changed[1:]:
            if x - end <= 12:
                end = x
            else:
                spans.append((start, end))
                start = end = x
        spans.append((start, end))
        for s, e in spans:
            parts.append(f"\033[{s + 1}G")
            parts.append(self._encode_cells(row, s, e + 1))
        return "".join(parts)

    def _encode_cells(
        self,
        row: List[Tuple[str, str]],
        start: int,
        end: int,
    ) -> str:
        parts: List[str] = []
        current_style = ""
        for idx in range(start, min(end, len(row))):
            char, style = row[idx]
            if char == "":
                continue
            if style != current_style:
                if style and not style.startswith("\x1b"):
                    style = ""
                if current_style:
                    parts.append(ANSI.color_reset)
                if style:
                    parts.append(style)
                current_style = style
            parts.append(char)
        if current_style:
            parts.append(ANSI.color_reset)
        return "".join(parts)

    def clear_screen(self) -> None:
        self.stream.write("\033[2J\033[H")
        self.stream.flush()
        self._prev_cells = []

    def move_to(self, x: int, y: int) -> None:
        self.stream.write(f"\033[{y + 1};{x + 1}H")
        self.stream.flush()

    def hide_cursor(self) -> None:
        self.stream.write("\033[?25l")
        self.stream.flush()

    def show_cursor(self) -> None:
        self.stream.write("\033[?25h")
        self.stream.flush()
