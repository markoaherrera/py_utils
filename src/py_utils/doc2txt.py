import sys
from pathlib import Path
from docx import Document

def docx_to_txt(input_folder):
    input_path = Path(input_folder)
    output_folder = input_path / "out"
    output_folder.mkdir(exist_ok=True)

    # Process all .docx files in the given directory
    for docx_file in input_path.glob("*.docx"):
        print(f"Processing: {docx_file.name}")
        try:
            doc = Document(docx_file)
            text_content = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

            # Save to .txt in the out folder
            output_file = output_folder / f"{docx_file.stem}.txt"
            with open(output_file, "w", encoding="utf-8") as txt_file:
                txt_file.write(text_content)

            print(f"Saved: {output_file}")
        except Exception as e:
            print(f"Error processing {docx_file.name}: {e}")

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python doc2txt.py <path_to_folder>")
        sys.exit(1)
    
    docx_to_txt(sys.argv[1])

if __name__ == "__main__":
    main()
