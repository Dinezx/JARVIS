# JARVIS - AI Desktop Operating Assistant

JARVIS is a modular Windows desktop assistant built around clean architecture and plugin-based execution. This repository currently provides the project scaffold: package layout, domain interfaces, configuration loading, memory and tool abstractions, desktop and API entrypoints, and a PySide6 UI shell.

## Stack

- Python 3.12+
- Clean Architecture and DDD boundaries
- FastAPI for API access
- PySide6 for desktop UI
- SQLite and ChromaDB for memory
- LangGraph-compatible planning layer

## Layout

- `src/jarvis/brain` orchestration and reasoning
- `src/jarvis/planner` task planning
- `src/jarvis/memory` persistent and working memory
- `src/jarvis/voice` speech pipeline
- `src/jarvis/desktop` Windows automation and UI shell
- `src/jarvis/tools` tool routing and safety gates
- `src/jarvis/browser` Playwright-based browser automation
- `src/jarvis/terminal` command execution and output capture
- `src/jarvis/coding` editor and project workflows
- `src/jarvis/vision` screenshot and OCR groundwork
- `src/jarvis/plugins` plugin contract and registry
- `src/jarvis/api` FastAPI app
- `src/jarvis/config` configuration loading

## Run

The scaffold exposes a CLI entrypoint:

```bash
python main.py
```

The current implementation starts the application core in text mode and logs the boot sequence. UI, voice, browser, and desktop integrations are intentionally stubbed as modules ready for implementation.
