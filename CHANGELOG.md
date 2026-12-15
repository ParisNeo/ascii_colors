# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

# 0.13.7 - Unreleased

- feat(logging): change default global level to INFO (was WARNING since 0.8.0)
- docs: overhaul documentation suite (index, api, tui, guides) and add TUI + TUI charts + Pen editor documentation
- docs: publish Sphinx site to https://parisneo.github.io/ascii_colors/ via GitHub Pages workflow

## [2026-12-15 04:06]

- Fixing incomplete header comment in `__init__.py` and updating documentation reference.

## [2026-12-14 10:01]

- `Update TUI core and widget components, adjust demo script, and increment version in pyproject.toml to v0.13.11.`

## [2026-11-17 02:02]

- git commit -m "Add basic widget support and update imports for TUI framework"

## [2026-11-16 17:01]

- `Fix terminal escape sequence handling in console.py: improve clarity for box-drawing and rule characters, add horizontal rule character guards for proper alignment`

## [2026-11-15 21:12]

- feat: rich console: update convenience functions & imports

## [2026-11-15 21:09]

- Fixing content import and consolidating imports for `ascii_colors.rich`

## 0.13.6

- feat(tui): add Tabs, ScrollView, Divider widgets and modal overlay support (App.push_modal/pop_modal)
- feat(tui): add Sparkline, BarChart and BigValue chart widgets
- feat(tui): add Spinner frame presets (DOTS, LINE, ARROW, BLOCK)

## 0.13.5

- feat(rich): expose Text, Columns, Rule, Status, Markdown, Syntax and Live at the top level for rich-style imports
- feat(rich): add Text.plain / Text.assemble compatibility helpers

## 0.13.4

- feat(tui): introduce Table widget with header row, per-column alignment, scrollbar and on_select callback
- feat(tui): add StatusBar and Checkbox widgets

## 0.13.3

- feat(tui): introduce TextInput widget with cursor, horizontal scrolling and on_submit callback
- feat(tui): add Button widget with focus styling and ENTER/SPACE activation

## 0.13.2

- feat(tui): introduce App event loop with alternate screen, background render thread, focus cycling and Ctrl+C/Ctrl+Q interception on Windows
- feat(tui): add ScreenBuffer/ScreenRenderer with diff-based row repainting and wide-character aware cell placement
- feat(tui): add BORDERS registry (simple, rounded, heavy, double, ascii, dots, block) and border-preset helpers

## 0.13.1

- feat(tui): add VBox, HBox, Box and Label widgets as the first members of the new TUI framework
- feat(examples): add TUI task manager, dashboard and charts demos under examples/tui/

## 0.13.0

- feat: introduce the ascii_colors.tui subpackage (curses-style, dependency-free TUI framework)
- feat: rename compat modules to drop the _compat suffix; questionary/rich become top-level submodules

## 0.12.4

- feat(logging): add FolderRouterHandler for per-logger file routing
- feat(logging): extend basicConfig with log_folder_mode, log_folder_maxBytes and log_folder_backupCount
- feat(logging): add file_maxBytes and file_backupCount kwargs to basicConfig
- feat(examples): add examples/pen/ — a full terminal text editor built on ascii_colors.tui

## 0.12.3 - 2026-08-24 23:48

- chore: bump version to 0.12.3

## [2026-08-24 11:59]

- chore(project): bump version to 0.12.2

## [2026-08-24 08:13]

- feat(menu): add custom exit_text option and unify back/quit handling

## [2026-08-21 15:02]

- fix(core): track line start state to prevent box-drawing character misalignment

## [2026-08-18 09:26]

- fix(core): update table rendering and bump version to 0.12.1

## [2026-08-18 08:23]

- refactor(rich): improve console markup handling and enhance panel content types

## [2026-08-07 23:44]

- feat(menu): update menu and console configuration

## [2026-08-05 17:18]

- refactor(ascii_colors): clean up logging and improve menu module imports

## [2026-07-16 05:49]

- feat(core): add gray and lightgray color methods

## [2026-06-15 01:11]

- feat(logging): add dual console logging to basicConfig

## [2026-06-15 01:11]

- feat(logging): add dual console logging to basicConfig

## [2026-06-01 22:44]

- feat: add purple color support

## [2026-03-15 00:54]

- feat: add `dim` style method and bump version to 0.11.21

## [2026-03-09 00:54]

- refactor: update version to 0.11.20 with minor console/content fixes

## [2026-03-07 21:55]

- refactor(questionary): standardize PromptText naming and enhance autocomplete

## [2026-03-01 15:01]

- feat: expose context management methods at module level

## [2026-02-23 02:38]

- refactor: improve logging thread safety and Rich component rendering

## [2026-02-18 02:58]

- feat(rich): add Live display refresh rate and Panel text stripping

## [2026-02-16 02:08]

- feat(logging): add logging compatibility layer with rich terminal support

## [2026-02-13 15:38]

- chore(release): bump version to 0.11.11 with docs cleanup and threading fix

## [2026-02-13 15:38]

- docs: remove usage guide and restructure documentation

## [2026-02-13 14:35]

- feat(rich): add Rich-style panel rendering with multi-line support

## [2026-02-13 13:58]

- chore: bump version to 0.11.10 and clean up formatting

## [2026-02-12 08:37]

- refactor!: rename compatibility modules and remove _compat suffix

## [2026-02-10 13:48]

- refactor: Simplify library structure and overhaul documentation

## [0.11.1] - 2025-05-02

### Added
*   **`Menu.add_choices()`:** Added a convenience method to the `Menu` class to add multiple choice items from a list of (text, value) tuples, useful for select modes.

## [0.11.0] - 2025-04-28

*(No unique public changes noted compared to previous documented versions)*

### Added
*   **`ASCIIColors.confirm()`:** Added a static utility method to ask yes/no questions interactively, handling defaults and input validation. Uses direct printing.
*   **`ASCIIColors.prompt()`:** Added a static utility method to get text input from the user with a styled prompt. Uses direct printing.
*   Added tests for `confirm` and `prompt` methods.
*   Added documentation for `confirm` and `prompt` to README, usage guide, and API reference.

### Changed
*   Now `add_action` can also receive an optional `item_color` to set the item color in the menu.

## [0.10.0] - 2025-04-28

### Added
*   **Interactive `Menu` Class:** Introduced `ascii_colors.Menu` for creating interactive, styled command-line menus featuring:
    *   **Arrow Key Navigation:** Use Up/Down arrows to navigate items.
    *   **Enter Selection:** Select items using the Enter key.
    *   Automatic 'Back'/'Quit' options.
    *   Customizable styling for title, items, selection, and prompt using `ASCIIColors`.
    *   Option to hide the cursor during interaction.
    *   Error handling for actions.
*   Added `Menu` demonstration to the `if __name__ == "__main__":` block in `__init__.py`.
*   Added `Menu` tests to `tests/test_ascii_colors.py` (mocking terminal input).
*   Added `Menu` documentation to `usage.rst` and `api.rst`.
*   Added internal `_get_key()` helper for cross-platform single-character input reading.
*   Added necessary imports (`platform`, `msvcrt`, `termios`, `tty`).

### Changed
*   **Menu Input:** Replaced previous number/letter key selection in `Menu` with arrow key navigation and Enter selection. Removed `key` parameter from `add_action` and `add_submenu`.

### Fixed
*   Improved cleanup logic in `if __name__ == "__main__"` block to attempt removal of specific test files.

## [0.9.0] - 2025-04-27  <!-- Corrected date typo -->

### Added
*   **`ProgressBar`:** Introduced a thread-safe, customizable progress bar utility (`ascii_colors.ProgressBar`) mimicking the `tqdm` interface (iterable wrapping, context manager). Supports ANSI colors, styles, and different bar formats using direct terminal printing.
*   Added `shutil` usage for terminal size detection in `ProgressBar`.

### Changed
*   Updated main module docstring and README to include `ProgressBar`.
*   Added `ProgressBar` demonstration to the `if __name__ == "__main__":` block in `__init__.py`.
*   Expanded type hints in `__init__.py` for `ProgressBar`.

## [0.8.1] - 2025-04-25

### Changed
*   **Documentation Overhaul:**
    *   Rewrote and significantly expanded the Sphinx documentation.
    *   Added a clear "Core Concepts: Direct Print vs. Logging" section.
    *   Improved Quick Start guide, emphasizing the `import ascii_colors as logging` pattern.
    *   Greatly expanded the Usage Guide with examples for `basicConfig`, manual setup (multiple handlers, JSON, rotation), context management, and utilities.
    *   Added a comprehensive list of color/style constants to the Usage Guide.
    *   Updated API Reference (`api.rst`) for completeness and clarity.
    *   Configured Sphinx (`conf.py`) to use the Furo theme and read project metadata from `pyproject.toml`.
    *   Updated `README.md` to reflect documentation structure, improved examples, and added core concept explanation.
*   **Code Refinements:**
    *   Minor improvements to docstrings for clarity and consistency.
    *   Reviewed `basicConfig`, formatter, and handler logic to ensure alignment with documentation. (No significant behavior changes from 0.8.0).
*   **Project Files:**
    *   Updated `pyproject.toml` version and added `toml` to dev dependencies. Added documentation URL.
    *   Updated `README.md` with new documentation link and content.

## [0.8.0] - 2025-04-24


### Added

*   **Logging Compatibility Layer:** Introduced functions `getLogger()`, `basicConfig()`, level constants (`DEBUG`, `INFO`, etc.), `StreamHandler` alias, and `handlers` namespace to mimic the standard Python `logging` module interface.
*   Added `critical` logging level and corresponding `ASCIIColors.critical()` / `logger.critical()` methods.
*   Added `logger.exception()` method for convenience logging errors with tracebacks.
*   Added `getLevelName()` utility function.
*   Implemented `close()` method for `Handler`, `ConsoleHandler`, `FileHandler`, `RotatingFileHandler` for explicit resource cleanup.
*   Added many more color and style constants (backgrounds, dim, italic, strikethrough, etc.) to `ASCIIColors`.
*   Added direct print methods for background colors (`bg_red`, etc.) and styles (`dim`, `italic`, etc.).
*   Added `flush()` method to `FileHandler`.

### Changed

*   **Core Logging Refactor:** `ASCIIColors._log` now handles `%args` formatting and accepts `logger_name` for better compatibility and context.
*   **Formatter Enhancements:**
    *   `Formatter` now robustly supports both `%` and `{` style format strings.
    *   `Formatter` recognizes and populates standard `logging` record attributes (e.g., `levelname`, `name`, `pathname`, `lineno`, `funcName`, `asctime`).
    *   Default `Formatter` style is now `%` (was previously unspecified, implicitly `{`).
    *   Default format string when `fmt=None` is now `%(levelname)s:%(name)s:%(message)s` (matches logging more closely).
    *   `Formatter.format` logic improved for handling `{}` style and defaults.
*   **Handler Initialization:** Handlers no longer create a default `Formatter` instance if `formatter=None` is passed during initialization. Defaults are applied during `handle()` if needed.
*   **`basicConfig` Behavior:**
    *   Now manages global state (`ASCIIColors._handlers`, `_global_level`, `_basicConfig_called`) correctly.
    *   Handles `force=True` correctly, including closing old handlers.
    *   Assigns levels correctly to implicitly created handlers.
    *   Assigns the specified formatter correctly to handlers passed via the `handlers` list only if they don't have one.
*   **Default Global Level:** Changed default global log level (`ASCIIColors._global_level`) from `INFO` to `WARNING` to align with standard `logging`.
*   **Default Handler:** Auto-created default handler (if no handlers are configured and `basicConfig` not called) now defaults to `stderr` and uses `%` style formatter.
*   **`RotatingFileHandler` Logic:** Improved rotation logic (`do_rollover`) to explicitly flush and close the stream *before* filesystem operations (rename/unlink) for better reliability, especially on Windows. Changed `emit` to check rotation *after* writing.
*   **Direct Print Methods:** Clarified that `ASCIIColors.red`, `print`, etc. **bypass** the logging system entirely and print directly to the terminal. They do *not* log messages.
*   **Source Info Detection:** Improved robustness and added depth limit to stack walking for `include_source=True`.

### Fixed

*   Fixed potential deadlock in `basicConfig(force=True)` due to nested lock acquisition.
*   Fixed `NameError: name 'ascii_colors' is not defined` within `basicConfig`.
*   Fixed numerous test failures related to incorrect formatting (especially `{}` style), empty log output, incorrect level/formatter assignment in `basicConfig`, and file rotation failures.
*   Fixed `TypeError` in tests due to incorrect keyword argument (`format` instead of `formatter`).
*   Fixed incorrect assertion in tests for `logger.exception()` regarding `exc_info`.
*   Ensured `FileHandler` and subclasses correctly handle `formatter=None`.

### Deprecated

*   `ASCIIColors.set_template()` is deprecated. Use `setFormatter()` on specific handler instances instead.

## [0.7.6] - Previous Version Date *(Example)*

Standard coloring and simple logging. *(Implied baseline state before 0.8.0)*