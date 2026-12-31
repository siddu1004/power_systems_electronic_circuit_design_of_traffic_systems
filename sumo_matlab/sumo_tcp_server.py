"""Fast localhost TCP server wrapping sumo_bridge.py and sumo_bridge_ml.py
for MATLAB (Java Socket / BufferedReader / PrintWriter).

- Uses in-process libsumo 1.29 (zero sumo.exe subprocesses, zero popups).
- Runs in a hidden Python process (CREATE_NO_WINDOW on Windows).
- Handles one client connection per run; auto-exits cleanly after 'finish'.
- All control decisions stay in MATLAB; Python only steps SUMO and passes data.
"""
import base64
import json
import os
import socket
import struct
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def serve(mode: str, port_file: str):
    if mode == "claude":
        import sumo_bridge as sb
    elif mode == "fast":
        import sumo_bridge_fast as sb
    else:
        import sumo_bridge_ml as sb

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    with open(port_file, "w") as pf:
        pf.write(str(port))

    conn, _ = srv.accept()
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    rf = conn.makefile("r", encoding="utf-8", newline="\n")
    try:
        for line in rf:
            line = line.strip()
            if not line:
                continue
            cmd, _, rest = line.partition(" ")
            if mode == "claude":
                if cmd == "start":
                    out = sb.start(rest)
                elif cmd == "step":
                    out = sb.step(rest.split())
                    arr = np.fromstring(out, sep=" ", dtype=np.float64)
                    conn.sendall(base64.b64encode(arr.tobytes()) + b"\n")
                    continue
                elif cmd == "finish":
                    out = sb.finish()
                    conn.sendall((out + "\n").encode("utf-8"))
                    break
                elif cmd == "quit":
                    break
                else:
                    out = json.dumps({"error": f"unknown cmd {cmd}"})
                conn.sendall((out + "\n").encode("utf-8"))
            elif mode == "fast":
                if cmd == "start":
                    cfg = json.loads(rest)
                    meta = sb.start_flat(
                        cfg["net_file"], cfg["route_file"],
                        cfg.get("step_length", 1.0), cfg.get("seed", 1),
                        cfg.get("begin", 0), cfg.get("end", 3600),
                        cfg.get("additional_files", ""),
                        cfg.get("time_to_teleport", "-1"),
                        cfg.get("extrapolate_departpos", True),
                        cfg.get("eager_insert", True),
                        cfg.get("write_unfinished", True),
                        cfg.get("write_undeparted", True),
                        cfg.get("use_ext_view", False),
                        cfg.get("ext_view_m", 60.0),
                    )
                    # Convert binary fields to JSON-safe arrays for TCP startup handshake
                    offs = list(struct.unpack(f"{meta['n_tls']*2}i", meta["offs_flat"]))
                    nlinks = list(struct.unpack(f"{meta['n_tls']}i", meta["n_links_flat"]))
                    out = json.dumps({
                        "n_tls": meta["n_tls"],
                        "total_links": meta["total_links"],
                        "offs": offs,
                        "n_links": nlinks,
                        "greens_blob": meta["greens_blob"],
                    })
                    conn.sendall((out + "\n").encode("utf-8"))
                elif cmd == "step":
                    b = sb.step_fast(rest)
                    conn.sendall(base64.b64encode(b) + b"\n")
                elif cmd == "finish":
                    b = sb.finish_flat()
                    conn.sendall(base64.b64encode(b) + b"\n")
                    break
                elif cmd == "quit":
                    break
            else:
                if cmd == "start":
                    out = json.dumps(sb.start(json.loads(rest)))
                elif cmd == "step":
                    out = json.dumps(sb.step(json.loads(rest) if rest else {}))
                elif cmd == "finish":
                    out = json.dumps(sb.finish())
                    conn.sendall((out + "\n").encode("utf-8"))
                    break
                elif cmd == "quit":
                    break
                conn.sendall((out + "\n").encode("utf-8"))
    finally:
        try:
            rf.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
        srv.close()


if __name__ == "__main__":
    # Usage: python sumo_tcp_server.py <mode: claude|fast|ml> <port_file>
    serve(sys.argv[1], sys.argv[2])
