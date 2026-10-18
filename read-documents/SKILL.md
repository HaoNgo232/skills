---
name: read-documents
description: Read the content of bulky or non-plain-text files — PDF, Word (docx), PowerPoint (pptx), Excel (xlsx/xls), EPub, Outlook (msg), images, audio, ZIP archives — by converting them to Markdown with Microsoft MarkItDown first. Use whenever the user asks to read, open, summarize, extract, quote or analyze a document file ("đọc file này", "trích xuất nội dung tài liệu", "tóm tắt cái PDF/deck bảng tính này", "file Word này nói gì"), especially when the file is binary, zipped XML, too large, or too bulky for the native file reader. Do not use for plain-text files (txt, md, source code, small csv/json/html) — read those natively.
---

# read-documents — convert any document to Markdown, then read it

Native file readers only handle plain text; some attach PDFs or images as media but cannot extract their text for reasoning, and none of them can open docx/pptx/xlsx/epub — those are zipped XML or binary. Microsoft MarkItDown converts them to Markdown (headings, lists, tables preserved), which is compact and token-efficient.

## Workflow

1. **Identify the file.** Check the extension and size. Plain text, Markdown, source code, small CSV/JSON/HTML → read natively, stop here.

2. **Convert to Markdown.** Run the bundled script:

   ```bash
   python <this-skill>/scripts/to_markdown.py "path/to/file.pdf"
   ```

   It prints the path of the generated `.md` (in the temp directory) and a line/word/char count, and exits non-zero with the reason if markitdown is missing, a format dependency is not installed, or conversion fails.

   Without the script, use the CLI directly — always with `-o`, never shell redirection (`>`): PowerShell 5.1 writes redirected output as UTF-16 and mangles non-ASCII text (Vietnamese diacritics will break).

   ```bash
   markitdown "path/to/file.pdf" -o "$env:TEMP/markitdown/file.md"   # Windows
   markitdown "path/to/file.pdf" -o /tmp/markitdown/file.md          # macOS/Linux
   ```

3. **Read the Markdown** with the native Read tool. When the output is long, read in chunks (offset/limit) or Grep the `.md` for the keywords the user cares about — the goal is answering from the document, not dumping it into context.

4. **Report** from the converted text. Cite the file name, and page/section markers when present.

## Installing markitdown

Check `markitdown --version` first. If missing, install once:

```
pip install "markitdown[all]"                    # every format
pip install "markitdown[pdf,docx,pptx,xlsx]"     # common subset, lighter
```

If `pip` or `markitdown` is not on PATH, use `python -m pip install ...` and then `python -m markitdown ...`. With `uv` available: `uv tool install "markitdown[all]"`.

## Supported inputs (cheat sheet)

| Input | Notes |
| --- | --- |
| pdf, docx, pptx, xlsx, xls, msg, epub, eml | embedded text extracted, structure preserved as Markdown |
| csv, json, xml, html, ipynb | converted to Markdown tables/code — usually read natively unless huge |
| zip | iterates over the contents |
| jpg / png / other images | EXIF metadata; visual description only when an LLM client is configured (Python API) |
| wav, mp3 | transcription requires `markitdown[audio-transcription]` |
| YouTube or http(s) URL | pass the URL in place of a file path |

## Escalation: scanned PDFs and images

The built-in PDF converter only reads the embedded text layer. If the Markdown comes back empty or garbled, the document is likely a scan. Options, in order: tell the user the file appears to be a scan and ask how to proceed; use the Python API with the `markitdown-ocr` plugin and a vision-capable LLM client; or use a cloud backend (`markitdown file.pdf -d -e "<azure-doc-intel-endpoint>"`). Never guess content that was not extracted.

## Python API

For plugins, LLM-generated image descriptions, or non-default options:

```python
from markitdown import MarkItDown

md = MarkItDown()          # enable_plugins=True, llm_client=..., llm_model=... as needed
result = md.convert("report.pptx")
print(result.text_content)  # .markdown in some versions
```

## Ground rules

- Read-only: MarkItDown never modifies the original file; the Markdown copy goes to a temp path.
- Convert only local files the user pointed to. Do not feed untrusted remote URLs — conversion runs with your process's privileges.
- Report extraction limits honestly (empty text, skipped images, transcription quality) instead of filling gaps with assumptions.
