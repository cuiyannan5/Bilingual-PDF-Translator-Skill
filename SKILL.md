---
name: bilingual-pdf-translator
description: Translate English PDFs into page-aligned English-Chinese bilingual PDFs with the original page on the left and Chinese translation on the right, preserving formulas, figures, tables, citations, and page numbers. Use for requests to translate a PDF, create bilingual or side-by-side PDFs, configure DeepSeek PDF translation, install BabelDOC, or troubleshoot this workflow on Windows or macOS.
---

# Bilingual PDF Translator

Create a searchable PDF with one output page per source page: English original on the left, Chinese translation on the right.

## Workflow

1. Locate the source PDF and confirm the desired output path. Default to `<source-stem>_en-zh.pdf`.
2. Run the environment check:

   ```text
   python scripts/bootstrap.py --check
   ```

3. If setup is incomplete, read [references/setup.md](references/setup.md) and guide the user through Python, virtual environment, BabelDOC, and `DEEPSEEK_API_KEY` configuration for their OS. Never ask the user to paste a secret into chat, source code, or a command argument.
4. Run translation with the Python interpreter from the configured virtual environment:

   ```text
   python scripts/translate_pdf.py INPUT.pdf --output OUTPUT.pdf
   ```

5. For a large document, send concise progress updates. BabelDOC layout analysis can be quiet for several minutes.
6. Validate the output:

   ```text
   python scripts/verify_bilingual_pdf.py INPUT.pdf OUTPUT.pdf --report OUTPUT.validation.json
   ```

7. Render and visually inspect at least the first, a middle, and the last page. Check clipping, overlap, unreadable glyphs, figures, formulas, and the left/right mapping. Use the available PDF rendering tools or the `pdf` skill.
8. Deliver the PDF and validation report. State any fallback count or known translation warning that materially affects quality.

## Installation behavior

- Prefer a project-local `.venv`; do not install packages globally unless the user explicitly requests it.
- Use `scripts/bootstrap.py --install --venv PATH` for deterministic installation.
- Request approval before downloading dependencies or modifying persistent shell/profile configuration.
- Pin BabelDOC to the tested version in `scripts/requirements.txt` unless compatibility requires an intentional upgrade.
- Keep BabelDOC cache and work files local to the chosen work directory when possible.

## Translation behavior

- Read the API key only from `DEEPSEEK_API_KEY`.
- Default to `deepseek-chat`, `https://api.deepseek.com`, English input, and Simplified Chinese output.
- Preserve proper names, URLs, formulas, citations, and reference metadata where translation would damage meaning.
- Treat automatic glossary JSON errors and simple-translation fallbacks as warnings; do not claim success until structural validation passes.
- Do not overwrite the source PDF.
- Keep temporary files under a dedicated work directory and final files under the user-approved output directory.

## Options

Use `--pages "1-3,8"` for a trial or selected pages, `--qps` to reduce rate pressure, `--no-auto-glossary` when glossary extraction is unstable, and `--ignore-cache` only when a fresh translation is required.

For common errors and remediation, read [references/troubleshooting.md](references/troubleshooting.md).
