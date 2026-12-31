"""Ultra-fast single-IPC-call-per-second wrapper around sumo_bridge.py for
large multi-signal networks (RESCO 8 maps, Peelamedu corridor, Coimbatore 333-signal city)
and Acceptance Test B.

Uses a single flat comma-separated string for TLS states IN, and a single flat
byte buffer (float64) OUT: [done, sim_time, all_q..., all_arr..., all_out_n...].
MATLAB decodes in ONE call: typecast(uint8(b), 'double').
Zero nested py.dict / py.list IPC round-trips!
"""
import array
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import sumo_bridge_ml as _sb


def start_flat(net_file, route_file, step_length=1.0, seed=1, begin=0, end=3600,
               additional_files="", time_to_teleport="-1", extrapolate_departpos=True,
               eager_insert=True, write_unfinished=True, write_undeparted=True,
               use_ext_view=False, ext_view_m=60.0):
    cfg = {
        "net_file": str(net_file),
        "route_file": str(route_file),
        "step_length": float(step_length),
        "seed": int(seed),
        "begin": int(begin),
        "end": int(end),
        "time_to_teleport": str(time_to_teleport),
        "extrapolate_departpos": bool(extrapolate_departpos),
        "eager_insert": bool(eager_insert),
        "write_unfinished": bool(write_unfinished),
        "write_undeparted": bool(write_undeparted),
        "use_ext_view": bool(use_ext_view),
        "ext_view_m": float(ext_view_m),
    }
    if additional_files:
        cfg["additional_files"] = str(additional_files)
    topo = _sb.start(cfg)
    tls_ids = topo["tls_ids"]
    offs = topo["tls_offsets"]
    # Pack topology metadata into ONE flat Python tuple of simple strings/ints
    meta = {
        "n_tls": len(tls_ids),
        "total_links": int(topo["total_links"]),
        "tls_ids_csv": ",".join(tls_ids),
        "offs_flat": array.array("i", [x for pair in offs for x in pair]).tobytes(),
        "greens_blob": "\n".join("|".join(topo["tls_info"][t]["greens"]) for t in tls_ids),
        "n_links_flat": array.array("i", [topo["tls_info"][t]["n_links"] for t in tls_ids]).tobytes(),
    }
    return meta


def step_fast(states_csv: str) -> bytes:
    """states_csv: comma-separated TLS state strings in tls_ids order (empty = passive)."""
    if states_csv:
        tids = _sb._STATE["tls_ids"]
        parts = states_csv.split(",")
        states = {tids[i]: parts[i] for i in range(min(len(tids), len(parts))) if parts[i]}
    else:
        states = {}
    obs = _sb.step(states)
    hdr = [1.0 if obs["done"] else 0.0, float(obs["sim_time"])]
    buf = hdr + obs["all_q"] + obs["all_arr"] + obs["all_out_n"]
    return array.array("d", buf).tobytes()


def finish_flat() -> bytes:
    r = _sb.finish()
    vals = [
        float(r.get("delay", float("nan"))),
        float(r.get("served", 0.0)),
        float(r.get("n_vehicles", 0)),
        float(r.get("teleports", 0)),
        float(r.get("max_cons_err", 0.0)),
    ]
    return array.array("d", vals).tobytes()
