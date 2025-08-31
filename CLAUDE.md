# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Setup

This project uses `uv` as the package manager and build tool:

```bash
# Install uv (if not already installed)
brew install uv

# Sync project dependencies  
uv sync

# Run utilities
uv run doc2txt <folder_path>
uv run doc2md <folder_path>
```

## Project Structure

This is a Python utilities collection with two main command-line tools:

- **doc2txt**: Converts Word documents (.docx) to plain text files using python-docx
- **doc2md**: Converts Word documents (.docx) to Markdown using pypandoc

Both utilities:
- Take a folder path as input
- Process all .docx files in that folder
- Output converted files to an `out/` subdirectory within the input folder
- Handle media extraction (doc2md only)

## Key Dependencies

- `pypandoc>=1.15`: For Word-to-Markdown conversion with pandoc
- `python-docx>=1.2.0`: For Word document parsing and text extraction

## Python Version

Project requires Python 3.13 (specified in `.python-version`)

## Entry Points

The project defines console scripts in `pyproject.toml`:
- `doc2txt` → `py_utils.doc2txt:main`
- `doc2md` → `py_utils.doc2md:main`