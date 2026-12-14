
# -*- coding: utf-8 -*-
"""LOLLMS-BOT — a polished agent-launch TUI demo.

Beautiful block-art banner and mascot on top of a fast, event-driven runtime.
The banner, mascot, dividers, and every static rule are painted once; after
that, only the rows that actually change (list selections, inspector text,
status line) are re-emitted to the terminal. Idle screens cost nothing.

Run from the repository root::

    python examples/tui/tui_agent_demo.py

Click a tool or skill to inspect it, scroll either registry with the mouse
wheel, press Tab / Shift+Tab to switch lists, and Escape (or Ctrl+Q) to exit.
"""

import sys

from ascii_colors.tui import (
    App,
    AsciiArt,
    BigText,
    Box,
    Divider,
    HBox,
    Label,
    ListBox,
    StatusBar,
    VBox,
)

# Half-block mascot. All ``█``/``▀``/``▄`` cells belong to the same yellow
# family, which is why the entire face reads as one bright shape on the dark
# terminal. Painted once; the diff renderer never touches these rows again
# unless the layout itself changes (resize / focus shift).
MASCOT = [
    "        ▄▄██████████▄▄        ",
    "     ▄██████████████████▄     ",
    "   ▄███▀▀████████████▀▀███▄   ",
    "  ███▀  ▄████████████▄  ▀███  ",
    " ███   ███▀ ██████ ▀███   ███ ",
    "███    ██▀  ▄████▄  ▀██    ███",
    "███    ██   ██████   ██    ███",
    "███    ██▄  ▀████▀  ▄██    ███",
    " ███   ███▄ ██████ ▄███   ███ ",
    "  ███▄  ▀████████████▀  ▄███  ",
    "   ▀███▄▄████████████▄▄███▀   ",
    "     ▀██████████████████▀     ",
    "       ▀▀███▀    ▀███▀▀       ",
    "         ██        ██         ",
    "       ▄███▄      ▄███▄       ",
]

TOOLS = {
    "browser": "browser_back · browser_click · screenshot",
    "clarify": "clarify",
    "code": "execute_code",
    "cronjob": "cronjob",
    "delegation": "delegate_task",
    "file": "patch · read_file · search_files · write_file",
    "homeassistant": "ha_call_service · ha_get_state",
    "image_gen": "image_generate",
    "memory": "store and recall long-term facts",
    "search": "query the live web",
}

SKILLS = {
    "autonomous-ai-agents": "claude-code · codex · hermes-agent · opencode",
    "creative": "ascii-art · ascii-video · excalidraw · ideation",
    "data-science": "jupyter-live-kernel",
    "devops": "webhook-subscriptions · cron-prompt-repair",
    "email": "himalaya",
    "gaming": "minecraft-modpack-server · pokemon-player",
    "github": "codebase-inspection · github-auth · github-code-review",
    "leisure": "find-nearby",
}


def registry_items(entries):
    """Return aligned, colorized rows built once at startup (never per frame)."""
    width = max(map(len, entries))
    return [
        f"[yellow]{name:<{width}}[/yellow] [bright_black]│[/bright_black] {description}"
        for name, description in entries.items()
    ]


def _section_header(title: str) -> Divider:
    """A styled horizontal rule with the section name embedded in the middle."""
    return Divider(
        char="─",
        style="bright_yellow",
        title=f"[bold bright_yellow]{title}[/bold bright_yellow]",
    )


def build_demo():
    details = Label(
        "[dim]Click a tool or skill to inspect it · wheel to scroll · Tab switches list[/dim]",
        wrap=True,
    )
    status = StatusBar(
        left="[yellow]lollms[/yellow] [bright_black]·[/bright_black] "
             "[bright_white]ready[/bright_white]",
        right="[bright_black]Esc quit · Tab list · click select[/bright_black]",
    )

    def show(kind, entries, index):
        name = list(entries)[index]
        details.text = (
            f"[bold yellow]{kind}[/bold yellow] "
            f"[bold bright_white]{name}[/bold bright_white]  "
            f"[bright_white]{entries[name]}[/bright_white]"
        )

    tools = ListBox(
        registry_items(TOOLS),
        on_select=lambda _row, index: show("Tool", TOOLS, index),
        style="bright_white",
        selected_style="bright_yellow",
    )
    skills = ListBox(
        registry_items(SKILLS),
        on_select=lambda _row, index: show("Skill", SKILLS, index),
        style="bright_white",
        selected_style="bright_yellow",
    )

    # ``[bold bright_yellow]`` (with brackets) routes through the rich-markup
    # parser, so the banner regains its bold-yellow fill and red drop-shadow.
    # The un-bracketed form ``"bold bright_yellow"`` now works too (see
    # ``_resolve_style``), but the bracketed form is the canonical spelling.
    banner = BigText(
        "LOLLMS-BOT",
        style="[bold bright_yellow]",
        shadow=True,
        shadow_style="[red]",
    )
    mascot = AsciiArt(
        MASCOT,
        style="bright_yellow",
        char_styles={"▀": "yellow", "▄": "yellow", "█": "bright_yellow"},
        align="center",
        valign="center",
    )

    agent_info = Label(
        "[bold yellow]LoLLMs Bot[/bold yellow] "
        "[bright_black]│[/bright_black] "
        "[bright_white]v1.0 · local-first agent console[/bright_white]\n"
        "[bright_white]Tools, skills and conversations in one terminal.[/bright_white]\n"
        "[bright_cyan]Workspace: ~/lollms[/bright_cyan]\n"
        "[bright_black]Session: ready · Secure local runtime[/bright_black]",
        wrap=True,
    )
    agent_info.min_height = 4

    left = VBox(gap=0)
    left.add(mascot)
    left.add(Divider(char="╌", style="bright_black"))
    left.add(agent_info)
    left.min_width = 30
    left.flex = 0

    registry = VBox(gap=0)
    registry.add(_section_header("Available Tools"))
    registry.add(tools)
    registry.add(_section_header("Available Skills"))
    registry.add(skills)
    registry.flex = 2

    content = HBox(gap=2)
    content.add(left)
    content.add(registry)
    content.flex = 2

    details_box = Box(
        title=" ⚡ Inspector ",
        border="rounded",
        border_style="bright_yellow",
        padding=0,
    )
    details_box.add(details)
    details_box.min_height = 3
    details_box.flex = 0

    body = VBox(gap=0, pad=1)
    body.add(banner)
    body.add(Divider(char="═", style="bright_yellow"))
    body.add(content)
    body.add(details_box)
    body.add(status)

    frame = Box(border="rounded", border_style="bright_yellow", padding=0)
    frame.add(body)
    return frame, status, tools


def main() -> int:
    root, status, tools = build_demo()
    # fps=15 is plenty once the dirty-frame system is in charge; the render
    # loop wakes up only when state actually changes, and each keystroke
    # repaints just the 1–3 rows that differ.
    #
    # ``synchronized_output=False`` disables DEC mode 2026: Windows conhost
    # (and some embedded terminals) parse the ``\033[?2026h`` sequence as
    # literal text or corrupt the display. Diff rendering works perfectly
    # without it.
    app = App(fps=15.0, mouse=True, synchronized_output=False)
    app.set_root(root)
    app.focus(tools)
    try:
        app.run()
    except RuntimeError as exc:
        print(f"tui_agent_demo: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
