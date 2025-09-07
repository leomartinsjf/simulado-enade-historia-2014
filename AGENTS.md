# Repository Guidelines

## Project Structure & Module Organization
- `app.py`: Streamlit app entry and main UI/logic (`load_questions`, `_parse_table_data`, `_render_*`).
- `tests/`: Pytest suite (e.g., `tests/test_app.py`). Add new tests for helpers and data parsing.
- `requirements.txt` and `requirements-dev.txt`: runtime and dev/test tooling.
- `Makefile`: common tasks (`run`, `test`, `typecheck`, `dev-install`).
- `*.json`: question datasets in the project root (prefers names containing `2014_historia_licenciatura`).

## Build, Test, and Development Commands
- Install (dev): `make dev-install` (installs runtime + dev requirements into `.venv`).
- Run app: `make run` (equivalent to `streamlit run app.py`).
- Run tests: `make test` (executes `pytest -q`).
- Type check: `make typecheck` (runs `mypy app.py`).
- Without Makefile: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt -r requirements-dev.txt`.

## Coding Style & Naming Conventions
- Python 3.10+, PEP 8, 4-space indentation, limit function size; prefer pure helpers.
- Naming: `snake_case` for variables/functions, `UPPER_CASE` for constants; prefix internal helpers with `_`.
- Type hints on public functions; keep UI text/labels in Portuguese to match the app.

## Testing Guidelines
- Framework: `pytest`; name files `test_*.py` and target pure logic (`load_questions`, `_parse_table_data`, `_answers_dataframe`).
- Location: `tests/`; use fixtures and temp dirs (`tmp_path`) for file-based scenarios.
- Run: `make test` or `pytest -q`. Aim to cover new logic you introduce.

## Commit & Pull Request Guidelines
- Commits: small, imperative, and scoped (e.g., `feat: add pipe-table parsing`, `fix: handle empty options`).
- PRs: include a clear description, run steps (`streamlit run app.py`), screenshots/GIFs for UI changes, and link related issues.
- Note any assumptions about input JSON shape or dataset selection.

## Security & Configuration Tips
- The app reads `.json` from the current directory only—do not hardcode paths or secrets.
- Validate JSON fields and handle missing keys gracefully; avoid storing large payloads in `session_state`.

