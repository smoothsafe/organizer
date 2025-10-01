# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`cleanbox` is a Python 3.13+ project using `uv` for package management.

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

Currently a minimal project with a single entry point in `main.py`.
