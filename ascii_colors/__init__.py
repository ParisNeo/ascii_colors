# -*- coding: utf-8 -*-
"""
ascii_colors: A Python library for rich terminal output with advanced logging features.

This module is the public entry point of the ``ascii_colors`` package. It re-exports a
curated, stable API from the internal submodules so users can rely on a single import
surface::

    from ascii_colors import ASCIIColors, trace_exception, rich, questionary

The exported surface is organized into the following functional groups:

Quick / Direct API
    - ``ASCIIColors``: Static-style helper class for colored terminal output
      (``print``, ``print_warning``, ``print_error``, ``success``, ``info``, ``table``,
      cursor control, etc.). Supports 24-bit truecolor and a rich set of style flags.
    - ``strip_ansi``: Remove ANSI escape sequences from a string.

Logging System
    - ``LogLevel``: Enum of standard log levels.
    - ``getLogger`` / ``basicConfig`` / ``shutdown``: ``logging``-module-compatible helpers.
    - ``Formatter`` / ``JSONFormatter``: Text and structured JSON formatters.
    - ``Handler`` / ``ConsoleHandler`` / ``StreamHandler`` / ``FileHandler`` /
      ``RotatingFileHandler`` / ``FolderRouterHandler``: Composable output handlers.
    - ``trace_exception`` / ``get_trace_exception``: Render (and optionally log) a
      formatted, colorized traceback for an exception.
    - ``set_context`` / ``clear_context`` / ``context`` / ``get_thread_context``:
      Thread-local structured-logging context propagation.

Progress & Menus
    - ``ProgressBar``: In-place progress bar rendering.
    - ``Menu`` / ``MenuItem``: Simple interactive terminal menus.

Questionary Compatibility (``questionary``)
    - ``questionary``: A module-like proxy exposing ``Text``, ``Password``, ``Confirm``,
      ``Select``, ``Checkbox``, ``Autocomplete``, ``Form``, ``Validator`` and their
      lower-case function aliases, mirroring the ``questionary`` library API.

Rich Compatibility (``rich``)
    - ``rich``: A module-like proxy exposing the ``ascii_colors.rich`` re-implementations
      of ``rich`` primitives (``Text``, ``Panel``, ``Table``, ``Tree``, ``Syntax``,
      ``Markdown``, ``Live``, ``Status``, ``Prompt``, ...).
    - ``rich_print`` / ``rich_log`` / ``rich_rule`` / ``rich_prompt``: Convenience
      functions for the most common rich operations.

See ``README.md`` for a guided tour and complete usage examples.
"""

from ascii_colors.constants import (
    LogLevel, CRITICAL, ERROR, WARNING, INFO, DEBUG, NOTSET
)
from ascii_colors.utils import strip_ansi, get_trace_exception
from ascii_colors.formatters import Formatter, JSONFormatter
from ascii_colors.handlers import (
    Handler, ConsoleHandler, StreamHandler, FileHandler, RotatingFileHandler, FolderRouterHandler, handlers
)
from ascii_colors.core import ASCIIColors
from ascii_colors.progress import ProgressBar
from ascii_colors.menu import Menu, MenuItem

# Expose context methods at module level for convenience
set_context = ASCIIColors.set_context
clear_context = ASCIIColors.clear_context
context = ASCIIColors.context
get_thread_context = ASCIIColors.get_thread_context

# Logging compatibility
from ascii_colors.logging import (
    getLogger, basicConfig, shutdown, _logger_cache, _AsciiLoggerAdapter
)

# Questionary compatibility (interactive prompts)
# Note: Text here is PromptText (question input), not rich.Text (styled text)
from ascii_colors.questionary import (
    # Classes
    PromptText,  # The actual class, renamed to avoid conflict with rich.Text
    Password, Select, Checkbox, Autocomplete, 
    Form, Validator, ValidationError,
    # Functions
    password, confirm, select, checkbox, autocomplete, form, ask,
)

# Rich library compatibility (new!)
from ascii_colors.rich import (
    # Core classes
    Console, Text as RichText, Style, Renderable, ConsoleOptions, Measurement,
    Prompt, Confirm,
    # Layout
    Panel, Padding, Columns, Rule,
    # Data display
    Table, Tree,
    # Content
    Syntax, Markdown,
    # Live display
    Live, Status,
    # Enums & Presets
    BoxStyle, box,
    # Default instances
    rich,
    # Convenience functions
    print as rich_print,
    log as rich_log,
    rule as rich_rule,
    prompt as rich_prompt,
)

from ascii_colors.rich.text import Text

# Create questionary module alias for drop-in replacement
class _QuestionaryModule:
    """Module-like proxy emulating the public ``questionary`` module API.

    This lets users who depend on ``questionary`` switch to ``ascii_colors`` with a
    drop-in import::

        from ascii_colors import questionary
        answer = questionary.select("Pick one", choices=["a", "b"]).ask()

    The real classes/functions are imported lazily inside ``__init__`` to avoid
    circular-import problems at package load time.
    """
    def __init__(self):
        # Import here to avoid circular imports
        from ascii_colors.questionary import PromptText, Password, Confirm, Select, Checkbox, Autocomplete, Form, Validator, ValidationError, text, password, confirm, select, checkbox, autocomplete, form, ask
        
        # Use PromptText as Text for questionary API compatibility
        self.Text = PromptText
        self.Password = Password
        self.Confirm = Confirm
        self.Select = Select
        self.Checkbox = Checkbox
        self.Autocomplete = Autocomplete
        self.Form = Form
        self.Validator = Validator
        self.ValidationError = ValidationError
        # Function aliases
        self.text = text
        self.password = password
        self.confirm = confirm
        self.select = select
        self.checkbox = checkbox
        self.autocomplete = autocomplete
        self.form = form
        self.ask = ask  # alias
    
    def __getattr__(self, name):
        # Forward any other attribute access
        raise AttributeError(f"questionary has no attribute '{name}'")

# Create singleton instance
questionary = _QuestionaryModule()


def trace_exception(ex: BaseException, enhanced: bool = False, max_width: int = None) -> None:
    """Log a formatted, colorized traceback for an exception via the internal logger.

    The traceback is rendered through :func:`get_trace_exception` and then emitted at
    ``ERROR`` level, so it flows through whatever handlers are configured (console,
    file, JSON, ...). This is the ergonomic one-liner to call from an ``except`` block.

    Args:
        ex: The exception instance to render.
        enhanced: When ``True``, request the richer ``get_trace_exception`` rendering
            (extra frames/context). Defaults to ``False``.
        max_width: Optional maximum line width for wrapping the rendered traceback.
            ``None`` lets the formatter decide.
    """
    formatted = get_trace_exception(ex, enhanced=enhanced, max_width=max_width)
    ASCIIColors._log(LogLevel.ERROR, formatted, (), exc_info=None, logger_name='trace_exception')


__all__ = [
    # Core
    "ASCIIColors", "LogLevel", "Formatter", "JSONFormatter", "Handler",
    "ConsoleHandler", "StreamHandler", "FileHandler", "RotatingFileHandler",
    "FolderRouterHandler", "handlers", "ProgressBar", "Menu", "MenuItem",
    # Context management
    "set_context", "clear_context", "context", "get_thread_context",
    # Logging compat
    "getLogger", "basicConfig", "shutdown", "trace_exception", 
    "strip_ansi", "get_trace_exception",
    "CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET",
    "_logger_cache", "_AsciiLoggerAdapter",
    # Questionary compat
    "questionary",  # Module-like object for `from ascii_colors import questionary`
    "PromptText",  # Explicit name for questionary text input class
    "Password", "Select", "Checkbox", 
    "Autocomplete", "Form", "Validator", "ValidationError",
    "text", "password", "confirm", "select", "checkbox", "autocomplete", 
    "form", "ask",
    # Rich compat (new!)
    "rich",  # Module-like object for `from ascii_colors import rich`
    "Console", "Style", "Renderable", "ConsoleOptions", "Measurement",
    "Prompt", "Confirm",
    "Panel", "Padding", "Columns", "Rule",
    "Table", "Tree",
    "Syntax", "Markdown",
    "Live", "Status",
    "BoxStyle", "box",
    "rich_print", "rich_log", "rich_rule", "rich_prompt", # Convenience functions
    # Aliases to avoid name conflicts
    "RichText",
]
