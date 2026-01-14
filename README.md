Automated Document Renaming System  
Developed a complete software pipeline for processing unnamed documents. The system performs document
preprocessing, extracts content using Optical Character Recognition (OCR), and classifies documents by type. For each
document type, I fine-tuned an AI model that assigns a meaningful name to the document based on predefined rules
and templates

# AIRNAME-public

⚠️ Note: This repository is a public, sanitized version of the original project. Sensitive credentials were removed and replaced with environment variables.

## Table of Contents
- Environment variables
- Quick install
- Usage
- OCR dependencies
- tesserocr (optional)
- Troubleshooting

## Environment Variables

Required:
- `OPENAI_API_KEY`
- `VISION_BUCKET_NAME`

Create a `.env` file in the project root or export them in your shell. Example `.env`:
```bash
OPENAI_API_KEY=sk-...
VISION_BUCKET_NAME=my-bucket
```

## Quick install

1. Create and activate a virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```
2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

- Set environment variables (see above).
- Run the project's entry script or inspect the examples folder for usage patterns:
```bash
python -m your_main_module  # replace with actual entrypoint if present
```
(Adjust to your repository's specific scripts or examples.)

## OCR Dependencies

This project relies on system OCR tools for PDF/image text extraction.

Required system packages:
- Tesseract OCR
  - Ubuntu/Debian: `sudo apt install tesseract-ocr`
  - macOS (Homebrew): `brew install tesseract`
  - Windows: install from https://github.com/tesseract-ocr/tesseract/releases or via Chocolatey: `choco install tesseract`
- Poppler (for PDF processing)
  - Ubuntu/Debian: `sudo apt install poppler-utils`
  - macOS (Homebrew): `brew install poppler`
  - Windows: download Poppler binaries and add to PATH (e.g., from conda-forge or third-party builds)

## tesserocr (optional but recommended)

`tesserocr` provides faster Python bindings to Tesseract. Installation varies by OS:

- macOS / Linux: try `pip install tesserocr` (requires Tesseract and headers installed).
- Windows: prefer a prebuilt wheel matching your Python version and architecture. If not available, consider using conda or WSL.

If `pip install tesserocr` fails, either:
- Install a compatible wheel for your Python, or
- Use the pure-Python `pytesseract` (`pip install pytesseract`) as a fallback (requires Tesseract binary on PATH).

## Troubleshooting

- "tesseract: command not found": ensure Tesseract is installed and on PATH.
- PDF extraction issues: confirm Poppler is installed and accessible.
- Permission or credential issues: verify env vars and any cloud credentials used by the project.

## License & Notes

This is a public, sanitized copy. Do not store secrets in the repository. See project source for further documentation and examples.