# py_utils

A collection of utilities made in python. 

Install uv `brew install uv`

Sync project `uv sync`

Run util, e.g.:

```bash
uv run doc2txt
uv run doc2md
uv run onenote-splitter <path_to_onenote_file.txt>
```

## How `onenote-splitter` Works

The `onenote-splitter` script processes OneNote section text files that have been exported to `.txt` format, typically using the `doc2txt` utility. It parses the text into individual pages based on a Title-Date-Time pattern, which is common in OneNote exports. Each page is represented as a `OneNotePage` object containing metadata such as title, date, time, and content.

### Inner Functionality

1. **Parsing Pages**: The script uses regular expressions to identify lines that match date and time patterns. It assumes that a new page starts with a title line followed by a date and a time line. It collects lines until it encounters another title-date-time sequence, marking the end of the current page.

2. **Cleaning Content**: Before storing the page content, it cleans up the text by removing leading empty lines and collapsing multiple consecutive empty lines into a single one.

3. **Chunking Content**: After parsing, the script uses a `RecursiveCharacterTextSplitter` to divide each page's content into smaller chunks. This is useful for downstream processing, such as indexing or natural language processing tasks.

4. **Metadata Enrichment**: Each chunk is wrapped in a `Document` object from the `langchain` library, enriched with metadata about its position within the original document and its page.

### Usage

To use the `onenote-splitter`, run the following command:

```bash
uv run onenote-splitter <path_to_onenote_file.txt>
```

This will process the specified OneNote text file and output the number of chunks created, along with a sample of the first few chunks for verification.
