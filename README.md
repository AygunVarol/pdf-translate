# aygun-pdf-nextle

Minimal PDF translation tool focused on **Turkish → English** with **Ollama** and **Tesseract OCR** for scanned documents.

## Features

- CLI + simple file picker UI (`app.py`).
- Automatic OCR fallback for scanned PDFs.
- Default model: `gpt-oss:120b-cloud` via Ollama.

## Requirements

- Python 3.10+
- Ollama running (default: `http://localhost:11434`)
- Tesseract installed (default path: `C:\Program Files\Tesseract-OCR\tesseract.exe`)

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

## Usage (CLI)

```bash
aygun-pdf-nextle "dosya.pdf"
```

Common options:

```bash
aygun-pdf-nextle "dosya.pdf" --lang-in tr --lang-out en
aygun-pdf-nextle "dosya.pdf" --ollama-model gpt-oss:120b-cloud
aygun-pdf-nextle "dosya.pdf" --tesseract-cmd "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Usage (UI)

Run without args to open a file picker:

```bash
python app.py
```

Or pass a file path (uses CLI flow):

```bash
python app.py "dosya.pdf"
```

## Defaults

- Source language: `tr`
- Target language: `en`
- Model: `gpt-oss:120b-cloud`
- OCR: enabled automatically for scanned PDFs

## Troubleshooting

- **Command not recognized**: make sure your venv is active and re-run `pip install -e .`.
- **No paragraphs / scanned PDF**: OCR fallback is enabled. If needed, set the Tesseract path explicitly.

## License

AGPL-3.0 (see `LICENSE`).
