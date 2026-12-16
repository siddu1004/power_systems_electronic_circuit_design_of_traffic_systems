# Publication checklist: reviewer questions → where the paper answers them

Standard IEEE conference review questions, mapped to the paper (`main.tex`).
**Janardhanan sir's own questions should be added below and mapped the same way.**

| # | Reviewer question | Answered in | Status |
|---|---|---|---|
| 1 | What problem, and why does it matter? | Sec. I, para 1 (mixed Indian traffic, short-range CCTV, fixed/actuated timings) | ✅ |
| 2 | What exactly is new? | Sec. I contributions + *Novelty* paragraph + Table I | ✅ |
| 3 | How does it differ from SCOOT/SCATS, Max-Pressure, RL? | Sec. II (base paper: Varaiya 2013 Max-Pressure, its follow-ups and gaps) + Table I; separate `literature_review.pdf` | ✅ |
| 4 | Is the method fully specified (reproducible from the text)? | Sec. III–IV: Eqs. (1)–(3), every threshold, Algorithm 1 | ✅ |
| 5 | Is the electrical / power-electronic side real, not just an analogy? | Sec. III *Cabinet hardware*, Fig. 1; Sec. VI-A, Fig. 3, Table II (fluid model = MOSFET switching, Simscape ≤ 8.2 µV, 5 µs dead time, power path, S6/S7) | ✅ |
| 6 | Are the baselines fair and strong? | Sec. V: same plant, same sensors, same phases; Max-Pressure, actuated, SITRA MPC, Webster, SCOOT/SCATS-like; RESCO baselines | ✅ (baselines use default parameters — stated in Sec. VII) |
| 7 | Over-fitting: tuned and tested on the same data? | Sec. V: tuning seeds 1–6, test seeds 11–13; MATLAB seeds 101–105 + unseen 201–210; RESCO without re-tuning | ✅ |
| 8 | Are the gains statistically significant? | Sec. VI-C: paired Wilcoxon, wins/runs, p-values | ✅ |
| 9 | Does it scale? | 333-signal city network (Figs. 7, 9); runtime 0.12 ms per decision, 26 ms per 600 s MATLAB run | ✅ |
| 10 | Robustness to faults and bad sensors? | 7 SUMO events incl. CCTV and power failure; MATLAB T9–T14; estimator (Fig. 10); recovery (Fig. 6) | ✅ |
| 11 | Where does it NOT work? | Festival surge (+2.7 % vs Max-Pressure), 3 of 8 RESCO maps, T13 recovery vs SITRA MPC — Sec. VI, VII | ✅ |
| 12 | Which component matters? | Ablation, Fig. 12 | ✅ |
| 13 | Generalisation beyond Coimbatore? | RESCO, 8 public networks (Fig. 11) | ✅ (partial: best on 4/8) |
| 14 | Real-world validation? | Sec. VII: synthetic demand; calibration + pilot listed as next step | ⚠ open — state it honestly, do not claim field results |
| 15 | Hardware safety (shoot-through, thermal)? | Fig. 3c dead time; Table II S7 (40.9 °C, 16 V margin) | ✅ |
| 16 | Code and data available? | Last sentence of the Conclusion | ⚠ add the public repo link before submission |
| 17 | AI assistance disclosed? | Acknowledgment (IEEE requirement) | ✅ |
| 18 | References correct and current? | 38 references in the paper (31 in the literature review), each checked against the publisher or an index record (2 citation errors from the old report fixed); includes 2024–2025 works | ✅ |

Figure/table numbers refer to the compiled PDF; recheck them after any edit in Overleaf.

## Before submission (team)
1. Authors, affiliations, e-mails, acknowledgment (`% EDIT` in `main.tex`).
2. Public repository link at the end of the Conclusion (`% EDIT`).
3. Page limit of the target conference (paper is 8 pages; to reach 6, drop Figs. 6, 10, 12).
4. Humanise the wording, but keep every number (each figure/table cites its source file).
5. Map Janardhanan sir's questions into the table below.

## Janardhanan sir's questions
| # | Question | Answered in | Status |
|---|---|---|---|
| | *(paste here)* | | |
