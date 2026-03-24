# PDF Text Box Annotator

A simple desktop Python tool for adding **real PDF FreeText annotations** by clicking and dragging on a PDF page.

This is meant to feel closer to adding a text box in Adobe Acrobat than drawing text onto an image. The text is inserted as a **PDF annotation**, not painted onto the page like a screenshot editor.

## Features

- Open an existing PDF
- View pages in a scrollable window
- Navigate between pages
- Zoom in and out
- Click and drag to place a text box
- Insert **black text**
- Save the annotated PDF as a new file

## Screenshot / Icon

This repository includes an application icon in:

- `pdf_textbox_annotator_icon.ico`

## Requirements

- Python 3.10+
- Windows, Linux, or macOS
- Tkinter available in your Python installation

Python packages:

- `pymupdf`
- `pillow`

## Installation

Clone or download this repository, then install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Program

```bash
python pdf_textbox_annotator.py
```

## How to Use

1. Launch the program
2. Click **Open PDF**
3. Choose a PDF file
4. Navigate to the page you want
5. Click and drag a rectangle where you want the text box
6. Enter the text when prompted
7. Click **Save As** to save the annotated PDF

## Build a Windows EXE

Using PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=pdf_textbox_annotator_icon.ico pdf_textbox_annotator.py
```

The built executable will usually appear in:

- `dist/pdf_textbox_annotator.exe`

## Included Files

- `pdf_textbox_annotator.py` — main application
- `pdf_textbox_annotator_icon.ico` — Windows icon for packaging
- `requirements.txt` — Python dependencies
- `.gitignore` — recommended Git ignores
- `build_exe.bat` — optional Windows build helper

## Notes

- Text is added as a **PDF FreeText annotation**
- Some PDF viewers may display annotations slightly differently
- The current version keeps annotation styling minimal for compatibility across PyMuPDF versions

## Suggested GitHub Repository Description

> Simple Python GUI tool for adding Adobe-style text box annotations to PDF files.

## Suggested Topics

- `python`
- `pdf`
- `pymupdf`
- `tkinter`
- `pdf-annotations`
- `pyinstaller`
- `desktop-app`

## License

No license file is included yet.

If you want other people to clearly know how they may use your code, add a license such as MIT. If you want, you can add a `LICENSE` file before publishing.
