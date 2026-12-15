
# ascii_colors — Documentation

**A powerful, feature-rich library for terminal styling, interactive prompts, and modern TUI development in Python.**

`ascii_colors` is a zero-dependency core library that brings rich, colorful, interactive terminal output to any Python application. It offers a drop-in styling engine, a `rich`-style API, a questionary-style prompt system, a reactive TUI toolkit, and a high-performance asynchronous logger — all in one cohesive package.

---

## ✨ Highlights

| Capability | Description |
|-----------|-------------|
| 🎨 **Color & Styling** | 256-color, truecolor (RGB), 16-color fallback, gradients, and text effects (bold, italic, underline, blink, etc.). |
| 🖌️ **Rich-style API** | `Text`, `Panel`, `Table`, `Tree`, `Rule`, and `Console` objects — familiar ergonomics for `rich` users. |
| 💬 **Interactive Prompts** | `select`, `checkbox`, `text`, `confirm`, and `password` prompts with autocompletion and validation. |
| 🖥️ **Modern TUI Toolkit** | Reactive state, widgets, layouts, and an event loop for building full-screen terminal applications. |
| ⚡ **Async Logging** | High-throughput, thread-safe, rotating-file logger with per-level styling and structured output. |
| 🧩 **Handlers** | Pluggable output handlers (stdout, files, custom sinks) with independent formatting rules. |
| 🚀 **Zero core dependencies** | Runs everywhere Python 3.12+ runs; no mandatory third-party packages. |

---

## 📚 Documentation Map

| Document | Purpose |
|----------|---------|
| [quickstart.rst](source/quickstart.rst) | Get productive in five minutes. |
| [installation.rst](source/installation.rst) | Requirements, install options, and verification. |
| [basic_usage.rst](source/basic_usage.rst) | Core concepts for coloring and formatting text. |
| [api.rst](source/api.rst) | Public API surface and module reference. |
| [interactive_prompts.rst](source/interactive_prompts.rst) | Building interactive CLI prompts. |
| [tui.rst](source/tui.rst) | Building full-screen terminal applications. |
| [logging_guide.rst](source/logging_guide.rst) | Configuring the async logger and handlers. |
| [rich_integration.rst](source/rich_integration.rst) | Using `rich`-style components and interoperability. |

---

## 🚀 Quick Example

```python
from ascii_colors import print_formatted

print_formatted("[bold cyan]Hello[/] [magenta]ascii_colors[/] :rocket:", parse_tags=True)
```

Build a panel with a title:

```python
from ascii_colors import Panel

Panel.fit(
    "[green]All systems operational[/]",
    title="[bold]Status[/]",
    subtitle="v1.0",
).print()
```

---

## 🧭 Package Layout

```
ascii_colors/
├── __init__.py        # Public exports (Text, Panel, Table, prompts, logger, ...)
├── constants.py       # Color tables, names, and terminal capability data
├── core.py            # Low-level ANSI engine, color conversion, capability detection
├── formatters.py      # parse_tags(), style parsing, and text transformation
├── handlers.py        # Output handlers (stdout, file, custom sinks)
├── menu.py            # Interactive menu and selection primitives
├── progress.py        # Progress bars, spinners, and live displays
├── utils.py           # Shared helpers (terminal width, tty detection, timing)
├── logging/           # Async logger, formatters, and rotating file support
├── questionary/       # Prompt implementations (select/checkbox/text/confirm/password)
├── rich/              # rich-style objects (Text, Panel, Table, Tree, Rule, Console)
└── tui/               # Reactive TUI toolkit (state, widgets, layouts, event loop)
```

---

## 🤝 Contributing

Contributions are welcome. Please read the project's `CONTRIBUTING` guidelines (if present) and keep changes focused, well-documented, and covered by tests where practical.

## 📄 License

See the repository root `LICENSE` file for terms.
