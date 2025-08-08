from pathlib import Path
import sys

def ensure_pandoc():
    import pypandoc
    try:
        pypandoc.get_pandoc_version()
    except OSError:
        print("Pandoc not found. Downloading a local copy (one-time).")
        pypandoc.download_pandoc()
    return pypandoc

def docx_to_md(input_folder: str):
    input_path = Path(input_folder)
    if not input_path.is_dir():
        raise ValueError(f"Not a directory: {input_path}")

    out_dir = input_path / "out"
    out_dir.mkdir(exist_ok=True)

    pypandoc = ensure_pandoc()

    docx_files = list(input_path.glob("*.docx"))
    if not docx_files:
        print("No .docx files found.")
        return

    for docx_file in docx_files:
        stem = docx_file.stem
        md_path = out_dir / f"{stem}.md"
        media_dir = out_dir / f"{stem}_media"

        print(f"Converting: {docx_file.name} -> {md_path.name}")
        try:
            pypandoc.convert_file(
                str(docx_file),
                to="gfm",
                format="docx",
                outputfile=str(md_path),
                extra_args=["--wrap=none", "--atx-headers", f"--extract-media={media_dir}"],
            )
            print(f"Saved: {md_path}")
            if media_dir.exists():
                print(f"Extracted media: {media_dir}")
        except Exception as e:
            print(f"Error converting {docx_file.name}: {e}")

def main():
    if len(sys.argv) != 2:
        print("Usage: docx2md <path_to_folder>")
        sys.exit(1)
    docx_to_md(sys.argv[1])

if __name__ == "__main__":
    main()
