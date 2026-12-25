# math-pdf-builder

Turn Markdown notes full of LaTeX math into clean, styled PDF study guides, with a cover page, a clickable contents page, and coloured callout boxes for definitions, worked examples, tips and exam traps.

KaTeX is bundled in the repo, so math renders fully offline.

Sample output: [`examples/discrete-math.pdf`](examples/discrete-math.pdf)

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

Exact Python dependency versions are pinned in `requirements.txt`. For CPython 3.12 / Linux x86_64, use the hash-verified lock instead:

```bash
python -m pip install --require-hashes -r requirements-linux-cp312.lock
python -m playwright install chromium
```

Playwright 1.62.0 selects Chromium and Chromium Headless Shell revision 1234 (Chrome for Testing 151.0.7922.34). The hash lock was verified on Linux x86_64; other operating systems use the exact-version requirements and require separate wheel hash and browser qualification.

## Usage

```bash
python mdpdf.py examples/discrete-math.md -o study-guide.pdf
python mdpdf.py notes.md -o guide.pdf -t "Linear Algebra" -s "Minor prep"
python mdpdf.py notes.md --html-only
```

Existing PDF or HTML outputs are refused by default. Add `--overwrite` to replace an existing regular output file explicitly. The input itself, its hard links, and output symlinks are always refused, even with `--overwrite`. PDF generation uses a private temporary HTML file and leaves any existing neighboring HTML file untouched.

Run the offline output-safety tests with `python -m unittest -v test_mdpdf_safety`. After installing the documented browser, run `python -m unittest -v test_mdpdf_integration` for a real PDF render and overwrite regression test.

The first `# Heading` becomes the cover title. Every `## Heading` goes into the contents page.

## Writing notes

Inline math goes in `$...$` and display math in `$$...$$`. Wrap a block in a callout like this:

```html
<div class="key-result" markdown="1">
**Euler's formula.** $v - e + f = 2$
</div>
```

Callout classes: `definition`, `key-result`, `formula-box`, `worked-example`, `tips`, `warning`, `exam-trap`.

## How it works

| Layer | Technology |
|-------|------------|
| Parsing | Python `markdown` (tables, fenced code, md-in-html) |
| Math | Math is pulled out before Markdown parsing so it can't get mangled, then rendered with KaTeX |
| Layout | HTML + CSS template (A4, print-styled) |
| PDF | Headless Chromium via Playwright |
