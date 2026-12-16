# ICTM-Tetris — IEEE conference paper (Overleaf project)

Upload `ICTM_Tetris_Overleaf.zip` to Overleaf (New Project → Upload Project) and compile with
pdfLaTeX (BibTeX runs automatically). `ICTM_Tetris_IEEE_Conference_Paper.pdf` is the compiled
8-page version (12 figures, 38 references). `literature_review.tex` / `literature_review.pdf` is the separate literature review: base paper (Varaiya 2013, Max-Pressure), assumption-by-assumption comparison, a survey table of 31 verified works and the research gaps. To compile it in Overleaf: Menu → Main document → `literature_review.tex` (it uses the same `refs.bib`); switch back to `main.tex` for the paper. `REVIEW_CHECKLIST.md` maps reviewer questions to the paper. `tools/make_paper_figs.py` regenerates the new charts from the result files.

Before submitting:
- Fill in the authors, e-mails and acknowledgment (marked `% EDIT` in `main.tex`).
- Rewrite the wording freely, but keep every number: each table and figure names its source
  result file in a comment next to it.
- Check the page limit of the target conference (this version is 8 pages: 6 pages + 2 extra, as many IEEE conferences allow; to cut, drop Figs. 6, 10 or 12).
