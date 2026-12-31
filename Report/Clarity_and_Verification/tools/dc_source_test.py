"""Is the 230 V AC front end needed?  Same power path with (A) mains + transformer + bridge and (B) a 48 V DC source, run in ngspice.
python3 tools/dc_source_test.py BUILD_DIR"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.abspath(sys.argv[1]); os.makedirs(W, exist_ok=True)
S = open(f"{H}/../ICTM_Tetris_Short_Paper/spice/layer_b_power_path.cir").read().split("\n")
drop = ("Vac", "Rp ", "Et ", "Rs ", "Ls ", "Rref", "Rsn", "Csn", "BD1", "BD2", "BD3", "BD4"); dc = [l for l in S if not l.startswith(drop)]
k = next(i for i, l in enumerate(dc) if l.startswith("Resr")); dc[k:k] = ["* 48 V DC supply unit with 0.1 ohm output resistance, soft start in 20 ms (assumed)", "Vsup sup 0 PWL(0 0 20m 48)", "Rsup sup dc 0.1"]
dc[0] = "* Layer B with a 48 V DC source instead of 230 V mains, transformer and bridge"; open(f"{H}/spice/layer_b_dc_source.cir", "w").write("\n".join(dc))
VEC = "v(bus) v(dc) v(l1) v(l2) v(l3) i(Lb) v(sw) v(d) v(e6a) v(e6b)"


E6 = ["* integrals of the right-hand sides of Eq. (6), for checking only (1 V = 1 mVs, 1 mAs)", "Be6a 0 e6a I=1e3*(V(sw)-V(bus))", "Ce6a e6a 0 1 IC=0", "Be6b 0 e6b I=1e3*(I(Lb)-(V(l1)+V(l2)+V(l3))/24-V(bus)/240-(V(bus)-V(dm)))", "Ce6b e6b 0 1 IC=0"]


def run(a):
    n, L = a; L = L[:]; q = next(i for i, l in enumerate(L) if l.startswith(".options")); L[q:q] = E6; t = "\n".join(L); t = t[:t.rindex(".end")]; open(f"{W}/{n}.cir", "w").write(t + f"\n.control\nset wr_singlescale\nset wr_vecnames\nrun\nlinearize {VEC}\nwrdata {W}/{n}.txt {VEC}\nquit\n.endc\n.end\n")
    r = subprocess.run(["ngspice", "-b", f"{W}/{n}.cir"], capture_output=True, text=True); assert "aborted" not in r.stdout + r.stderr, r.stderr[-900:]
    return np.genfromtxt(f"{W}/{n}.txt", skip_header=1)


with ThreadPoolExecutor(2) as ex: A, B = ex.map(run, (("ac", S), ("dc", dc)))
for n, x in (("AC mains", A), ("48 V DC", B)):
    t = x[:, 0]; w = t >= .25; lamp = x[:, 3:6] / 24
    print(f"{n:9s} bus after 0.25 s mean {x[w, 1].mean():.2f} min {x[w, 1].min():.2f} max {x[w, 1].max():.2f} V | DC link {x[w, 2].min():.2f}-{x[w, 2].max():.2f} V | lamp current max {lamp.max():.3f} A | lamps on together {int((lamp > .1).sum(1).max())}")
    on = (t > .30) & (t < .345); i = x[:, 6]; print(f"          inductor ripple with one lamp {np.ptp(i[(t > .32) & (t < .3202)]):.2f} A, duty {x[on, 8].mean():.3f}")
    j, k = np.searchsorted(t, (.252, .262)); print(f"          Eq. (6) after the lamp is switched on: L di = {2 * (i[k] - i[j]):.4f}, integral {x[k, 9] - x[j, 9]:.4f} mVs | C dV = {3.3 * (x[k, 1] - x[j, 1]):.4f}, integral {x[k, 10] - x[j, 10]:.4f} mAs")
    two = (lamp > .1).sum(1) > 1; print("          two lamps together at t =", t[two].round(5), "s")
np.savez_compressed(f"{H}/data/dc_source_test.npz", ac=A[::20].astype("f4"), dc=B[::20].astype("f4"), columns=VEC.split())
