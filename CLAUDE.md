# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`smoothsafe-organizer` is a CLI tool for organizing inbox files into structured archives. It automatically processes media files using EXIF metadata and interactively processes documents with user input for naming and tagging.

The project is built with Python 3.13+ and uses `uv` for package management.

## Development Commands

The project uses `uv` as the package manager. Common commands:

- **Run the main script**: `uv run main.py`
- **Run Python REPL**: `uv run python`
- **Add dependencies**: `uv add <package>`
- **Install dependencies**: `uv sync`
- **Format code**: `uv run ruff format`
- **Lint code**: `uv run ruff check`
- **Lint with auto-fix**: `uv run ruff check --fix`

## Code Quality

This project uses Ruff as the code formatter and linter to keep the codebase clean and consistent. Always run formatting and linting before committing changes.

## Commit Message Guidelines

Follow these conventions for all commit messages:

- **Subject line**: 50 characters or less
- **Capitalization**: Capitalize the first letter
- **No period**: Don't end the subject line with a period
- **Imperative mood**: Write as if completing "If applied, this commit will..."
  - Good: "Add user authentication"
  - Bad: "Added user authentication" or "Adds user authentication"
- **Body**: Separate from subject with blank line, wrap at 72 characters
- **Focus**: Explain what and why, not how

## Project Structure

```
organizer/
├── smoothsafe_organizer/   # Main package
│   ├── __init__.py        # Package initialization
│   ├── cli.py             # Command-line interface and orchestration
│   ├── exif.py            # EXIF metadata extraction via exiftool
│   ├── media.py           # Automatic media file processing
│   ├── documents.py       # Interactive document processing
│   └── utils.py           # Shared utilities (validation, collision handling)
├── main.py                # Entry point that calls cli.main()
└── pyproject.toml         # Project configuration with smoothsafe-organizer console script
```

## Usage

Run smoothsafe-organizer to process files from an inbox directory:

```bash
uv run python main.py process /path/to/life [--dry-run]
```

Or after installation via `uv sync`:

```bash
smoothsafe-organizer process /path/to/life [--dry-run]
```

## Dependencies

**External:**
- `exiftool` - Required for EXIF metadata extraction from media files

**Python:**
- No external Python dependencies (uses stdlib only)

## Architecture

The tool follows Unix philosophy - it's a simple orchestrator that delegates to specialized tools:

1. **Phase 1 - Media Processing (Automatic)**:
   - Scans inbox for image/video files (detected via MIME type from exiftool)
   - Extracts EXIF CreateDate
   - Generates filename: `YYYY-MM-DD_HH-MM-SS.ext`
   - Moves to `media/YYYY/MM/`
   - Skips files without EXIF data

2. **Phase 2 - Document Processing (Interactive)**:
   - Prompts for each remaining file: y/n/q
   - Collects date, description, tags from user
   - Validates tags against `documents/tags.txt`
   - Generates filename: `YYYY-MM-DD_description@@tag1,tag2.ext`
   - Moves to `documents/YYYY/MM/`

**Collision Handling**: If a file with the same name exists, appends `_<6-char-sha1>` before extension.
