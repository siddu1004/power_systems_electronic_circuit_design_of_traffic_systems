# ICTM-Tetris — IEEE conference paper (Overleaf project)

Upload `ICTM_Tetris_Overleaf.zip` to Overleaf (New Project → Upload Project) and compile with
pdfLaTeX (BibTeX runs automatically). `ICTM_Tetris_IEEE_Conference_Paper.pdf` is the compiled
9-page version (8 pages of text + references; 55 references). `literature_review.tex` / `literature_review.pdf` is the separate literature review: base paper (Varaiya 2013, Max-Pressure), assumption-by-assumption comparison, a survey table of verified works, an algorithm-traceability table, three literature algorithms simulated against ICTM-Tetris, and the research gaps. To compile it in Overleaf: Menu → Main document → `literature_review.tex` (it uses the same `refs.bib`); switch back to `main.tex` for the paper. `REVIEW_CHECKLIST.md` maps reviewer questions to the paper. `tools/make_paper_figs.py` regenerates the new charts from the result files.

Before submitting:
- Fill in the authors, e-mails and acknowledgment (marked `% EDIT` in `main.tex`).
- Rewrite the wording freely, but keep every number: each table and figure names its source
  result file in a comment next to it.
- Check the page limit of the target conference (this version is 9 pages; references fill page 9). To reach 8, drop one or two figures (e.g. the ablation or estimator figure) or shorten Related Work.
