import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter


@dataclass
class OneNotePage:
    """Represents a single OneNote page with its metadata."""
    title: str
    date: str
    time: str
    content: str
    section_index: int
    doc_start_index: int
    doc_end_index: int


class OneNoteParser:
    """Parser for OneNote section text exports."""
    
    def __init__(self):
        # Regex patterns for date and time validation
        self.date_pattern = re.compile(
            r'^(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s+'
            r'\d{1,2}\s+(?:January|February|March|April|May|June|July|August|'
            r'September|October|November|December)\s+\d{4}$'
        )
        
        self.time_pattern = re.compile(
            r'^\d{1,2}:\d{2}(?:\s*(?:AM|PM))?$'
        )
    
    def _is_date_line(self, line: str) -> bool:
        """Check if a line matches the date pattern."""
        return bool(self.date_pattern.match(line.strip()))
    
    def _is_time_line(self, line: str) -> bool:
        """Check if a line matches the time pattern."""
        return bool(self.time_pattern.match(line.strip()))
    
    def _clean_content(self, content: str) -> str:
        """Clean content by handling empty lines appropriately."""
        lines = content.split('\n')
        
        # Skip leading empty lines
        while lines and not lines[0].strip():
            lines.pop(0)
        
        # Collapse multiple consecutive empty lines into single empty line
        cleaned_lines = []
        prev_empty = False
        
        for line in lines:
            is_empty = not line.strip()
            
            if is_empty:
                if not prev_empty:
                    cleaned_lines.append('')
                prev_empty = True
            else:
                cleaned_lines.append(line)
                prev_empty = False
        
        return '\n'.join(cleaned_lines).strip()
    
    def parse_pages(self, text: str) -> List[OneNotePage]:
        """Parse OneNote text into individual pages based on Title-Date-Time pattern."""
        lines = text.split('\n')
        pages = []
        current_page_lines = []
        current_title = None
        current_date = None
        current_time = None
        section_index = 0
        line_index = 0
        page_start_index = 0
        
        while line_index < len(lines):
            line = lines[line_index]
            
            # Check if we're at the start of a new page (Title-Date-Time pattern)
            if line_index + 2 < len(lines):
                potential_title = line.strip()
                potential_date = lines[line_index + 1].strip()
                potential_time = lines[line_index + 2].strip()
                
                if (potential_title and 
                    self._is_date_line(potential_date) and 
                    self._is_time_line(potential_time)):
                    
                    # Save previous page if exists
                    if current_title is not None:
                        content = '\n'.join(current_page_lines)
                        cleaned_content = self._clean_content(content)
                        
                        if cleaned_content:  # Only add non-empty pages
                            page_end_index = page_start_index + len(content)
                            pages.append(OneNotePage(
                                title=current_title,
                                date=current_date,
                                time=current_time,
                                content=cleaned_content,
                                section_index=section_index,
                                doc_start_index=page_start_index,
                                doc_end_index=page_end_index
                            ))
                            section_index += 1
                    
                    # Start new page
                    current_title = potential_title
                    current_date = potential_date
                    current_time = potential_time
                    current_page_lines = []
                    
                    # Calculate start index for this page's content
                    header_text = f"{potential_title}\n{potential_date}\n{potential_time}\n"
                    page_start_index = text.find(header_text) + len(header_text)
                    
                    line_index += 3  # Skip title, date, time lines
                    continue
            
            # Add line to current page content
            if current_title is not None:
                current_page_lines.append(line)
            
            line_index += 1
        
        # Handle the last page
        if current_title is not None and current_page_lines:
            content = '\n'.join(current_page_lines)
            cleaned_content = self._clean_content(content)
            
            if cleaned_content:
                page_end_index = page_start_index + len(content)
                pages.append(OneNotePage(
                    title=current_title,
                    date=current_date,
                    time=current_time,
                    content=cleaned_content,
                    section_index=section_index,
                    doc_start_index=page_start_index,
                    doc_end_index=page_end_index
                ))
        
        return pages


def process_onenote_file(
    file_path: str, 
    chunk_size: int = 800, 
    chunk_overlap: int = 150
) -> List[Document]:
    """
    Process a OneNote section text file and return chunked LangChain Document objects.
    
    Args:
        file_path: Path to the OneNote section text file
        chunk_size: Maximum size of each text chunk (default: 800)
        chunk_overlap: Overlap between chunks (default: 150)
    
    Returns:
        List of LangChain Document objects with rich metadata
    """
    
    # Read the input file
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Parse into OneNote pages
    parser = OneNoteParser()
    pages = parser.parse_pages(text)
    
    # Set up text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
        separators=[
            "\n\n\n",  # Multiple paragraph breaks
            "\n\n",    # Paragraph breaks
            "\n",      # Line breaks
            ".",       # Sentences
            "?",       # Questions
            "!",       # Exclamations
            ";",       # Semicolons
            ",",       # Commas
            " ",       # Words
            ""         # Characters
        ]
    )
    
    documents = []
    
    # Process each page
    for page in pages:
        if not page.content.strip():
            continue
            
        # Split page content into chunks
        page_chunks = text_splitter.split_text(page.content)
        
        # Create Document objects with rich metadata
        chunk_start_offset = 0
        for chunk_index, chunk_text in enumerate(page_chunks, 1):
            # Calculate chunk positions within the page content
            chunk_start_in_page = page.content.find(chunk_text, chunk_start_offset)
            chunk_end_in_page = chunk_start_in_page + len(chunk_text)
            
            # Calculate absolute positions in the original document
            doc_start = page.doc_start_index + chunk_start_in_page
            doc_end = page.doc_start_index + chunk_end_in_page
            
            metadata = {
                "source": "personal_onenote_section",
                "section_title": page.title,
                "section_date": page.date,
                "section_time": page.time,
                "section_index": page.section_index,
                "chunk_id_in_section": chunk_index,
                "section_start_index": chunk_start_in_page,
                "section_end_index": chunk_end_in_page,
                "doc_start_index": doc_start,
                "doc_end_index": doc_end
            }
            
            document = Document(
                page_content=chunk_text,
                metadata=metadata
            )
            
            documents.append(document)
            chunk_start_offset = chunk_start_in_page + 1
    
    return documents


def main():
    """Main function for command-line usage."""
    if len(sys.argv) != 2:
        print("Usage: uv run onenote-splitter <path_to_onenote_file.txt>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    try:
        print(f"Processing OneNote file: {file_path}")
        documents = process_onenote_file(file_path)
        
        print(f"\nTotal chunks created: {len(documents)}")
        
        # Show first few chunks for verification
        print("\n" + "="*50)
        print("SAMPLE CHUNKS:")
        print("="*50)
        
        for i, doc in enumerate(documents[:3]):
            print(f"\n--- Chunk {i+1} ---")
            print("METADATA:")
            for key, value in doc.metadata.items():
                print(f"  {key}: {value}")
            print(f"\nCONTENT (first 200 chars):")
            print(f"  {doc.page_content[:200]}...")
            
        if len(documents) > 3:
            print(f"\n... and {len(documents) - 3} more chunks")
            
    except Exception as e:
        print(f"Error processing file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()