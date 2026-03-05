# Repository Guidelines

## Project Structure & Module Organization
Core code lives in `src/` with domain-oriented modules:
- `src/core/` questionnaire processing pipeline
- `src/parser/` and `src/generator/` population parsing + subject generation
- `src/engine/` batch filling orchestration
- `src/export/` result export
- `src/ui/gui/` and `src/ui/cli/` interfaces
- `src/external/` model/API integrations (e.g., VolcEngine providers)

Legacy all-in-one entry logic remains in `EasyPsych_source_code.py`. Tests live in `tests/unit/`. Example inputs and outputs are under `data/` (`questionnaires/`, `subjects/`, `results/`). Docs and plans are in `docs/`.

## Build, Test, and Development Commands
- `pip install pandas openpyxl python-docx openai tenacity tkinter`  
  Install runtime dependencies.
- `python EasyPsych_source_code.py`  
  Launch the main GUI app.
- `./run_analysis.sh`  
  Generate sample subjects and run an end-to-end analysis flow.
- `./run_volcengine_analysis.sh`  
  Validate VolcEngine setup and run model-pool demo flow.
- `python -m pytest tests/unit -v`  
  Run unit tests.
- `python new_build_app.py`  
  Build distributable app artifacts (PyInstaller wrapper script).
- `pyinstaller QuestionnaireSystem.spec`  
  Build from the provided spec file (manual packaging path).

## Coding Style & Naming Conventions
Use Python with PEP 8 defaults: 4-space indentation, `snake_case` for functions/variables, `CamelCase` for classes, `UPPER_CASE` for constants. Keep modules focused by responsibility under `src/`. Use type hints for public methods and preserve existing Chinese field names that are part of data contracts. For UI localization, route user-facing strings through `language_config.py` instead of hardcoding.

## Testing Guidelines
Framework: `pytest`. Place tests in `tests/unit/` and name files `test_*.py`; test functions should also start with `test_`. Add/extend tests for parser/generator behavior whenever changing data rules, regex parsing, or scoring logic. Run `python -m pytest tests/unit -v` before opening a PR.

## Commit & Pull Request Guidelines
Recent history follows Conventional Commit prefixes: `feat:`, `refactor:`, `docs:`, `chore:` (often with Chinese summaries). Continue this format, e.g. `feat: add population parser fallback`.  
PRs should include:
- concise problem/solution description
- linked issue (if applicable)
- test evidence (`pytest` output or manual verification steps)
- screenshots/GIFs for GUI changes

## Security & Configuration Tips
Do not commit real API keys. Keep secrets in local config/env (e.g., `VOLC_API_KEY`) and treat `config.py`/`config_volcengine.py` as local deployment configuration.

Key runtime knobs include `MAX_TOKENS`, `TEMPERATURE`, `API_RETRY_TIMES`, and `API_RETRY_DELAY`. User preferences are persisted in `user_settings.json`; avoid committing local personal settings. When changing packaged resource paths, keep PyInstaller compatibility patterns (for example `sys._MEIPASS` handling).

## Agent-Specific Instruction
When working in this repository, prioritize skill-based workflows: **多用、用好 skills**.  
Before implementing changes, check whether a relevant skill exists and follow its workflow for analysis, editing, and validation.
