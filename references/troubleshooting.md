# Troubleshooting

## `DEEPSEEK_API_KEY` is missing

Configure it in the same terminal that launches translation. Persistent variables are not visible to already-open terminals.

## BabelDOC is not found

Run `python scripts/bootstrap.py --install --venv .venv`, then invoke `translate_pdf.py` with that virtual environment's Python.

On macOS, if pip reports that a native dependency cannot build, install Apple's command-line tools with `xcode-select --install`, then retry. This opens an OS installer and requires user approval.

## Permission error under `.cache/babeldoc`

Choose a writable work directory with `--work-dir`. The translation wrapper redirects `HOME`, `USERPROFILE`, and BabelDOC cache state beneath that directory for the child process.

## API, timeout, rate-limit, or quota errors

Confirm network access and account quota. Retry with `--qps 1` or `--qps 2`; keep the cache enabled so completed translations are reused.

## Automatic glossary JSON warnings

These are normally non-fatal. If they repeat heavily or delay work, rerun with `--no-auto-glossary`. Inspect terminology in the result.

## Fallback or unchanged text warnings

Author names, URLs, formulas, model names, and citations often remain unchanged intentionally. A high fallback count in prose requires manual inspection.

## Scanned PDF

This workflow targets PDFs with a text layer. OCR the document first, or use an OCR-enabled PDF workflow, then translate the searchable PDF.

## Validation fails

- Page-count mismatch: confirm the correct source and output pair.
- Left-side mismatch: do not deliver; rerun and inspect BabelDOC output selection.
- Page with no Chinese text: inspect whether the source page contains only figures or references. Otherwise rerun that page and review API warnings.
