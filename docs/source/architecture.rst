
Architecture & Concepts
========================

This page explains how the major subsystems of ``ascii_colors`` fit together, so
you can pick the right tool and extend the library confidently.

Design Goals
------------

``ascii_colors`` is built around four principles:

1. **Fast by default.** Coloring is a pure string transformation with no I/O.
2. **Composable.** Styling, prompts, TUI, and logging can be used independently or together.
3. **Graceful degradation.** When a terminal lacks truecolor or Unicode support,
   output silently falls back to the widest supported format.
4. **Zero mandatory dependencies.** The core works anywhere; optional features
   only unlock optional integrations.

Layered View
------------

The package is organized into layers, from lowest to highest:

.. code-block:: text

    ┌───────────────────────────────────────────────────────┐
    │  High-level: TUI toolkit, prompt system, rich-style   │
    ├───────────────────────────────────────────────────────┤
    │  Mid-level: async logger, handlers, progress          │
    ├───────────────────────────────────────────────────────┤
    │  Core: formatting engine, color conversion, tags      │
    ├───────────────────────────────────────────────────────┤
    │  Foundation: ANSI constants, capability detection     │
    └───────────────────────────────────────────────────────┘

**Foundation layer** (``constants.py``, parts of ``core.py``) holds the ANSI
color tables and detects what the current terminal supports (colors, Unicode,
cursor control). Every higher layer queries it.

**Core layer** (``core.py``, ``formatters.py``) turns a color/style specification
into an ANSI escape sequence and parses bracketed tags like ``[bold red]``.

**Mid-level layer** adds output destinations and background work. ``handlers.py``
routes formatted strings to stdout, files, or custom sinks; ``logging/`` wraps
handlers in an asynchronous, thread-safe logger.

**High-level layer** (``rich/``, ``questionary/``, ``tui/``) builds user-facing
experiences: styled objects, interactive prompts, and reactive applications.

Data Flow of a Styled String
----------------------------

.. code-block:: text

    input string ──► tag parser ──► style resolver ──► ANSI encoder ──► output
      [bold red]Hi[/]        │            │                 │
                              ▼            ▼                 ▼
                        (tags)      (color + effects)   (escape codes)

1. The **tag parser** (``formatters.parse_tags``) scans for bracketed style tags.
2. The **style resolver** maps names like ``red`` or ``#FF8800`` to RGB tuples.
3. The **ANSI encoder** (``core``) writes the correct escape sequence for the
   detected terminal capability.
4. The result is emitted through a **handler** to the chosen destination.

Color Model
-----------

Colors are represented internally as RGB tuples and rendered to the best format
the terminal supports:

.. code-block:: python

    from ascii_colors import _parse_color  # internal helper, illustrative

    print(_parse_color("red"))        # named
    print(_parse_color("#FF8800"))    # hex
    print(_parse_color("rgb(255,136,0)"))  # functional

When truecolor is unavailable, ``ascii_colors`` reduces to the nearest 256-color
or 16-color value, preserving as much fidelity as possible.

Terminal Capability Detection
-----------------------------

Capability checks live in ``core.py``. They answer questions such as:

* Does this stream support color? (respects ``NO_COLOR`` and ``TERM=dumb``)
* Can it render truecolor (24-bit)?
* Are Unicode box-drawing characters safe to use?

Use these checks when writing code that must behave correctly on minimal
terminals, CI logs, or redirected pipes.

Logging Pipeline
----------------

.. code-block:: text

    log call ──► queue ──► formatter ──► handler ──► file/stdout

The logger in ``logging/`` is asynchronous: calls enqueue records and a
dedicated thread flushes them, so logging never blocks your main logic. Each
handler independently controls its own formatting and destination.

Extending the Library
---------------------

Add a custom output destination by subclassing the handler base class:

.. code-block:: python

    from ascii_colors.handlers import BaseHandler

    class SocketHandler(BaseHandler):
        def emit(self, message: str) -> None:
            # forward the already-formatted string to a socket
            ...

Handlers receive formatted strings, keeping your transport logic decoupled
from styling and formatting.

See Also
--------

* :doc:`basic_usage` — practical styling examples.
* :doc:`logging_guide` — configuring the async logger.
* :doc:`tui` — building reactive terminal applications.
