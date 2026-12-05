"""Build the final report: the existing SITRA report + ICTM-Tetris.

The pre-Tetris report (pandoc-generated .docx) is kept intact; new sections
are written here in Markdown, converted by pandoc with the original as the
style reference, and spliced in at fixed anchors (before a given heading).
All numbers come from Report/ICTM_Tetris/stats.json (blocktetris.report_stats).

    python -m blocktetris.report_stats
    python -m blocktetris.build_final_report --src path/to/sitra_without_tetris.docx
"""
import argparse
import copy
import io
import json
import os
import re
import subprocess
import tempfile

import docx
from docx.oxml.ns import qn

OUT = "Report/ICTM_Tetris"
FIG = os.path.join(OUT, "figures")
BUNDLE = "Results/BlockTetris/BUNDLE"
FINAL = "Block-Tetris v13-final"
NOPOL = "Block-Tetris v13-final (no police)"
EVENTS = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure",
          "signal power failure", "CCTV failure"]
EVT = {"normal peak": "Normal peak", "accident": "Accident", "monsoon rain": "Monsoon rain",
       "festival surge": "Festival surge", "VIP closure": "VIP closure",
       "signal power failure": "Signal power failure", "CCTV failure": "CCTV failure"}
SHORT = {"Fixed-40": "Fixed-40", "SITRA-MPC": "SITRA MPC", "SCOOT-like": "SCOOT-like", "SCATS-like": "SCATS-like",
         "Actuated": "Actuated", "MaxPressure": "Max-Pressure", "Block-Tetris v7-final": "BT v7-final",
         "Block-Tetris v7-final + reroute": "BT v7-final + reroute", "Block-Tetris v12": "BT v12",
         NOPOL: "ICTM-Tetris (no police)", FINAL: "**ICTM-Tetris**"}


# ───────────────────────────── formatting helpers ─────────────────────────────
def pf(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


def fig(path, caption, width="6.3in"):
    return f"![{caption}]({path}){{width={width}}}"


def evblock(num, figname, caption, axes, legend, shows, source, layer, why):
    return f"""### {{{{{num}}}}} Evaluation Block: {figname}

- **Figure and Caption:** {caption}
- **Axes:** {axes}
- **Legend:** {legend}
- **What the Graph Shows:** {shows}
- **Where It Comes From:** {source}
- **Where It Sits in Power Flow:** {layer}
- **Why It Has This Shape:** {why}
"""


# ───────────────────────────── v14 / MATLAB / RESCO data ─────────────────────────────
MCTRL = ["SITRA", "Webster", "Actuated", "MaxPressure", "ICTMTetris"]
RESCO_PRETTY = {"cologne1": "Cologne Single", "cologne3": "Cologne Corridor", "cologne8": "Cologne Region",
                "ingolstadt1": "Ingolstadt Single", "ingolstadt7": "Ingolstadt Corridor",
                "ingolstadt21": "Ingolstadt Region", "grid4x4": "4x4 Grid", "arterial4x4": "4x4 Avenues"}
RESCO_SIG = {"cologne1": 1, "cologne3": 3, "cologne8": 8, "ingolstadt1": 1, "ingolstadt7": 7, "ingolstadt21": 21,
             "grid4x4": 16, "arterial4x4": 16}


def load_matlab():
    """MATLAB SITRA bench (run_baseline_comparison.m) with ICTM-Tetris v14."""
    import csv
    rows = list(csv.DictReader(open("Results/baselines/baseline_comparison.csv")))
    d = {(r["Scenario"], r["Controller"]): r for r in rows}
    scn = sorted({r["Scenario"] for r in rows}, key=lambda x: int(x[1:]))
    names = {r["Scenario"]: r["Name"] for r in rows}
    return d, scn, names


def load_resco():
    return json.load(open("Results/BlockTetris/resco/results.json"))


# ───────────────────────────── content ─────────────────────────────
def content(S):
    c07, c10, city = S["corridor"]["0.07"], S["corridor"]["0.1"], S["city"]
    T07, T10, TC = c07["table"], c10["table"], city["table"]
    P07, P10, PC = c07["paired"], c10["paired"], city["paired"]
    tune = S["tune"]
    hol = "Block-Tetris v13 (+ v3 HOL)"

    def pr(P, a, b):
        x = P[f"{a}|{b}"]
        return x

    m07, m10, mc = T07[FINAL]["mean"], T10[FINAL]["mean"], TC[FINAL]["mean"]
    vsMP07, vsAC07 = pr(P07, FINAL, "MaxPressure"), pr(P07, FINAL, "Actuated")
    vsMP10, vsAC10 = pr(P10, FINAL, "MaxPressure"), pr(P10, FINAL, "Actuated")
    vsSI07, vsSI10 = pr(P07, FINAL, "SITRA-MPC"), pr(P10, FINAL, "SITRA-MPC")
    npMP07, npMP10 = pr(P07, NOPOL, "MaxPressure"), pr(P10, NOPOL, "MaxPressure")
    cAC, cMP, cSI, cFX = (PC[f"{FINAL}|{b}"] for b in ("Actuated", "MaxPressure", "SITRA-MPC", "Fixed-40"))
    est07, est10 = T07[FINAL], T10[FINAL]
    rg07, rg10 = c07["reroute_gain"], c10["reroute_gain"]
    bt_best, port_err = S["sitra_bt_best"], S["port_max_rel_err"]

    MD, MSCN, MNAME = load_matlab()
    mmean = {c: sum(float(MD[(x, c)]["AvgDelay_s"]) for x in MSCN) / len(MSCN) for c in MCTRL}
    mbest = sum(1 for x in MSCN if min(MCTRL, key=lambda c: float(MD[(x, c)]["AvgDelay_s"])) == "ICTMTetris")
    RS = load_resco()
    rbase = ["SUMO-static", "Actuated", "MaxPressure"]
    rwin = rtie = rlose = 0
    for m in RS["maps"]:
        t = RS["table"][m]
        b = min(t[c]["mean"] for c in rbase)
        v = t["ICTM-Tetris"]["mean"]
        if abs(v - b) <= 0.01 * b:
            rtie += 1
        elif v < b:
            rwin += 1
        else:
            rlose += 1
    srv = [T[n]["served"] for T in (T07, T10) for n in T]
    unfinished = f"{100 * (1 - max(srv)):.0f}–{100 * (1 - min(srv)):.0f} %"
    weakest = []
    for lbl, T in (("peak demand", T07), ("oversaturated demand", T10)):
        for e in EVENTS:
            bb = min(["Fixed-40", "SITRA-MPC", "SCOOT-like", "SCATS-like", "Actuated", "MaxPressure"], key=lambda n: T[n]["events"][e])
            weakest.append((T[FINAL]["events"][e] / T[bb]["events"][e] - 1, e, lbl, bb))
    wk = max(weakest)

    def best_in(T, names):
        return [e for e in EVENTS if min(names, key=lambda n: T[n]["events"][e]) == FINAL]

    base6 = ["Fixed-40", "SITRA-MPC", "SCOOT-like", "SCATS-like", "Actuated", "MaxPressure"]
    win07 = best_in(T07, base6 + [FINAL])
    win10 = best_in(T10, base6 + [FINAL])
    winc = best_in(TC, ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL])

    base6 = ["Fixed-40", "SITRA-MPC", "SCOOT-like", "SCATS-like", "Actuated", "MaxPressure"]
    winc = [e for e in EVENTS if min(["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL], key=lambda n: TC[n]["events"][e]) == FINAL]
    M = {}
    # ── front matter ──
    M["HL"] = f"""- ICTM-Tetris models vehicles as weighted blocks stacking on capacitor-like lane queues and adds network-level relay, metering, pressure rerouting, robust estimation and police failsafes.
- SUMO, Peelamedu–Avinashi corridor (31 signals), unseen test seeds: {vsMP07['change']:.1f} % delay vs Max-Pressure and {vsAC07['change']:.1f} % vs Actuated ({pf(vsMP07['p'])}).
- Full Coimbatore network (333 signals): lowest delay in {len(winc)} of 7 real-time events, {cAC['change']:.0f} % vs Actuated ({cAC['wins']}/{cAC['n']} paired runs).
- A robust lane estimator cuts 60 m camera queue error from {est10['cam_rmse']:.1f} W to {est10['est_rmse']:.1f} W under oversaturation.
- On the original SITRA MATLAB benchmark (T1–T14), ICTM-Tetris v14 (learned arrivals, clearance-aware green, camera-noise learning) has the lowest average delay in {mbest} of 14 scenarios: {mmean['ICTMTetris']:.2f} s/veh vs {mmean['Actuated']:.2f} (Actuated) and {mmean['SITRA']:.2f} (SITRA MPC).
- On the public RESCO benchmark (8 SUMO networks, no re-tuning), ICTM-Tetris is best on {rwin} maps, tied on {rtie} and behind on {rlose}.
"""
    M["ABS"] = f"""Building on this circuit framework, the second part of this study develops and validates **ICTM-Tetris** (Intra-City Traffic Management with a Tetris core), a network-level signal controller in which every vehicle is a weighted block (bike 0.2, auto 0.3, car 0.4, bus or truck 0.9) and each movement's queue is a capacitor-like stack. A junction serves the conflict-free set of stacks that discharges fastest, a relay with hysteresis propagates spill-back pressure upstream, the city boundary is metered, a share of drivers is rerouted away from high-pressure roads, and a robust Kalman estimator reconstructs queues from 60 m CCTV views with noise, occlusion, outliers and camera failures. Thirteen design iterations were tuned on seeds 1–6 and evaluated in the microscopic simulator SUMO on the OpenStreetMap network of Coimbatore under seven real-time events (normal peak, accident, monsoon rain, festival surge, VIP closure, signal power failure and CCTV failure) on unseen seeds. On the 31-signal Peelamedu–Avinashi corridor, ICTM-Tetris reduced mean time loss per vehicle by {-vsMP07['change']:.1f} % relative to Max-Pressure and {-vsAC07['change']:.1f} % relative to vehicle-actuated control at peak demand ({pf(vsMP07['p'])}, 21 paired runs), and by {-vsMP10['change']:.1f} % and {-vsAC10['change']:.1f} % under oversaturation. On the full 333-signal city network it recorded the lowest delay in {len(winc)} of seven events, {-cAC['change']:.0f} % below actuated control. On the original single-junction SITRA benchmark, ICTM-Tetris v14 lowered the average delay to {mmean['ICTMTetris']:.2f} s/veh from {mmean['Actuated']:.2f} s/veh (actuated) and {mmean['SITRA']:.2f} s/veh (SITRA MPC), and on the public RESCO benchmark, run without re-tuning, it was best on {rwin} of eight networks. Demand in all experiments is synthetic; field calibration and a pilot deployment remain future work."""
    M["RQ"] = """A second research question follows from the first: **can the circuit view be turned into a network-level controller that outperforms established signal control in a realistic microscopic simulation of an Indian city, including under incidents and sensor failures?** Two further hypotheses are tested in Sections 6.18 and 10.16–10.22: Hypothesis 4 (H4 — Network Control): a block-stacking controller with relay pressure, metering and rerouting reduces mean vehicle time loss relative to vehicle-actuated and Max-Pressure control on unseen random seeds; Hypothesis 5 (H5 — Robustness): the reduction holds under accidents, weather, demand surges, road closures, dark signals and camera failures when queues are observed only through imperfect 60 m CCTV."""
    M["CONTRIB"] = """In addition, the ICTM-Tetris part of the study contributes: 5. **A block-stack signal controller** for mixed traffic in which vehicle classes carry weights and a junction places the conflict-free "piece" that discharges fastest, with head-of-line attribution, a service guarantee and a rolling re-placement rule (Section 6.18). 6. **A network layer with electrical semantics:** a hysteretic relay that propagates spill-back pressure upstream, a Zener-style admission clamp, perimeter metering and pressure rerouting priced by measured queue discharge (Sections 6.18.3–6.18.4). 7. **A robust queue estimator** for 60 m CCTV with χ² gating, Huber weighting, lower-bound updates and neighbour-based reconstruction of failed cameras (Section 6.18.5). 8. **A microscopic validation on the real Coimbatore network** in SUMO with seven real-time events, separate tuning and test seeds, paired statistics and full ablations (Sections 8.6–8.8 and 10.16–10.22)."""
    M["ORG"] = """The ICTM-Tetris extension is integrated throughout: Section 3.9 surveys network-level control, Section 6.18 specifies the algorithm (6.18.10: v14 learning and time awareness), Sections 8.6–8.8 describe the SUMO testbed and event suite, Section 9.6 the evaluation protocol, Results R16–R23 (Sections 10.16–10.23) the findings, including the original MATLAB benchmark (R16) and the public RESCO benchmark (R23), Sections 11.4–11.5 the answer to the second research question, Section 12.7 its validity threats and Section 13.6 the validation roadmap. Appendices F–H list code, reproduction commands and full result tables."""

    # ── literature ──
    M["LIT"] = """## {{5.9}} 3.9 Network-Level Adaptive Control, Back-Pressure and Perimeter Metering

Single-junction controllers cannot see spill-back from the next junction. Network approaches address this in four ways. **Back-pressure scheduling** serves the movement with the largest difference between upstream and downstream queues; it was proved throughput-optimal for queueing networks [31] and brought to signal control as Max-Pressure [7], with learned variants [19]–[23]. **Perimeter control** meters inflow at the boundary of a region using its macroscopic fundamental diagram so that the interior never reaches gridlock density [32], [33]. **Deployed adaptive systems** such as SCATS [2], SCOOT [3] and the decentralised SURTRAC [38] adjust splits and cycles from detector data in real time. **Route guidance** shifts demand away from congested links, with the well-known caveat that selfish rerouting can raise total delay [41]. Queue estimation from partial detectors typically uses Kalman filtering [36], made robust to outliers with Huber-type weighting [37]. Benchmarks for comparing these methods on standard networks have recently been published [39].

ICTM-Tetris combines these ingredients in one interpretable, rule-based controller: per-movement stacks weighted by vehicle class for mixed Indian traffic, a placement rule driven by achievable discharge current, an electrical relay and clamp for spill-back, perimeter metering, pressure-priced rerouting and a robust camera estimator. Its contribution is therefore an integration and an engineering validation on a real city network, not a new optimality result."""

    # ── algorithm ──
    lineage_rows = [
        ["v1–v2", "Weighted blocks, per-movement stacks, rolling discharge-time estimate", "Kept (core)", "—"],
        ["v3", "Rate-based rolling re-placement, saturation green, back-pressure, relay, perimeter metering, emergency rotation, diversion", "Kept (core)", "—"],
        ["v4", "Kalman network state, 3-level look-ahead, predictive relay", "Predictive relay kept", "—"],
        ["v5", "Blind-junction rebuild from neighbour counts", "Kept (estimator)", "—"],
        ["v6", "60 m CCTV model, Google-style travel-time flag", "Kept", "—"],
        ["v7 / v7-final", "Generic + special mode; 120 s service guarantee; police failsafe", "Kept", f"{tune['Block-Tetris v7-final']['mean']:.0f}"],
        ["v8", "Back-pressure in weight units", "Rejected as default (lost on test seeds); used only in special mode", "—"],
        ["v9", "Statistics-timed dynamic green; pressure rerouting; stuck-green alert", "Dynamic green rejected; rerouting and alert kept", f"{tune['Block-Tetris v9']['mean']:.0f}"],
        ["v10", "Signal-off in light traffic; self-adjusting fixed green; block area per road", "Kept", f"{tune['Block-Tetris v10']['mean']:.0f}"],
        ["v11", "All of the above on realistic cameras + robust estimator", "Superseded by v12", f"{tune['Block-Tetris v11 (unified)']['mean']:.0f}"],
        ["v12", "v11 without dynamic green", "Kept", f"{tune['Block-Tetris v12']['mean']:.0f}"],
        ["v12b", "Online discharge-time learning; local-only, rate-limited alerts", "Kept", f"{tune['Block-Tetris v12b']['mean']:.0f}"],
        ["v13", "Integration of v4, v6, v7 special mode, v8 (special only), police officers", "Kept", f"{tune['Block-Tetris v13']['mean']:.0f}"],
        ["**ICTM-Tetris**", "v13 + v3 head-of-line attribution", "**Final (network)**", f"**{tune[hol]['mean']:.0f}**"],
        ["**v14**", "Learned arrivals (trend + rhythm), clearance-aware maximum green, camera-noise learning (Section 6.18.10)", "**Final (junction, SITRA bench)**", "—"],
    ]
    M["ALG"] = f"""## {{{{8.18}}}} 6.18 ICTM-Tetris: Block-Stack Network Signal Control

ICTM-Tetris (Intra-City Traffic Management with a Tetris core) extends the circuit view of Sections 6.1–6.17 from one junction to a city network. It keeps the electrical semantics (queues are capacitors, greens are switches, roads are delay lines with a hard capacity, charge is conserved) and adds a decision layer that decides *which* switches close, *how long* they stay closed and *how much* charge is admitted into each road. An animated walk-through of every mechanism in this section accompanies the report (`Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4`); Figs. 6.1–6.6 are frames from it.

### {{{{8.18.1}}}} 6.18.1 Vehicles as Weighted Blocks and Movement Stacks

Mixed Indian traffic is represented by vehicle classes with discharge weights $w_{{bike}}=0.2$, $w_{{auto}}=0.3$, $w_{{car}}=0.4$ and $w_{{bus/truck}}=0.9$, one block corresponding to 7.5 m of lane. For every movement $m$ (left, straight, right or U-turn of an approach) the stack weight is the sum over blocks that have *landed* in the queue:

$$V_m(t)=\\sum_{{i\\in\\mathcal{{Q}}_m(t)}} w_i,\\qquad \\frac{{dV_m}}{{dt}}=i_{{in,m}}(t)-i_{{out,m}}(t)$$

Blocks still moving on the road are counted in the road's charge but not in the stack. In a shared lane the first queued vehicle decides whether the lane moves, so the lane's whole stack is attributed to that vehicle's movement (head-of-line attribution, inherited from v3).

{fig(os.path.join(BUNDLE, 'video/frame_blocks.png'), 'Fig. 6.1. Vehicles become weighted blocks; the stack weight V is the queue (capacitor charge).')}

### {{{{8.18.2}}}} 6.18.2 Junction Placement Rule

Each candidate phase $P$ (a conflict-free set of movements from the junction's signal program) is scored by the stacks it would serve:

$$s_m=\\Big(V_m+a\\,\\frac{{V_m}}{{0.55}}\\,\\mathrm{{age}}_m\\Big)\\,(1-p_{{e(m)}})\\,\\big(1-f_{{e(m)}}^2\\big),\\qquad P^\\ast=\\arg\\max_P \\sum_{{m\\in P}} s_m$$

where $a=0.01$ rewards waiting stacks, $p_{{e(m)}}$ is the relay pressure of the exit road (Section 6.18.3) and $f_{{e(m)}}$ its fill. A green is held until the first of: the served stacks fall below 0.5 W; the exit stops accepting charge for 3 s; another phase could pass more than twice the current discharge current

$$r_m=\\frac{{\\ell_m}}{{\\tau_j}}\\,\\min\\!\\Big(1,\\frac{{V_m}}{{V_k}}\\Big)\\,\\mathbb{{1}}[f_{{e(m)}}<\\lambda_{{e(m)}}]\\,(1-p_{{e(m)}}),\\qquad \\max_P\\sum_{{m\\in P}} r_m>2\\sum_{{m\\in P_{{cur}}}} r_m+0.05$$

or 70 s of green. Here $\\ell_m$ is the lane count, $\\tau_j$ the junction's learned discharge time per weight unit, $V_k=0.4$ W the knee below which a stack discharges linearly, and $\\lambda_e$ the block area of the exit (Section 6.18.6). The minimum green is 15 s (35 s when the junction is saturated); amber 3 s and all-red 2 s are never skipped (the dead-time of Section 6.7). A 120 s service guarantee ends a green early for any movement waiting longer.

{fig(os.path.join(BUNDLE, 'video/frame_junction.png'), 'Fig. 6.2. The junction places pieces: live phase scores, discharge rates and the reason for each switch.')}

### {{{{8.18.3}}}} 6.18.3 Network Layer: Relay, Clamp, Metering and Emergency Rotation

Every road $e$ has a fill $f_e\\in[0,1]$. A relay latches when $f_e\\ge0.8$ (or, predictively, when $f_e+60\\,\\dot f_e\\ge0.8$ with $f_e\\ge0.5$, from v4) and releases below 0.6. A latched road exerts pressure that propagates upstream at half strength per junction and recovers with a soft start:

$$p_e^{{loc}}=\\mathrm{{clip}}\\Big(\\frac{{f_e-0.6}}{{0.4}},0.15,1\\Big),\\qquad p_e=\\max\\big(p_e^{{loc}},\\,0.5\\max_{{d\\in\\mathcal{{D}}(e)}}p_d\\big),\\qquad \\dot p_e\\ge-0.02\\ \\mathrm{{s^{{-1}}}}$$

No block is admitted to a road whose fill exceeds its block area plus 5 % (at most 95 %; the Zener clamp of Section 6.13). When the mean interior fill $A$ exceeds 0.30, movements entering from the city boundary are metered by $\\mu=\\mathrm{{clip}}(1-(A-0.30)/0.15,\\,0.05,\\,1)$; above $A=0.45$ every junction switches to an actuated rotation through all phases until $A<0.35$ (gridlock guard).

{fig(os.path.join(BUNDLE, 'video/frame_network.png'), 'Fig. 6.3. A filling road trips the relay; pressure travels upstream and the gate meters inflow.')}

### {{{{8.18.4}}}} 6.18.4 Pressure Rerouting

Every 60 s each road is priced by its free travel time, its queue divided by the discharge rate actually measured at its stop line, and a capacity penalty, fused with a navigation-app style measured travel time $T_e^{{nav}}$:

$$c_e=\\max\\Big(\\frac{{L_e}}{{v_e}}+\\frac{{Q_e}}{{\\hat\\rho_e}}+300\\,\\max\\Big(0,\\frac{{f_e-0.8}}{{0.2}}\\Big),\\;T_e^{{nav}}\\Big)$$

A road is *hot* when $f_e\\ge0.8$ or $Q_e/\\hat\\rho_e\\ge90$ s. Half of the vehicles whose next three roads include a hot road are offered the cheapest route to their destination, at most once per 120 s. Traffic therefore flows from high pressure to low, as current divides through parallel paths.

{fig(os.path.join(BUNDLE, 'video/frame_reroute.png'), 'Fig. 6.4. Pressure rerouting: a share of drivers headed into a hot road take a route that rejoins later.')}

### {{{{8.18.5}}}} 6.18.5 Robust Queue Estimation from 60 m CCTV

Queues are not observed directly. Each approach lane has a stop-line camera that sees its last 60 m with 8 % noise, occlusion behind heavy vehicles, 2 % outlier frames and possible freezing or failure; entry and exit counts come from neighbouring junctions with 3 % misses. A scalar Kalman filter per lane predicts with KCL (arrivals delayed by the free travel time $D$) and corrects with the camera:

$$Q^-_t=\\mathrm{{clip}}\\big(Q_{{t-1}}+a_{{t-D}}-d_t,\\,0,\\,C\\big),\\qquad R=(0.08z+0.15)^2+(0.3\\,n_h)^2,\\qquad S=P^-+R$$

A reading is rejected when $\\nu^2/S>9$ (χ² gate); accepted innovations beyond $2\\sqrt S$ are Huber-weighted; a queue extending past the view gives the inequality update $Q\\ge z$; identical readings for 60 s while vehicles move mark the camera as frozen; a dead camera falls back to prediction from neighbour counts (v5). The lane estimate is split across movements by the turn mix visible in the camera.

{fig(os.path.join(BUNDLE, 'video/frame_sensing.png'), 'Fig. 6.5. True queue, raw camera readings and the robust estimate, including a rejected outlier and a dead-camera interval.')}

### {{{{8.18.6}}}} 6.18.6 Adaptive Elements

**Discharge learning:** while a lane with a queue above 1 W is served, the junction measures seconds of green per weight unit discharged and updates $\\tau_j\\leftarrow0.8\\tau_j+0.2\\hat\\tau_j$, clipped to [2.5, 9] s, so that rain and heavy-vehicle mixes lengthen planned greens automatically. **Self-adjusting fixed time:** if the minimum green repeatedly outlasts the stack, the junction's minimum shrinks by 1 s (to 7 s) and grows back by 0.5 s when queues remain. **Signal-off in light traffic:** when the junction's total stack weight stays below 0.8 W (no stack above 0.5 W) for 120 s it hands over to give-way rules, and it returns as soon as any stack exceeds 1.2 W or the total exceeds 2 W (after at least 30 s off). **Block area per road:** the fill at which a road counts as full is 0.75, 0.85 or 0.90 for one, two or three lanes, falls by 0.05 after each spill-back (floor 0.60) and relaxes by 0.01 per quiet 5 min.

### {{{{8.18.7}}}} 6.18.7 Context Modes and Failsafes

Normal operation uses the generic rule above. A **special mode** (held 300 s) switches on when the median learned discharge time exceeds 1.12× nominal, the interior fill exceeds 0.25, a camera is dead or a signal is dark; it adds a back-pressure term $V_m-0.25\\,W_{{out}}$ (v8). **Police failsafe:** three officers are dispatched, worst junction first, to dark signals, to local blockages (a green held 30 s with more than 1 W waiting and no discharge while the exits are less than 80 % full, alerted at most once per junction per 10 min) and to jams (exits ≥ 70 % full for 120 s). An officer arrives after 300 s, serves the longest queue first for at most 60 s per arm and leaves after 300 s of calm. Each alert is logged with the junction, the queue, the decision and its justification.

{fig(os.path.join(BUNDLE, 'video/frame_failsafe.png'), 'Fig. 6.6. Failsafes: officer dispatch to a dark signal, the alert record, signal-off and block area per road.')}

### {{{{8.18.8}}}} 6.18.8 Design Lineage and Integration

ICTM-Tetris was reached through thirteen iterations, each tested against the previous one on tuning seeds 1–6 and kept, restricted or rejected on the evidence. Table 6.1 records every step, including the two ideas that made delay worse.

Table 6.1: ICTM-Tetris design lineage. Mean time loss per vehicle on tuning seeds 1–6 across all seven events (SUMO corridor, demand 0.07). Source: `Results/BlockTetris/sumo_tune/`.

{table(["Version", "What it added", "Decision", "Tuning mean (s)"], lineage_rows)}

### {{{{8.18.9}}}} 6.18.9 Computational Cost

One junction decision (scoring all phases, the end-of-green tests and the alert check) takes about 0.12 ms in Python on one CPU core, and the estimator about 12 µs per lane per second. All 31 corridor signals, including estimation, are therefore decided in about 5 ms per simulated second, comfortably within the 1 s control step of a field controller.

### {{{{8.18.10}}}} 6.18.10 v14: Learning and Time Awareness

Version 14 lets every junction learn three things online, with no training data and no offline phase, and uses them to look ahead in time.

**Arrival trend (Holt).** For each approach the detector counts $a_t$ update a level and a trend,
$$\\ell_t=\\alpha a_t+(1-\\alpha)(\\ell_{{t-1}}+\\beta_{{t-1}}),\\qquad \\beta_t=\\gamma(\\ell_t-\\ell_{{t-1}})+(1-\\gamma)\\beta_{{t-1}},$$
with $\\alpha=0.05$, $\\gamma=0.01$, so the expected arrivals in the next $h$ seconds are $A(h)=\\ell h+\\beta\\,h(h+1)/2$.

**Arrival rhythm.** Platoons released by an upstream signal repeat with that signal's cycle. The junction keeps the arrival profile modulo candidate periods $P\\in\\{{30,45,60,90,120\\}}$ s in 5 s bins and trusts a period once its peak-to-mean ratio exceeds 3; the forecast then sums the learned profile over the next $h$ seconds instead of using the trend.

**Clearance-aware maximum green.** At the maximum green $g_{{max}}$ the junction computes the time the current stack needs to clear, $T_c=q/(s-\\lambda)$ with the learned discharge $s$ and arrival rate $\\lambda$, and extends the green up to $1.5\\,g_{{max}}$ only if $T_c$ fits and no other approach has waited more than 90 s. Splitting a nearly cleared stack across two cycles costs an extra amber and start-up loss; this rule avoids it in oversaturation.

**Camera-noise learning.** The innovation $\\nu=z-\\hat q^-$ between the camera reading and the model prediction gives an online estimate of the camera noise, $\\hat\\sigma_\\nu^2\\leftarrow(1-\\eta)\\hat\\sigma_\\nu^2+\\eta\\nu^2$ and $\\hat R=\\max(0,\\hat\\sigma_\\nu^2-q)$, where $q\\approx0.1$ veh² is the arrival (process) noise. The camera gain is set to the steady-state Kalman gain of the random-walk queue model,
$$K=\\frac{{\\sqrt{{q^2+4q\\hat R}}-q}}{{2\\hat R}},\\qquad 0.15\\le K\\le 0.6,$$
so a clean camera keeps its full weight and a camera with noise of 2 vehicles is trusted about four times less, the queue then following the detector counts (KCL).

Two further uses of the forecast were tested and rejected because they did not reduce delay on the tuning seeds: placing pieces on the queue predicted at the start of their green, and holding a green when a vehicle is forecast within 3 s. Table 6.2 lists the evidence.

Table 6.2: v14 learning elements on the SITRA bench (Section 8.4), mean average delay over T1–T14 (s/veh). Chosen on seeds 101–105, confirmed on unseen seeds 201–210. Source: `baselines/bl_ctrl_ictm_tetris.m`, `baselines/test_ictm_tetris.m`.

{table(["Variant", "Tuning seeds 101–105", "Unseen seeds 201–210", "Decision"],
       [["v13 junction (no learning)", "27.89", "27.10", "—"],
        ["+ clearance-aware maximum green", "27.68", "27.00", "Kept"],
        ["+ forecast placement and look-ahead hold", "27.86", "26.98", "Rejected (worse on tuning seeds)"],
        ["+ camera-noise learning (**v14**)", "**27.66**", "**26.88**", "Kept (T13 noise: 19.18 → 17.33 s on unseen seeds)"]])}
"""

    # ── testbed ──
    M["TESTBED"] = f"""## {{{{10.6}}}} 8.6 SUMO Microscopic Testbed on the Coimbatore Network

The ICTM-Tetris evaluation uses the microscopic simulator SUMO [34] (v1.28, driven through libsumo) instead of the fluid plant of Section 6.1, so that car-following, lane changing, insertion delay and gridlock emerge from individual vehicles. Road geometry comes from OpenStreetMap [35] and is converted with netconvert (left-hand traffic, junction joining within 25 m). Signals are placed at exactly the junctions used by the electrical twin: those tagged in OSM plus every junction of three or more arms with at least two major roads. Two networks are used (Fig. 8.4): the **Peelamedu–Avinashi corridor** (31 signals, 112 edges) and the **full Coimbatore network** (333 signals, 1,595 edges).

{fig(os.path.join(FIG, 'fig_sumo_map.png'), 'Fig. 8.4. SUMO network of Coimbatore (333 signals) with the Peelamedu–Avinashi test corridor highlighted.', '5.6in')}

Table 8.4: SUMO vehicle classes and block weights. Source: `blocktetris/sumo_experiments.py`.

{table(["Class", "Share", "Block weight (W)", "Length (m)", "Max speed (m/s)", "Accel (m/s²)"],
       [["Motorcycle", "45 %", "0.2", "2.2", "16.7", "3.0"], ["Auto-rickshaw", "15 %", "0.3", "3.0", "13.9", "1.6"],
        ["Car", "30 %", "0.4", "4.3", "16.7", "2.4"], ["Bus / truck", "10 %", "0.9", "10.0", "13.9", "1.0"]])}

Demand is generated as Poisson trips between boundary roads, weighted by road class and lane count, over a 90-minute morning peak with intensity $\\lambda(t)=\\lambda_0\\,[0.7+0.9\\,e^{{-((t-2400)/1000)^2}}]$. The corridor is run at $\\lambda_0=0.07$ (peak) and 0.10 (oversaturated) vehicles per second per weighted entry lane, the city at 0.03. Vehicles stuck for 300 s are removed by SUMO (teleports) and counted.

## {{{{10.7}}}} 8.7 Real-Time Event Suite

Table 8.5: Real-time events injected in SUMO. Events run from 25 to 45 min of the 90-min peak unless stated. Source: `blocktetris/sumo_experiments.py`.

{table(["Event", "Injection in SUMO", "Duration"],
       [["Normal peak", "Peak demand only", "—"],
        ["Accident", "Stopped crash vehicles block all but one lane of the busiest road; speed limit 3 m/s", "20 min"],
        ["Monsoon rain", "All vehicle types: headway τ × 1.6, speed factor × 0.8", "30 min"],
        ["Festival surge", "Demand × 2.5 at the three busiest entry roads", "20 min"],
        ["VIP closure", "Three busiest roads barricaded (0.1 m/s), routing avoids them", "10 min"],
        ["Signal power failure", "Two busiest signals switched off (give-way rules)", "20 min"],
        ["CCTV failure", "Cameras of the two busiest junctions dead", "20 min"]])}

## {{{{10.8}}}} 8.8 Sensing Model

ICTM-Tetris observes the network only through the 60 m camera model of Section 6.18.5 and neighbour counts. Max-Pressure is given exact halting-vehicle counts per lane, and SUMO's actuated controller uses its own induction loops; cyclic controllers measure flows from lane entry counts. The comparison is therefore conservative for ICTM-Tetris on sensing.
"""

    # ── evaluation protocol ──
    M["EVAL"] = f"""## {{{{11.6}}}} 9.6 Evaluation Protocol for ICTM-Tetris

**Metric.** Mean time loss per vehicle: SUMO's time loss plus departure delay for every trip, with unfinished vehicles and vehicles never inserted counted up to the 90-min horizon, so that a controller cannot look better by blocking entry.

**Seeds.** All design decisions in Table 6.1 were made on seeds 1–6. Reported corridor results use seeds 11–13 and city results seeds 11–12, which no tuning run used. Every controller sees identical demand and events for a given seed (common random numbers), so comparisons are paired: 21 pairs on the corridor (7 events × 3 seeds) and 14 in the city. Differences are tested with the Wilcoxon signed-rank test [40].

Table 9.2: Baseline controllers in the SUMO evaluation. All drive the same netconvert phase sets with 3 s amber and 2 s all-red.

{table(["Controller", "Logic", "Implementation", "Sensing"],
       [["Fixed-40", "40 s per phase, cyclic", "This study", "None"],
        ["Actuated", "Gap-out actuated control", "SUMO built-in (not written for this study)", "SUMO induction loops"],
        ["Max-Pressure", "Varaiya [7]: every 10 s serve max Σ(queue in − 0.25·vehicles out)", "This study", "Exact lane counts"],
        ["SITRA MPC", "The MPC of Section 6.3, generalised to n phases", "Port of `mpcSignalModel.m`", "Exact queues"],
        ["SCOOT-like", "Webster plan from measured flows every 5 min", "Simplified re-implementation", "Lane entry counts"],
        ["SCATS-like", "Cycle follows worst degree of saturation, splits follow DS", "Simplified re-implementation", "Lane entry counts"],
        ["ICTM-Tetris", "Section 6.18", "This study", "60 m CCTV + counts (Section 8.8)"]])}

SCOOT-like and SCATS-like are simplified re-implementations of the published logic, not the commercial products, and are reported for completeness only.
"""

    # ── results ──
    sitra_rows = []
    for s, v in S["sitra"].items():
        best = min(v, key=v.get)
        cells = [f"**{v[c]:.1f}**" if c == best else f"{v[c]:.1f}" for c in ["SITRA", "Webster", "Actuated", "MaxPressure", "BlockTetris"]]
        sitra_rows.append([s, S["sitra_names"][s]] + cells)

    def ev_rows(T, names):
        rows = []
        for e in EVENTS:
            best = min(names, key=lambda n: T[n]["events"][e])
            rows.append([EVT[e]] + [f"**{T[n]['events'][e]:.0f}**" if n == best else f"{T[n]['events'][e]:.0f}" for n in names])
        best = min(names, key=lambda n: T[n]["mean"])
        rows.append(["**Mean**"] + [f"**{T[n]['mean']:.0f}**" if n == best else f"{T[n]['mean']:.0f}" for n in names])
        return rows

    def pair_rows(P, names):
        return [[SHORT[b].replace("**", ""), f"{P[f'{FINAL}|{b}']['wins']} / {P[f'{FINAL}|{b}']['n']}",
                 f"{P[f'{FINAL}|{b}']['change']:+.1f} %", pf(P[f'{FINAL}|{b}']['p'])] for b in names]

    cn = ["Fixed-40", "SITRA-MPC", "SCOOT-like", "SCATS-like", "Actuated", "MaxPressure", FINAL]
    etwin = [["Normal peak", 570, 489, 737, 483, 699, 452, 190, 185, 187], ["Accident", 623, 609, 761, 557, 770, 512, 203, 207, 198],
             ["Monsoon rain", 619, 601, 857, 552, 727, 494, 248, 228, 233], ["Festival surge", 841, 792, 996, 782, 1027, 688, 352, 367, 343],
             ["VIP closure", 741, 739, 776, 623, 873, 662, 233, 202, 205], ["Signal power failure", 518, 636, 644, 537, 819, 600, 227, 214, 178],
             ["CCTV failure", 570, 489, 737, 483, 699, 452, 197, 194, 192]]
    lin_tab = [["MaxPressure", "Max-Pressure"], ["Actuated", "Actuated"], ["Block-Tetris v7-final", "BT v7-final (perfect queue view)"],
               ["Block-Tetris v7-final (real camera, no estimator)", "BT v7-final on real cameras, no estimator"],
               ["Block-Tetris v7-final + reroute", "BT v7-final + pressure rerouting"],
               ["Block-Tetris v10 (no reroute)", "BT v10 without rerouting"], ["Block-Tetris v10", "BT v10"],
               ["Block-Tetris v10 (real camera, no estimator)", "BT v10 on real cameras, no estimator"],
               ["Block-Tetris v11 (unified)", "BT v11 (real cameras + estimator)"], ["Block-Tetris v12", "BT v12"],
               ["Block-Tetris v12 (oracle camera)", "BT v12 with perfect camera"], ["Block-Tetris v13 (no police)", "BT v13 without police"],
               ["Block-Tetris v13 (no v4/v6 prediction)", "BT v13 without predictive relay / travel-time fusion"],
               ["Block-Tetris v13 (no special mode)", "BT v13 without special mode"], ["Block-Tetris v13", "BT v13"],
               [hol, "**ICTM-Tetris** (v13 + head-of-line)"]]
    lin_tab = [[l, f"{tune[k]['mean']:.0f}"] + [f"{tune[k]['events'][e]:.0f}" for e in EVENTS] for k, l in lin_tab if k in tune]
    resco_rows = []
    for m in RS["maps"]:
        t = RS["table"][m]
        cols = ["SUMO-static", "Actuated", "MaxPressure", "ICTM-Tetris"]
        b = min(cols, key=lambda c: t[c]["mean"])
        resco_rows.append([RESCO_PRETTY[m], str(RESCO_SIG[m])] +
                          [(f"**{t[c]['mean']:.1f}**" if c == b else f"{t[c]['mean']:.1f}") + f" ± {t[c]['sd']:.1f}" for c in cols])
    not_best07 = [e for e in EVENTS if e not in win07]
    not_best10 = [e for e in EVENTS if e not in win10]

    mrows = []
    for x in MSCN:
        v = {c: float(MD[(x, c)]["AvgDelay_s"]) for c in MCTRL}
        b = min(v, key=v.get)
        mrows.append([x, MNAME[x]] + [f"**{v[c]:.2f}**" if c == b else f"{v[c]:.2f}" for c in MCTRL])
    b = min(mmean, key=mmean.get)
    mrows.append(["", "**Mean T1–T14**"] + [f"**{mmean[c]:.2f}**" if c == b else f"{mmean[c]:.2f}" for c in MCTRL])
    crows = []
    for x in MSCN:
        if not MD[(x, "ICTMTetris")]["ClearTime_s"] or MD[(x, "ICTMTetris")]["ClearTime_s"] == "NaN":
            continue
        cells = []
        for c in MCTRL:
            r = MD[(x, c)]
            ct = "not cleared" if r["ClearTime_s"] in ("", "NaN") else f"{float(r['ClearTime_s']):.0f} s"
            cells.append(f"{ct} / {float(r['ExcessVehS']):.0f}")
        crows.append([x, MNAME[x]] + cells)
    M["RES"] = f"""## {{{{12.17}}}} 10.16 Result R16: ICTM-Tetris on the SITRA Benchmark (T1–T14)

ICTM-Tetris runs in the original MATLAB benchmark of Sections 8.4–8.5 as `bl_ctrl_ictm_tetris.m`, with the same plant, arrivals, scenarios, fault injection and metrics as the four existing controllers; their published numbers are unchanged. The benchmark has one junction, so the network layers have nothing to act on and the junction logic of Section 6.18 with the v14 learning of Section 6.18.10 decides alone. Its v3 core was first ported line by line and reproduces the earlier Python implementation exactly (largest relative difference 0.0000 %; `test_ictm_tetris.m`).

ICTM-Tetris v14 has the lowest average delay in **{mbest} of 14 scenarios** and a mean of **{mmean['ICTMTetris']:.2f} s/veh**, {100 * (1 - mmean['ICTMTetris'] / mmean['Actuated']):.0f} % below vehicle-actuated control and {100 * (1 - mmean['ICTMTetris'] / mmean['SITRA']):.0f} % below the SITRA MPC (Table 10.13). On ten further seeds never used for any design choice (201–210) its mean is 26.88 s/veh against 31.08 s/veh for actuated control.

Table 10.13: Average control delay (s/veh) on the SITRA benchmark, T1–T14, mean of seeds 101–105 (MATLAB `run_baseline_comparison.m`). Best per scenario in bold. Source: `Results/baselines/baseline_comparison.csv`.

{table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris v14"], mrows)}

{fig('Results/baselines/fig2_delay_vs_demand.png', 'Fig. 10.15. Average delay versus demand, T1–T4 (mean ± 1 sd over seeds), with Highway Capacity Manual level-of-service bands.')}

{evblock('12.17.1', 'Fig. 10.15', 'Fig. 10.15. SITRA benchmark with ICTM-Tetris v14.', 'x: total entering demand (veh/s); y: average control delay (s/veh, log scale).', 'SITRA MPC, Webster, Actuated, Max-Pressure, ICTM-Tetris (gold).', 'The single-junction decision rule against the four original controllers on the original plant, from light to oversaturated demand.', '`baselines/run_baseline_comparison.m`, `Results/baselines/`.', 'Layer L4 control decision, Layer L5 metric.', 'Serving the stack with the largest achievable discharge current and ending green when that current collapses combines the actuated gap-out advantage of Section 11.3 with queue awareness on every approach; the clearance-aware maximum green avoids splitting nearly cleared stacks when demand exceeds the B4 capacity.')}

**Recovery after events.** The benchmark also measures how fast each controller returns to its own event-free run after an event (clearance time) and the extra vehicle-seconds of queue until then (excess). Table 10.13a lists both. ICTM-Tetris has the smallest excess in seven of the ten event scenarios (and is within 0.1 % of the smallest in T10) and the shortest clearance after the congested start (T8), the incident (T9) and the signal fault (T14); after the Part 8 surge (T6, T7) it clears within 2–9 s of the fastest controller. Two properties of this metric matter when reading it. First, it is relative to each controller's own baseline: fixed-time Webster scores 0 s under the sensor faults T12 and T13 because it never reads a sensor, while its absolute delay there remains far higher (Table 10.13). Second, under sensor noise (T13) ICTM-Tetris still drifts further from its own clean run than the SITRA MPC, whose fixed cycle structure filters noise; camera-noise learning reduced this drift (clearance 114 → 73 s), and closing the rest of the gap is open work.

Table 10.13a: Clearance time / excess queue (veh·s) after the event, mean of seeds 101–105. Source: `Results/baselines/baseline_comparison.csv`.

{table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris v14"], crows)}

{fig('Results/baselines/fig7_clearance_time.png', 'Fig. 10.15a. Clearance time after the event, scenarios T5–T8 (mean ± sd over seeds; red cross = not cleared within the run). Rendered in MATLAB.')}

## {{{{12.18}}}} 10.17 Result R17: Electrical-Twin Network Results

Before the SUMO study, ICTM-Tetris versions were developed in a network extension of the circuit plant (36-junction corridor, Kirchhoff-conserving delay lines, the same seven events). Table 10.14 lists those results for completeness.

Table 10.14: Electrical-twin corridor, mean delay per unit of traffic (s), 4 seeds. Source: `Results/BlockTetris/realtime/`.

{table(["Event", "Fixed-40", "SCOOT-like", "SCATS-like", "Actuated", "Max-Pressure", "Fixed + police", "BT v3", "BT v7", "BT v7-final"], etwin)}

These margins (2.3–3.7×) are **not** used as headline results. In the electrical twin the baselines served one approach at a time (split phasing) while Block-Tetris chose among all conflict-free movement sets, which favours Block-Tetris structurally. The SUMO evaluation that follows gives every controller the same phase sets and is the authoritative comparison.

## {{{{12.19}}}} 10.18 Result R18: SUMO Corridor, Peak Demand

Table 10.15: SUMO Peelamedu–Avinashi corridor, demand 0.07, test seeds {', '.join(map(str, c07['seeds']))}. Mean time loss per vehicle (s); best per event in bold. Source: `Results/BlockTetris/sumo_peelamedu/results_x0.07.json`.

{table(["Event"] + [SHORT[n].replace("**", "") for n in cn], ev_rows(T07, cn))}

ICTM-Tetris has the lowest delay in {len(win07)} of 7 events{(' (the exception: ' + ', '.join(EVT[e].lower() for e in not_best07) + ')') if not_best07 else ''} and the lowest mean, {m07:.0f} s against {T07['MaxPressure']['mean']:.0f} s for Max-Pressure and {T07['Actuated']['mean']:.0f} s for Actuated. The paired comparison (Table 10.16) is significant against every baseline.

Table 10.16: Paired comparison of ICTM-Tetris with each baseline, corridor, demand 0.07 (21 pairs: 7 events × 3 seeds).

{table(["ICTM-Tetris vs", "Runs where ICTM-Tetris is lower", "Change in mean delay", "Wilcoxon"], pair_rows(P07, ['Fixed-40', 'SITRA-MPC', 'SCOOT-like', 'SCATS-like', 'Actuated', 'MaxPressure', 'Block-Tetris v7-final', 'Block-Tetris v12']))}

{fig(os.path.join(FIG, 'fig_corridor_events.png'), 'Fig. 10.16. SUMO corridor: mean time loss per vehicle by event at (a) peak and (b) high demand, test seeds.')}

{evblock('12.19.1', 'Fig. 10.16', 'Fig. 10.16. SUMO corridor, both demand levels.', 'x: real-time event; y: mean time loss per vehicle (s), linear.', 'Fixed-40 (grey), SITRA MPC (purple), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black).', 'Relative performance of five controllers under seven events on unseen seeds.', '`blocktetris/sumo_experiments.py`, `Results/BlockTetris/sumo_peelamedu/`.', 'Layer L4 control decision applied to a microscopic Layer L1 plant; Layer L5 metric.', f'Absolute values are high because demand is set so that every controller is congested ({unfinished} of trips do not finish within 90 min); only relative heights are meaningful. ICTM-Tetris is lowest because it avoids pushing blocks into full roads and reroutes part of the demand around them.')}

## {{{{12.20}}}} 10.19 Result R19: SUMO Corridor, Oversaturated Demand

Table 10.17: SUMO corridor, demand 0.10, test seeds. Mean time loss per vehicle (s). Source: `Results/BlockTetris/sumo_peelamedu/results_x0.1.json`.

{table(["Event"] + [SHORT[n].replace("**", "") for n in cn], ev_rows(T10, cn))}

Under oversaturation ICTM-Tetris is lowest in {len(win10)} of 7 events{(' (the exception: ' + ', '.join(EVT[e].lower() for e in not_best10) + ')') if not_best10 else ''}, with mean {m10:.0f} s against {T10['MaxPressure']['mean']:.0f} s (Max-Pressure) and {T10['Actuated']['mean']:.0f} s (Actuated).

Table 10.18: Paired comparison, corridor, demand 0.10 (21 pairs).

{table(["ICTM-Tetris vs", "Runs where ICTM-Tetris is lower", "Change in mean delay", "Wilcoxon"], pair_rows(P10, ['Fixed-40', 'SITRA-MPC', 'SCOOT-like', 'SCATS-like', 'Actuated', 'MaxPressure', 'Block-Tetris v7-final', 'Block-Tetris v12']))}

Without the police failsafe, ICTM-Tetris still reduces delay by {-npMP07['change']:.1f} % (peak, {pf(npMP07['p'])}) and {-npMP10['change']:.1f} % (oversaturated, {pf(npMP10['p'])}) relative to Max-Pressure, so the result does not depend on the officers.

## {{{{12.21}}}} 10.20 Result R20: Full Coimbatore Network (333 Signals)

Table 10.19: SUMO full city, demand 0.03, seeds {', '.join(map(str, city['seeds']))}. Mean time loss per vehicle (s). Source: `Results/BlockTetris/sumo_city/results_x0.03.json`.

{table(["Event", "Fixed-40", "SITRA MPC", "Actuated", "Max-Pressure", "ICTM-Tetris"], ev_rows(TC, ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL]))}

ICTM-Tetris has the lowest delay in {len(winc)} of 7 events and in every one of the {cAC['n']} paired runs against each baseline: {cAC['change']:+.0f} % vs Actuated, {cSI['change']:+.0f} % vs SITRA MPC, {cMP['change']:+.0f} % vs Max-Pressure and {cFX['change']:+.0f} % vs Fixed-40 (Wilcoxon {pf(cAC['p'])}). It also completes the most trips ({100 * TC[FINAL]['served']:.0f} % within 90 min against {100 * TC['Actuated']['served']:.0f} % for Actuated). Max-Pressure locks up in parts of the city ({TC['MaxPressure']['teleports']:.0f} vehicles removed as stuck per run against {TC['Actuated']['teleports']:.0f} for Actuated), so the comparison with Actuated is the meaningful one.

{fig(os.path.join(FIG, 'fig_city_events.png'), 'Fig. 10.17. Full Coimbatore network: mean time loss per vehicle by event.')}

{evblock('12.21.1', 'Fig. 10.17', 'Fig. 10.17. Full city, 333 signals.', 'x: real-time event; y: mean time loss per vehicle (s).', 'Fixed-40, SITRA MPC, Actuated, Max-Pressure, ICTM-Tetris.', 'City-wide performance under the seven events.', '`blocktetris/sumo_experiments.py --name city`, `Results/BlockTetris/sumo_city/`.', 'Layer L4 decisions at 333 junctions; Layer L5 metric.', 'The city has many parallel routes, so pressure rerouting and perimeter metering have more room to act than on the corridor; the larger margin should be read with the caveats of Section 12.7.')}

## {{{{12.22}}}} 10.21 Result R21: Ablation and Design Lineage

Table 10.20 (tuning seeds 1–6) isolates what each part contributes. Removing a part and re-running all 42 tuning cases shows its effect; the corresponding test-seed check for rerouting is significant at both demand levels ({rg07['change']:+.1f} %, {pf(rg07['p'])}; {rg10['change']:+.1f} %, {pf(rg10['p'])}).

Table 10.20: Ablations and versions, SUMO corridor, demand 0.07, tuning seeds 1–6, mean time loss (s). Source: `Results/BlockTetris/sumo_tune/`.

{table(["Variant", "Mean"] + [EVT[e] for e in EVENTS], lin_tab)}

{fig(os.path.join(FIG, 'fig_ablation.png'), 'Fig. 10.18. Contribution of each component (tuning seeds); dashed line: Max-Pressure.')}

{fig(os.path.join(FIG, 'fig_lineage.png'), 'Fig. 10.19. Design lineage from v7-final to ICTM-Tetris (tuning seeds, all seven events).')}

{evblock('12.22.1', 'Figs. 10.18 and 10.19', 'Fig. 10.18 / 10.19. Ablation and lineage.', 'y: variant; x: mean time loss per vehicle (s).', 'Black: ICTM-Tetris; orange: Max-Pressure; green: Actuated; blue: intermediate versions.', 'Which parts of ICTM-Tetris carry its advantage, and which tried ideas did not help.', '`blocktetris/sumo_tune.py`, `Results/BlockTetris/sumo_tune/jobs/`.', 'Layer L4 design.', 'Realistic cameras cost the v7-final logic 12 % until the robust estimator is added; statistics-timed dynamic green (v9) adds delay and was removed; rerouting, police at dark signals, prediction and head-of-line attribution each reduce delay.')}

## {{{{12.23}}}} 10.22 Result R22: Estimation, Failsafes and Runtime

Table 10.21: ICTM-Tetris internal behaviour on the corridor, test seeds (mean per 90-min run).

{table(["Quantity", "Demand 0.07", "Demand 0.10"],
       [["Lane-queue RMSE, robust estimator (W)", f"{est07['est_rmse']:.2f}", f"{est10['est_rmse']:.2f}"],
        ["Lane-queue RMSE, raw 60 m camera (W)", f"{est07['cam_rmse']:.2f}", f"{est10['cam_rmse']:.2f}"],
        ["Camera readings rejected by χ² gate", f"{est07['rejected']:.0f}", f"{est10['rejected']:.0f}"],
        ["Police alerts", f"{est07['police_alerts']:.1f}", f"{est10['police_alerts']:.1f}"],
        ["Officer dispatches", f"{est07['police_dispatches']:.1f}", f"{est10['police_dispatches']:.1f}"],
        ["Vehicles rerouted", f"{est07['reroutes']:.0f}", f"{est10['reroutes']:.0f}"],
        ["Trips completed within 90 min", f"{100 * est07['served']:.0f} %", f"{100 * est10['served']:.0f} %"],
        ["Stuck vehicles removed (teleports)", f"{est07['teleports']:.0f}", f"{est10['teleports']:.0f}"]])}

{fig(os.path.join(FIG, 'fig_estimator.png'), 'Fig. 10.20. Lane-queue estimation error: raw camera vs robust estimator.', '4.6in')}

The estimator matters most when queues extend beyond the camera's 60 m view, where it reduces the error from {est10['cam_rmse']:.1f} W to {est10['est_rmse']:.1f} W. Police alerts are rare (a few per 90 min) because they are raised only for local blockages and rate-limited. One junction decision takes about 0.12 ms (Section 6.18.9).

## {{{{12.24}}}} 10.23 Result R23: Public RESCO Benchmark

To test ICTM-Tetris on networks never used in its development, it was run on the RESCO benchmark [39]: eight SUMO scenarios, six on real road networks of Cologne and Ingolstadt (1 to 21 signals) with their own calibrated demand, and two synthetic 4×4 grids. RESCO's own metric is used (mean time loss plus departure delay per vehicle, unfinished and never-inserted vehicles included, teleporting disabled), over five seeds. **No ICTM-Tetris parameter was changed for these networks**; the police layer is switched off because officers are not part of the benchmark. All controllers run in the same harness and SUMO version with each network's own phases, 3 s amber and 2 s all-red.

ICTM-Tetris is best on **{rwin} of eight networks**, tied on {rtie} and behind on {rlose} (Table 10.22). Its largest gains are on the 4×4 grid (more than halving Max-Pressure's delay) and the 4×4 avenues; it is behind Max-Pressure on the single Cologne junction (about 10 %) and behind SUMO's actuated control on the Ingolstadt corridor and region, where some seeds lock up for every adaptive controller.

Table 10.22: RESCO benchmark, mean delay per vehicle (s, mean ± sd over 5 seeds). Best per network in bold. Source: `Results/BlockTetris/resco/results.json`.

{table(["Network", "Signals", "Fixed (map program)", "Actuated", "Max-Pressure", "ICTM-Tetris"], resco_rows)}

Three points qualify this result. (i) RESCO's own fixed-time and Max-Pressure code could not be run as the reference on SUMO 1.28 (its Max-Pressure held one phase for the whole hour), so the baselines are this study's implementations; RESCO's published Max-Pressure delays, obtained with an older SUMO, match ours on the Cologne single junction and region and differ elsewhere, so cross-paper numbers are context only. (ii) On the Ingolstadt networks some approach lanes are only about 1 m long, so the queue stands upstream inside an unsignalised junction; a stop-line camera sees 60 m back regardless of how SUMO splits the road, and the sensor model was corrected to do the same for every controller (the first run, which deadlocked Max-Pressure and ICTM-Tetris there, is kept in the result files). (iii) The signal-off rule for light traffic (Section 6.18.6) darkened many German junctions for a large share of the hour; it helped on the Ingolstadt corridor and hurt elsewhere, which shows that this rule needs local calibration.
"""

    # ── final evaluation ──
    M["FINAL"] = f"""## {{{{13.4}}}} 11.4 ICTM-Tetris: Objectives and Headline Answer

Table 11.2: ICTM-Tetris objectives achievement matrix.

{table(["#", "Objective", "Criterion", "Evidence", "Achieved?"],
       [["7", "Network controller beats actuated control", "Lower mean delay, p < 0.05, unseen seeds", f"Tables 10.16, 10.18: {vsAC07['change']:+.1f} % / {vsAC10['change']:+.1f} %", "Yes"],
        ["8", "Beats Max-Pressure", "Lower mean delay, p < 0.05", f"{vsMP07['change']:+.1f} % / {vsMP10['change']:+.1f} %", "Yes"],
        ["9", "Robust to incidents and failures", "Best or near-best in all 7 events", f"Best in {len(win07)}/7 (peak), {len(win10)}/7 (oversaturated), {len(winc)}/7 (city)", "Yes"],
        ["10", "Works on realistic sensing", "60 m CCTV with faults, no oracle", "Table 10.21, Fig. 10.20", "Yes"],
        ["11", "Scales to a city", "333 signals, real time", f"Table 10.19; 0.12 ms per decision", "Yes"],
        ["12", "Holds on networks never used in development", "Public benchmark, no re-tuning", f"Table 10.22: best on {rwin}/8 RESCO networks, tied on {rtie}", "Partly"],
        ["13", "Single-junction bench (original MATLAB)", "Lowest delay T1–T14", f"Table 10.13: best in {mbest}/14, {mmean['ICTMTetris']:.2f} s/veh", "Yes"],
        ["14", "Validated on real traffic", "Field data or pilot", "—", "Not yet (Section 13.6)"]])}

**Headline answer to the second research question.** In microscopic simulation on the real Coimbatore road network with synthetic demand, ICTM-Tetris reduced mean vehicle time loss by {-vsAC07['change']:.0f}–{-vsAC10['change']:.0f} % relative to vehicle-actuated control and by {-vsMP10['change']:.0f}–{-vsMP07['change']:.0f} % relative to Max-Pressure on the corridor, and by {-cAC['change']:.0f} % relative to actuated control on the full city, with every comparison significant on seeds not used for tuning. Hypotheses H4 and H5 are supported in simulation.

## {{{{13.5}}}} 11.5 Why ICTM-Tetris Wins, and Where It Is Weakest

1. **It ends greens on physics, not on timers.** Like actuated gap-out (Section 11.3) it stops serving a stack whose discharge current has collapsed, but it compares currents across all phases, so a nearly empty approach never holds a green while a full one waits.
2. **It never pushes blocks where they cannot land.** The (1 − f²) back-pressure, the relay and the clamp stop a junction from filling a road whose exit is blocked, which is how spill-back gridlock starts.
3. **It uses spare network capacity.** Pressure rerouting moves part of the demand onto parallel roads before a hot road saturates; the gain grows with the number of alternative routes, which explains the larger city margin.
4. **It degrades gracefully.** The estimator keeps the stacks usable when cameras are noisy or dead, and officers restore discharge at dark signals, where every other controller loses the junction.

Its weakest case is the {EVT[wk[1]].lower()} at {wk[2]}, where its delay is {100 * wk[0]:+.1f} % relative to the best baseline ({SHORT[wk[3]]}): a surge concentrated on a few entry roads leaves little spare capacity to reroute into, and every controller converges towards the saturation flow of the bottleneck.
"""

    # ── threats ──
    M["THREATS"] = """## {{14.7}} 12.7 Threats to Validity Specific to ICTM-Tetris

1. **Synthetic demand.** Origin–destination patterns, volumes and the vehicle mix are assumed, not measured; absolute delays are not predictions for Coimbatore and only relative comparisons are reported.
2. **Inferred signal layout.** OpenStreetMap tags 20 of the city's signals; the rest are inferred from road classes.
3. **Tuning asymmetry.** ICTM-Tetris was refined through thirteen versions on seeds 1–6 of the same networks and events, while baselines use published or default parameters. Separate test seeds remove seed-level overfitting but not scenario-level overfitting; a benchmark on networks never used in development is needed (Section 13.6).
4. **Lane-based simulation.** SUMO keeps vehicles in lanes; Indian two-wheelers filter through gaps, which raises real saturation flows and changes queue shapes. Pedestrians are not modelled; the 120 s service guarantee stands in for pedestrian phases.
5. **Behavioural assumptions.** Half of drivers are assumed to follow rerouting advice and three officers to arrive in 5 min; both strongly affect the incident results.
6. **Oversaturated city runs.** Only about half of the city trips finish within 90 min for every controller, and Max-Pressure gridlocks city-wide; the city margin is likely an upper bound.
7. **Electrical-twin margins.** The 2.3–3.7× margins of Table 10.14 come from a structural advantage in that model and are not claimed.
8. **Single simulator.** All microscopic results come from SUMO. The public RESCO benchmark (Result R23) is a first out-of-sample check on other cities; ICTM-Tetris was not best on all of its networks, and its baselines there are this study's implementations.
9. **Relative recovery metric.** Clearance time compares each controller with its own event-free run; a controller that ignores sensors scores well on sensor faults by construction. Absolute delay (Table 10.13) is the primary measure.
"""

    M["FUTURE"] = """## {{15.6}} 13.6 Validation Roadmap for ICTM-Tetris

1. **Public benchmark, second round.** The first RESCO run (Result R23) leaves three networks where ICTM-Tetris is not best (Cologne single junction, Ingolstadt corridor and region). Next: calibrate the signal-off rule per network, compare against RESCO's own baseline code once it runs on current SUMO, and add the learned RESCO agents.
2. **Baseline parity.** Tune Max-Pressure and actuated parameters with the same budget used for ICTM-Tetris.
3. **Calibration with real counts.** Replace synthetic demand with CCTV counts from at least five Coimbatore junctions over morning and evening peaks.
4. **Hardware-in-the-loop.** Run the decision layer on the field-controller hardware of Sections 13.1–13.2 against live SUMO, verifying the 1 s control deadline and conflict monitoring.
5. **Single-junction pilot.** Shadow mode (recommendations logged beside the existing controller), then supervised operation at one junction with before–after travel-time measurement.
"""

    M["CONCL"] = f"""The second part of this research turned the circuit view into a network controller. **ICTM-Tetris** treats vehicles as weighted blocks, queues as capacitor stacks and roads as clamped delay lines, and adds relay pressure, perimeter metering, pressure rerouting, robust camera estimation and police failsafes. In microscopic SUMO simulation of the real Coimbatore network under seven real-time events and on unseen seeds, it reduced mean vehicle time loss by {-vsMP07['change']:.1f} % relative to Max-Pressure and {-vsAC07['change']:.1f} % relative to actuated control on the Peelamedu–Avinashi corridor at peak demand, by {-vsMP10['change']:.1f} % and {-vsAC10['change']:.1f} % under oversaturation, and by {-cAC['change']:.0f} % relative to actuated control on the 333-signal city network. On the original SITRA MATLAB benchmark, version 14, which adds online learning of arrival trends, platoon rhythm and camera noise, gave the lowest delay in {mbest} of 14 scenarios ({mmean['ICTMTetris']:.2f} s/veh against {mmean['Actuated']:.2f} for actuated control), and on the public RESCO benchmark, without re-tuning, it was best on {rwin} of eight networks. These results rest on synthetic demand and simulation; calibration with real counts and a pilot junction are the next steps."""

    M["DATA"] = """The ICTM-Tetris code, SUMO networks and all result files are in the same repository (`blocktetris/`, `Results/BlockTetris/`); reproduction commands are listed in Appendix G."""
    M["AI"] = """The ICTM-Tetris algorithm code, SUMO experiment harness, statistical analysis, figures and explainer video were developed with the assistance of an AI coding assistant (Claude, Anthropic) under the direction of the authors, who are responsible for the design decisions, results and their interpretation."""

    M["REFS"] = """[31] L. Tassiulas and A. Ephremides, “Stability properties of constrained queueing systems and scheduling policies for maximum throughput in multihop radio networks,” IEEE Transactions on Automatic Control, vol. 37, no. 12, pp. 1936–1948, Dec. 1992.

[32] N. Geroliminis and C. F. Daganzo, “Existence of urban-scale macroscopic fundamental diagrams: Some experimental findings,” Transportation Research Part B: Methodological, vol. 42, no. 9, pp. 759–770, 2008.

[33] M. Keyvan-Ekbatani, A. Kouvelas, I. Papamichail, and M. Papageorgiou, “Exploiting the fundamental diagram of urban networks for feedback-based gating,” Transportation Research Part B: Methodological, vol. 46, no. 10, pp. 1393–1403, 2012.

[34] P. A. Lopez et al., “Microscopic traffic simulation using SUMO,” in Proc. 21st IEEE International Conference on Intelligent Transportation Systems (ITSC), 2018, pp. 2575–2582.

[35] M. Haklay and P. Weber, “OpenStreetMap: User-generated street maps,” IEEE Pervasive Computing, vol. 7, no. 4, pp. 12–18, 2008.

[36] R. E. Kalman, “A new approach to linear filtering and prediction problems,” Transactions of the ASME – Journal of Basic Engineering, vol. 82, pp. 35–45, 1960.

[37] P. J. Huber, “Robust estimation of a location parameter,” The Annals of Mathematical Statistics, vol. 35, no. 1, pp. 73–101, 1964.

[38] S. F. Smith, G. J. Barlow, X.-F. Xie, and Z. B. Rubinstein, “SURTRAC: Scalable urban traffic control,” in Proc. Transportation Research Board 92nd Annual Meeting, 2013.

[39] J. Ault and G. Sharon, “Reinforcement learning benchmarks for traffic signal control,” in Proc. NeurIPS Datasets and Benchmarks Track, 2021.

[40] F. Wilcoxon, “Individual comparisons by ranking methods,” Biometrics Bulletin, vol. 1, no. 6, pp. 80–83, 1945.

[41] D. Braess, “Über ein Paradoxon aus der Verkehrsplanung,” Unternehmensforschung, vol. 12, pp. 258–268, 1968."""

    full_rows = lambda T: [[SHORT.get(n, n).replace("**", "")] + [f"{T[n]['events'][e]:.0f}" for e in EVENTS] + [f"{T[n]['mean']:.0f}", f"{100 * T[n]['served']:.0f} %", f"{T[n]['teleports']:.0f}"]
                           for n in T]
    M["APP"] = f"""## {{{{19.6}}}} Appendix F: ICTM-Tetris Code Map

Table F.1: ICTM-Tetris source files. Source: repository branch `ccr-27f50ecb-k5rs69`.

{table(["File", "Role"],
       [["`blocktetris/circuit.py`", "Electrical-twin network plant (KCL delay lines, clamp), all Block-Tetris versions v1–v7-final"],
        ["`blocktetris/city.py`, `osm_fetch.py`", "OpenStreetMap download and junction/arm extraction"],
        ["`blocktetris/network_state.py`", "v4 Kalman network state and look-ahead"],
        ["`blocktetris/sitra_bench.py`", "Exact Python port of the SITRA MATLAB benchmark"],
        ["`baselines/bl_ctrl_ictm_tetris.m`", "ICTM-Tetris v14 in the MATLAB benchmark (full junction logic + learning)"],
        ["`baselines/bl_ctrl_ictm_core.m`, `test_ictm_tetris.m`", "v3 core (MATLAB = Python check) and benchmark test"],
        ["`blocktetris/resco_benchmark.py`", "RESCO benchmark runner (8 public SUMO networks)"],
        ["`blocktetris/sumo_net.py`", "OSM to SUMO network with the e-twin signal layout"],
        ["`blocktetris/sumo_experiments.py`", "SUMO runner: baselines, ICTM-Tetris (all variants), events, metrics"],
        ["`blocktetris/sumo_estimator.py`", "Robust lane-queue estimator (Section 6.18.5)"],
        ["`blocktetris/sumo_tune.py`", "Tuning rounds on seeds 1–6"],
        ["`blocktetris/report_stats.py`, `build_final_report.py`", "Statistics, figures and this report"],
        ["`blocktetris/explainer_video.py`", "Narrated explainer video"]])}

## {{{{19.7}}}} Appendix G: ICTM-Tetris Reproduction

`pip install eclipse-sumo libsumo sumolib numpy scipy matplotlib`, then from the repository root:

- Corridor, peak demand: `python -m blocktetris.sumo_experiments --osm data/osm/coimbatore_peelamedu.json --name peelamedu --seeds 3 --scale 0.07`
- Corridor, oversaturated: the same with `--scale 0.1`
- Full city: `python -m blocktetris.sumo_experiments --osm data/osm/coimbatore_city.json --name city --seeds 2 --scale 0.03 --controllers "Fixed-40,Actuated,MaxPressure,SITRA-MPC,Block-Tetris v13-final"`
- Tuning rounds: `TUNE_ROUND=v13 python -m blocktetris.sumo_tune`
- MATLAB bench (v14): `test_ictm_tetris; run_baseline_comparison(false); plot_dual_domain`
- RESCO: `python -m blocktetris.resco_benchmark --resco <RESCO clone> --seeds 5`
- Statistics, figures and this report: `python -m blocktetris.report_stats` then `python -m blocktetris.build_final_report`

Seeds are fixed, so every number in Results R16–R22 is reproduced exactly.

## {{{{19.8}}}} Appendix H: Full ICTM-Tetris Result Tables

Table H.1: SUMO corridor, demand 0.07, all controllers (test seeds). Mean time loss (s), completed trips, stuck vehicles removed per run.

{table(["Controller"] + [EVT[e] for e in EVENTS] + ["Mean", "Completed", "Removed"], full_rows(T07))}

Table H.2: SUMO corridor, demand 0.10, all controllers (test seeds).

{table(["Controller"] + [EVT[e] for e in EVENTS] + ["Mean", "Completed", "Removed"], full_rows(T10))}

Table H.3: SUMO full city, demand 0.03 (seeds 11–12).

{table(["Controller"] + [EVT[e] for e in EVENTS] + ["Mean", "Completed", "Removed"], full_rows(TC))}
"""
    return M


# ───────────────────────────── docx splicing ─────────────────────────────
ANCHORS = [  # (key, match on paragraph text, style must start with)
    ("HL", "Graphical Abstract", "Heading"), ("ABS", "Keywords:", "Body"), ("RQ", "2.2 Contributions", "Heading"),
    ("CONTRIB", "2.3 Paper Organization", "Heading"), ("ORG", "2.1. Preliminaries", "Heading"),
    ("LIT", "4. Flow Diagrams", "Heading"), ("ALG", "7. Dual-Domain Operation", "Heading"),
    ("TESTBED", "9. Evaluation Methodology", "Heading"), ("EVAL", "10. Empirical Results", "Heading"),
    ("RES", "11. Final Evaluation", "Heading"), ("FINAL", "12. Discussion", "Heading"),
    ("THREATS", "13. Future Scope", "Heading"), ("FUTURE", "14. Conclusion", "Heading"),
    ("CONCL", "End Matter and Declarations", "Heading"), ("DATA", "Author Contributions", "Heading"),
    ("AI", "References", "Heading 1"), ("REFS", "Appendices", "Heading 1")]


def xtext(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def anchor(doc, text, style):
    for p in doc.paragraphs:
        if text in p.text and p.style.name.startswith(style):
            return p._p
    raise KeyError(text)


def splice(src, frag_path, M, out):
    doc = docx.Document(src)
    frag = docx.Document(frag_path)
    body = frag.element.body
    # bullet list instance used by the report
    bullet = "2"
    chunks, cur = {}, None
    for el in list(body):
        if el.tag == qn("w:sectPr"):
            continue
        txt = xtext(el).strip()
        m = re.fullmatch(r"ZZANCHOR(\w+)ZZ", txt)
        if m:
            cur = m.group(1)
            chunks[cur] = []
            continue
        if cur:
            chunks[cur].append(el)
    docpr = [9000]
    bm = [50000]

    def fix(el, key):
        for blip in el.iter(qn("a:blip")):
            rid = blip.get(qn("r:embed"))
            blob = frag.part.related_parts[rid].blob
            new_rid, _ = doc.part.get_or_add_image(io.BytesIO(blob))
            blip.set(qn("r:embed"), new_rid)
        for tag in (qn("wp:docPr"), qn("pic:cNvPr")):
            for n in el.iter(tag):
                docpr[0] += 1
                n.set("id", str(docpr[0]))
        for tag in (qn("w:bookmarkStart"), qn("w:bookmarkEnd")):
            for n in el.iter(tag):
                n.set(qn("w:id"), str(bm[0] + int(n.get(qn("w:id")))))
        for num in el.iter(qn("w:numId")):
            num.set(qn("w:val"), "1" if key == "HL" else bullet)
        # headings: "{{12.17}} 10.16 Title" -> SectionNumber run + tab + title
        if el.tag == qn("w:p"):
            t = xtext(el)
            m = re.match(r"\{\{([\d.]+)\}\}\s*(.*)", t)
            if m:
                for r in el.findall(qn("w:r")):
                    el.remove(r)
                r1 = docx.oxml.parse_xml(
                    f'<w:r xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:rPr><w:rStyle w:val="SectionNumber"/></w:rPr><w:t>{m.group(1)}</w:t></w:r>')
                r2 = docx.oxml.parse_xml(
                    '<w:r xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:tab/><w:t xml:space="preserve"></w:t></w:r>')
                r2.find(qn("w:t")).text = m.group(2)
                end = el.find(qn("w:bookmarkEnd"))
                if end is not None:
                    end.addprevious(r1)
                    end.addprevious(r2)
                else:
                    el.append(r1)
                    el.append(r2)
        return el

    for key, text, style in ANCHORS:
        a = anchor(doc, text, style)
        for el in chunks.get(key, []):
            a.addprevious(fix(copy.deepcopy(el), key))
    # appendices go at the end of the body, before sectPr
    sect = doc.element.body.find(qn("w:sectPr"))
    for el in chunks.get("APP", []):
        sect.addprevious(fix(copy.deepcopy(el), "APP"))
    # title, date, keywords
    P = doc.paragraphs
    title = P[0]
    for r in title.runs[1:]:
        r._r.getparent().remove(r._r)
    title.runs[0].text = ("Power-Electronic Circuit Modeling, Congestion Clearance Analysis and ICTM-Tetris Network "
                          "Signal Control of Urban Traffic: The SITRA Equivalent Architecture")
    for p in P[:6]:
        if p.style.name == "Date":
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            p.runs[0].text = "December 2026"
    for p in P:
        if p.text.startswith("Keywords:"):
            p.add_run(" ICTM-Tetris, network signal control, SUMO microscopic simulation, robust queue estimation, OpenStreetMap.")
            break
    # ask Word to refresh the table of contents and fields on open
    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        uf = docx.oxml.parse_xml('<w:updateFields xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="true"/>')
        st.append(uf)
    doc.save(out)


def to_pdf(docx_path, pdf_path):
    """LibreOffice: open, update all indexes (table of contents), export PDF."""
    script = f"""
import uno, time, subprocess, os
from com.sun.star.beans import PropertyValue
p = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore",
                      "--accept=socket,host=localhost,port=2002;urp;"])
ctx = None
local = uno.getComponentContext()
res = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = res.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
    except Exception:
        time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
def pv(n, v):
    x = PropertyValue(); x.Name = n; x.Value = v; return x
doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath({docx_path!r})), "_blank", 0, (pv("Hidden", True),))
idx = doc.getDocumentIndexes()
for i in range(idx.getCount()):
    idx.getByIndex(i).update()
doc.refresh()
doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath({pdf_path!r})), (pv("FilterName", "writer_pdf_Export"),))
doc.close(True)
try:
    desk.terminate()
except Exception:
    pass
p.wait(timeout=30)
"""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(script)
    subprocess.run(["python3", f.name], check=True, timeout=900)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="Report/SITRA_without_Tetris.docx")
    ap.add_argument("--out", default=os.path.join(OUT, "SITRA_ICTM_Tetris_Final_Report.docx"))
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    S = json.load(open(os.path.join(OUT, "stats.json")))
    M = content(S)
    order = ["HL", "ABS", "RQ", "CONTRIB", "ORG", "LIT", "ALG", "TESTBED", "EVAL", "RES", "FINAL", "THREATS",
             "FUTURE", "CONCL", "DATA", "AI", "REFS", "APP"]
    md = "\n\n".join(f"ZZANCHOR{k}ZZ\n\n{M[k]}" for k in order)
    md = re.sub(r"(?m)^(\d+)\. ", r"\1\\. ", md)
    md_path = os.path.join(OUT, "ictm_sections.md")
    open(md_path, "w").write(md)
    frag = os.path.join(OUT, "_fragment.docx")
    subprocess.run(["pandoc", md_path, "-f", "markdown+tex_math_dollars", "-o", frag, f"--reference-doc={a.src}",
                    "--resource-path=."], check=True)
    splice(a.src, frag, M, a.out)
    os.remove(frag)
    print("saved", a.out)
    if not a.no_pdf:
        pdf = a.out.replace(".docx", ".pdf")
        to_pdf(a.out, pdf)
        print("saved", pdf)


if __name__ == "__main__":
    main()
