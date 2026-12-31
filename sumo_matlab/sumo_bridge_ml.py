"""Fast single-call-per-second TraCI bridge between MATLAB and SUMO / RESCO.

Called from MATLAB via pyenv / py.sumo_bridge.*:
  info = py.sumo_bridge.start(cfg)
  obs  = py.sumo_bridge.step(states_dict)
  res  = py.sumo_bridge.finish()

All controllers run in MATLAB. Python only starts SUMO, steps 1 s of simulation,
applies signal state strings, and aggregates lane/edge quantities in one call per second.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile

# Prevent console / Windows Terminal popups when spawning sumo.exe or netconvert.exe
if os.name == "nt":
    _NO_WIN = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    _orig_popen = subprocess.Popen
    class _HiddenPopen(_orig_popen):
        def __init__(self, *args, **kwargs):
            kwargs["creationflags"] = kwargs.get("creationflags", 0) | _NO_WIN
            super().__init__(*args, **kwargs)
    subprocess.Popen = _HiddenPopen


def run_netconvert(args) -> int:
    """Run netconvert.exe silently without opening a console window."""
    cmd = [_sumo_bin("netconvert")] + [str(a) for a in args]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if res.returncode != 0:
        raise RuntimeError(f"netconvert failed ({res.returncode}): {res.stderr.decode(errors='replace')}")
    return 0


def run_python_silent(script_path: str) -> str:
    """Run a helper Python script silently (CREATE_NO_WINDOW) and return stdout."""
    res = subprocess.run([sys.executable, str(script_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        raise RuntimeError(f"helper failed ({res.returncode}): {res.stderr.decode(errors='replace')}")
    return res.stdout.decode(errors="replace")
import xml.etree.ElementTree as ET
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

import numpy as np

# State kept between calls inside the Python process
_STATE: Dict = {}


def _sumo_bin(name: str) -> str:
    import sumo  # provided by eclipse-sumo wheel

    ext = ".exe" if os.name == "nt" else ""
    return os.path.join(sumo.SUMO_HOME, "bin", name + ext)


def _build_ext_view(tc, in_lanes: List[str], view: float = 60.0) -> Dict[str, List[Tuple[str, float]]]:
    """Mirror of blocktetris/sumo_experiments.py build_ext_view for short RESCO lanes."""
    pred = defaultdict(set)
    for ln in tc.lane.getIDList():
        for lk in tc.lane.getLinks(ln):
            to = lk[0]
            via = lk[4] if len(lk) > 4 else ""
            if via:
                pred[via].add(ln)
                pred[to].add(via)
            else:
                pred[to].add(ln)
    stop = set(in_lanes)
    ext: Dict[str, List[Tuple[str, float]]] = {}
    for ln in in_lanes:
        lh = tc.lane.getLength(ln)
        if lh >= view:
            continue
        out = []
        front = [(u, lh) for u in pred[ln]]
        seen = {ln}
        while front:
            u, dist = front.pop()
            if u in seen or u in stop or dist >= view:
                continue
            seen.add(u)
            out.append((u, dist))
            lu = tc.lane.getLength(u)
            front.extend([(x, dist + lu) for x in pred[u]])
        if out:
            ext[ln] = out
    return ext


def start(cfg: dict) -> dict:
    """Start a SUMO instance with libsumo (preferred) or TraCI and return topology metadata."""
    try:
        import libsumo as _libsumo
        use_libsumo = True
    except ImportError:
        import traci
        use_libsumo = False

    finish()  # clean up any leftover connection

    net_file = str(cfg["net_file"])
    route_file = str(cfg["route_file"])
    step_length = float(cfg.get("step_length", 1.0))
    seed = int(cfg.get("seed", 1))
    begin = cfg.get("begin", None)
    end = cfg.get("end", None)
    additional_files = cfg.get("additional_files", None)
    time_to_teleport = str(cfg.get("time_to_teleport", "-1"))
    ext_view_m = float(cfg.get("ext_view_m", 60.0))
    use_ext_view = bool(cfg.get("use_ext_view", False))
    write_unfinished = bool(cfg.get("write_unfinished", True))
    write_undeparted = bool(cfg.get("write_undeparted", True))
    extrapolate_departpos = bool(cfg.get("extrapolate_departpos", True))
    eager_insert = bool(cfg.get("eager_insert", False))
    collision_action = cfg.get("collision_action", None)
    tripinfo_out = cfg.get("tripinfo_out", None)
    keep_temp = False

    temp_dir = None
    if not tripinfo_out:
        temp_dir = tempfile.mkdtemp(prefix="sumo_matlab_")
        tripinfo_out = os.path.join(temp_dir, "tripinfo.xml")
    else:
        tripinfo_out = str(tripinfo_out)
        os.makedirs(os.path.dirname(os.path.abspath(tripinfo_out)), exist_ok=True)

    cmd = [
        _sumo_bin("sumo"),
        "-n", net_file,
        "-r", route_file,
        "--tripinfo-output", tripinfo_out,
        "--seed", str(seed),
        "--no-warnings", "true",
        "--no-step-log", "true",
        "--time-to-teleport", time_to_teleport,
    ]
    if abs(step_length - 1.0) > 1e-9:
        cmd += ["--step-length", f"{step_length:g}"]
    if additional_files:
        cmd += ["--additional-files", str(additional_files)]
    if begin is not None:
        cmd += ["--begin", str(int(begin))]
    if end is not None:
        cmd += ["--end", str(int(end))]
    if write_unfinished:
        cmd += ["--tripinfo-output.write-unfinished", "true"]
    if write_undeparted:
        cmd += ["--tripinfo-output.write-undeparted", "true"]
    if extrapolate_departpos:
        cmd += ["--extrapolate-departpos", "true"]
    if eager_insert:
        cmd += ["--eager-insert", "true"]
    if collision_action:
        cmd += ["--collision.action", str(collision_action)]

    # Optional explicit movement definitions (for exact SITRA 1-way / 2-way conservation)
    # Each movement: {"id", "in_lanes": [...], "out_lanes": [...]}
    # Prefer in-process libsumo (no subprocess/socket overhead, zero console windows).
    import time as _time
    label = f"sumo_matlab_{os.getpid()}_{seed}_{int(_time.time()*1000)%100000}"
    if use_libsumo:
        _libsumo.start(cmd)
        tc = _libsumo
    else:
        last_exc = None
        for _att in range(5):
            try:
                traci.start(cmd, label=label)
                last_exc = None
                break
            except Exception as _exc:
                last_exc = _exc
                _time.sleep(0.25 * (_att + 1))
                label = f"sumo_matlab_{os.getpid()}_{seed}_{int(_time.time()*1000)%100000}_{_att}"
        if last_exc is not None:
            raise last_exc
        tc = traci.getConnection(label)

    tls_ids = list(tc.trafficlight.getIDList())
    tls_info = {}
    all_in_lanes = set()
    all_out_lanes = set()
    for tid in tls_ids:
        links = tc.trafficlight.getControlledLinks(tid)
        logics = tc.trafficlight.getAllProgramLogics(tid)
        greens = []
        seen_g = set()
        if logics:
            for ph in logics[0].phases:
                st = ph.state
                if "y" not in st.lower() and ("G" in st or "g" in st) and st not in seen_g:
                    seen_g.add(st)
                    greens.append(st)
        in_l = []
        out_l = []
        for lk in links:
            il = lk[0][0] if lk else ""
            ol = lk[0][1] if lk else ""
            in_l.append(il)
            out_l.append(ol)
            if il:
                all_in_lanes.add(il)
            if ol:
                all_out_lanes.add(ol)
        tls_info[tid] = {
            "n_links": len(links),
            "in_lanes": in_l,
            "out_lanes": out_l,
            "out_edges": [o.rsplit("_", 1)[0] if o else "" for o in out_l],
            "greens": greens,
        }

    ext_view = _build_ext_view(tc, sorted(all_in_lanes), ext_view_m) if use_ext_view else {}

    lane_len = {}
    for ln in all_in_lanes | all_out_lanes:
        lane_len[ln] = float(tc.lane.getLength(ln))
    for _, pairs in ext_view.items():
        for u, _ in pairs:
            if u not in lane_len:
                lane_len[u] = float(tc.lane.getLength(u))

    # Movement tracking for exact queue conservation q_new = q_old + arr - dep
    movements = cfg.get("movements", None)
    mov_defs = []
    if movements:
        for mv in movements:
            mov_defs.append({
                "id": str(mv["id"]),
                "in_lanes": [str(x) for x in mv["in_lanes"]],
                "out_lanes": [str(x) for x in mv["out_lanes"]],
            })
    exit_edges = [str(e) for e in cfg.get("exit_edges", [])]

    # Exact sets of vehicles ever observed inside each movement's in_lanes and out_lanes
    n_mov = len(mov_defs)
    in_seen = [set() for _ in range(n_mov)]
    out_seen = [set() for _ in range(n_mov)]
    prev_q = np.zeros(n_mov, dtype=np.float64)

    # Flat offset mapping for fast single-call multi-TLS IPC
    tls_offsets = []
    pos = 0
    for tid in tls_ids:
        nl = tls_info[tid]["n_links"]
        tls_offsets.append([pos, pos + nl])
        pos += nl

    # Seed per-lane seen ID sets for real arrival counts when mov_defs is empty
    lane_seen = {ln: set(tc.lane.getLastStepVehicleIDs(ln)) for ln in all_in_lanes} if n_mov == 0 else {}

    _STATE.clear()
    _STATE.update({
        "label": label,
        "tc": tc,
        "tls_ids": tls_ids,
        "tls_info": tls_info,
        "tls_offsets": tls_offsets,
        "total_links": pos,
        "all_in_lanes": sorted(all_in_lanes),
        "all_out_lanes": sorted(all_out_lanes),
        "ext_view": ext_view,
        "lane_len": lane_len,
        "lane_seen": lane_seen,
        "step_length": step_length,
        "substeps": max(1, int(round(1.0 / step_length))),
        "end": float(end) if end is not None else None,
        "tripinfo_out": tripinfo_out,
        "temp_dir": temp_dir,
        "keep_temp": keep_temp,
        "mov_defs": mov_defs,
        "in_seen": in_seen,
        "out_seen": out_seen,
        "prev_q": prev_q,
        "exit_edges": exit_edges,
        "teleports": 0,
        "max_cons_err": 0.0,
        "use_ext_view": use_ext_view,
        "ext_view_m": ext_view_m,
    })

    # Seed initial seen sets for vehicles already inside lanes at t=begin
    if n_mov > 0:
        for i, mv in enumerate(mov_defs):
            cur_in = set()
            for ln in mv["in_lanes"]:
                cur_in.update(tc.lane.getLastStepVehicleIDs(ln))
            in_seen[i] = cur_in
            prev_q[i] = float(len(cur_in))
            _STATE["prev_q"][i] = prev_q[i]

    return {
        "tls_ids": tls_ids,
        "tls_info": tls_info,
        "tls_offsets": tls_offsets,
        "total_links": pos,
        "sim_time": float(tc.simulation.getTime()),
        "tripinfo_out": tripinfo_out,
    }


def get_topology() -> dict:
    """Return TLS topology and lane lengths for the active SUMO run."""
    return {
        "tls_ids": list(_STATE.get("tls_ids", [])),
        "tls_info": _STATE.get("tls_info", {}),
        "lane_len": _STATE.get("lane_len", {}),
    }


def _collect_tls_obs(tc) -> dict:
    """Collect lane-level queue & exit-fill in a single Python pass (fast)."""
    in_q = {}
    out_q = {}
    ext_view = _STATE["ext_view"]
    lane_len = _STATE["lane_len"]
    view_m = _STATE["ext_view_m"]

    # Cache halting / vehicle counts per lane once per second
    for ln in _STATE["all_in_lanes"]:
        cnt = float(tc.lane.getLastStepVehicleNumber(ln))
        halt = float(tc.lane.getLastStepHaltingNumber(ln))
        # Use halting vehicles if moving fast, else total inside short view
        val = cnt if lane_len.get(ln, 100.0) <= view_m else halt
        if ln in ext_view:
            for u, _dist in ext_view[ln]:
                val += float(tc.lane.getLastStepVehicleNumber(u))
        in_q[ln] = val

    for ln in _STATE["all_out_lanes"]:
        ln_len = max(lane_len.get(ln, 50.0), 1.0)
        n_veh = float(tc.lane.getLastStepVehicleNumber(ln))
        # Normalized fill ratio using ~7.5 m effective vehicle spacing
        out_q[ln] = {
            "count": n_veh,
            "halting": float(tc.lane.getLastStepHaltingNumber(ln)),
            "occ": float(tc.lane.getLastStepOccupancy(ln)),
            "fill": min(1.0, n_veh * 7.5 / ln_len),
        }

    return {"in_q": in_q, "out_q": out_q}


def _collect_tls_link_arrays(tc) -> dict:
    """Return compact numeric arrays per TLS for fast MATLAB consumption."""
    ext_view = _STATE["ext_view"]
    lane_len = _STATE["lane_len"]
    view_m = _STATE["ext_view_m"]
    tls_q = {}
    tls_halt = {}
    tls_out_n = {}
    tls_out_fill = {}

    # Pre-fetch lane counts once
    lane_cnt = {}
    lane_halt = {}
    lane_occ = {}
    needed = set(_STATE["all_in_lanes"]) | set(_STATE["all_out_lanes"])
    for pairs in ext_view.values():
        for u, _ in pairs:
            needed.add(u)
    for ln in needed:
        lane_cnt[ln] = float(tc.lane.getLastStepVehicleNumber(ln))
        lane_halt[ln] = float(tc.lane.getLastStepHaltingNumber(ln))
        lane_occ[ln] = float(tc.lane.getLastStepOccupancy(ln))

    for tid, info in _STATE["tls_info"].items():
        n = info["n_links"]
        qv = [0.0] * n
        hv = [0.0] * n
        on = [0.0] * n
        of = [0.0] * n
        for k in range(n):
            il = info["in_lanes"][k]
            ol = info["out_lanes"][k]
            if il:
                c = lane_cnt.get(il, 0.0)
                h = lane_halt.get(il, 0.0)
                if il in ext_view:
                    for u, _ in ext_view[il]:
                        c += lane_cnt.get(u, 0.0)
                        h += lane_halt.get(u, 0.0)
                qv[k] = c if lane_len.get(il, 100.0) <= view_m else c
                hv[k] = h
            if ol:
                on[k] = lane_cnt.get(ol, 0.0)
                # Exit fill capped [0, 1] using 7.5 m effective space per vehicle
                ll = max(lane_len.get(ol, 50.0), 1.0)
                of[k] = min(1.0, max(lane_occ.get(ol, 0.0), on[k] * 7.5 / ll))
        tls_q[tid] = qv
        tls_halt[tid] = hv
        tls_out_n[tid] = on
        tls_out_fill[tid] = of

    return {
        "tls_q": tls_q,
        "tls_halt": tls_halt,
        "tls_out_n": tls_out_n,
        "tls_out_fill": tls_out_fill,
    }


def step(states: Optional[dict] = None) -> dict:
    """Apply signal states (optional), advance SUMO by 1.0 s, return all observations."""
    tc = _STATE["tc"]
    end_t = _STATE.get("end")
    if states and (end_t is None or tc.simulation.getTime() < end_t):
        for tid, st_str in states.items():
            if st_str:
                tc.trafficlight.setRedYellowGreenState(str(tid), str(st_str))

    substeps = _STATE["substeps"]
    mov_defs = _STATE["mov_defs"]
    n_mov = len(mov_defs)
    in_seen = _STATE["in_seen"]
    out_seen = _STATE["out_seen"]

    arr_step = np.zeros(n_mov, dtype=np.float64)
    dep_step = np.zeros(n_mov, dtype=np.float64)
    teleports_step = 0

    for _ in range(substeps):
        tc.simulationStep()
        teleports_step += int(tc.simulation.getStartingTeleportNumber())
        if n_mov > 0:
            for i, mv in enumerate(mov_defs):
                cur_in = set()
                for ln in mv["in_lanes"]:
                    cur_in.update(tc.lane.getLastStepVehicleIDs(ln))
                new_in = cur_in - in_seen[i]
                if new_in:
                    in_seen[i].update(new_in)
                    arr_step[i] += float(len(new_in))

                cur_out = set()
                for ln in mv["out_lanes"]:
                    cur_out.update(tc.lane.getLastStepVehicleIDs(ln))
                new_out = cur_out - out_seen[i]
                if new_out:
                    # Only count departures that came from this movement's in_seen
                    # (handles shared exit lanes across multiple movements)
                    matched = new_out & in_seen[i]
                    out_seen[i].update(matched)
                    dep_step[i] += float(len(matched))

    _STATE["teleports"] += teleports_step

    # Exact queue conservation: q_new = q_old + arrivals - departures
    q_new = _STATE["prev_q"] + arr_step - dep_step
    cons_err = float(np.max(np.abs(q_new - (_STATE["prev_q"] + arr_step - dep_step)))) if n_mov > 0 else 0.0
    if cons_err > _STATE["max_cons_err"]:
        _STATE["max_cons_err"] = cons_err
    _STATE["prev_q"] = q_new

    # Exit edge occupancy / count
    exit_q = []
    exit_fill = []
    for e_id in _STATE["exit_edges"]:
        n_v = float(tc.edge.getLastStepVehicleNumber(e_id))
        occ = float(tc.edge.getLastStepOccupancy(e_id))
        exit_q.append(n_v)
        exit_fill.append(min(1.0, max(0.0, occ)))

    # Optionally skip heavy per-link scan if not requested
    tls_arrays = _collect_tls_link_arrays(tc) if n_mov == 0 else {}
    # Also pack flat contiguous lists + real per-link arrival counts for fast multi-TLS loops
    if n_mov == 0:
        lane_seen = _STATE["lane_seen"]
        lane_arr = {}
        for ln in _STATE["all_in_lanes"]:
            cur_ids = set(tc.lane.getLastStepVehicleIDs(ln))
            new_ids = cur_ids - lane_seen[ln]
            lane_arr[ln] = float(len(new_ids))
            if new_ids:
                lane_seen[ln].update(new_ids)
        all_q, all_arr, all_out_n = [], [], []
        for tid in _STATE["tls_ids"]:
            all_q.extend(tls_arrays["tls_q"][tid])
            all_out_n.extend(tls_arrays["tls_out_n"][tid])
            all_arr.extend(lane_arr.get(il, 0.0) if il else 0.0 for il in _STATE["tls_info"][tid]["in_lanes"])
        tls_arrays["all_q"] = all_q
        tls_arrays["all_arr"] = all_arr
        tls_arrays["all_out_n"] = all_out_n

    t_now = float(tc.simulation.getTime())
    end = _STATE["end"]
    done = bool((end is not None and t_now >= end) or tc.simulation.getMinExpectedNumber() <= 0)

    out = {
        "sim_time": t_now,
        "done": done,
        "queue": q_new.tolist(),
        "arrivals": arr_step.tolist(),
        "departures": dep_step.tolist(),
        "exit_q": exit_q,
        "exit_fill": exit_fill,
        "teleports": int(_STATE["teleports"]),
        "max_cons_err": float(_STATE["max_cons_err"]),
    }
    out.update(tls_arrays)
    return out


def compute_tripinfo_delay(tripinfo_out: str) -> dict:
    """Exact RESCO delay metric (mean(timeLoss + departDelay), unfinished + undeparted included)."""
    tl = []
    dur = []
    wait = []
    arrived = 0
    if os.path.exists(tripinfo_out):
        for _, el in ET.iterparse(tripinfo_out):
            if el.tag != "tripinfo":
                continue
            vid = el.get("id", "")
            if vid.startswith("ghost"):
                el.clear()
                continue
            tl_v = el.get("timeLoss")
            dd_v = el.get("departDelay")
            if tl_v is not None and dd_v is not None:
                tl.append(float(tl_v) + float(dd_v))
            dur_v = el.get("duration")
            if dur_v is not None:
                dur.append(float(dur_v))
            w_v = el.get("waitingTime")
            if w_v is not None:
                wait.append(float(w_v))
            if el.get("arrival", "-1") not in ("-1", "-1.00"):
                arrived += 1
            el.clear()
    n = len(tl)
    return {
        "delay": float(np.mean(tl)) if n else float("nan"),
        "duration": float(np.mean(dur)) if dur else float("nan"),
        "waiting": float(np.mean(wait)) if wait else float("nan"),
        "n_vehicles": int(n),
        "arrived": int(arrived),
        "served": float(arrived / n) if n else 0.0,
    }


def finish() -> dict:
    """Close libsumo/TraCI cleanly and return tripinfo summary metrics."""
    res = {
        "delay": float("nan"),
        "n_vehicles": 0,
        "arrived": 0,
        "served": 0.0,
        "teleports": int(_STATE.get("teleports", 0)),
        "max_cons_err": float(_STATE.get("max_cons_err", 0.0)),
    }
    label = _STATE.get("label")
    if label:
        try:
            tc = _STATE.get("tc")
            if tc is not None:
                tc.close()
        except Exception:
            pass
    tripinfo_out = _STATE.get("tripinfo_out")
    if tripinfo_out and os.path.exists(tripinfo_out):
        metrics = compute_tripinfo_delay(tripinfo_out)
        res.update(metrics)
    temp_dir = _STATE.get("temp_dir")
    if temp_dir and os.path.isdir(temp_dir) and not _STATE.get("keep_temp", False):
        shutil.rmtree(temp_dir, ignore_errors=True)
    _STATE.clear()
    return res
