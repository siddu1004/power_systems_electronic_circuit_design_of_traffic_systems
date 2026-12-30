"""SPICE equivalent of SITRA_S5_Physical.slx: writes the netlists, runs them in ngspice and compares them with the stored Simscape results.
Usage: python3 tools/make_spice.py WORK_DIR     (needs ngspice)
The .cir files use only elements that LTspice also reads (R, L, C, V, E, F, B, S), but they were run in ngspice, not in LTspice.
All values come from S5_physical_params.m. Diode (0.6 V, 0.3 ohm, 1e-8 S) and MOSFET (0.01 ohm) are the Simscape library defaults."""
import os, subprocess, sys
import numpy as np, scipy.io as sio
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(f"{H}/../.."); W = os.path.abspath(sys.argv[1]); os.makedirs(W, exist_ok=True)
PH = sio.loadmat(f"{ROOT}/Results/S5_physical/S5_physical_results.mat", squeeze_me=True, struct_as_record=False)["PhysCtrl"]; CAP = (.65, .35, .25, .45)


def pwl(t, y, e=1e-4):
    p = [(0., y[0])]
    for k in range(1, len(y)):
        if y[k] != y[k - 1]: p += [(t[k] - e / 2, y[k - 1]), (t[k] + e / 2, y[k])]
    p.append((t[-1] + 1, y[-1])); s = [f"{a:.10g} {b:.6g}" for a, b in p]
    return "PWL(" + "\n+ ".join(" ".join(s[i:i + 6]) for i in range(0, len(s), 6)) + ")"


def layer_a(name, R):
    n = [f"* Layer A, traffic equivalent circuit of SITRA Junction: 1 V = 1 vehicle, 1 A = 1 vehicle/s, C = 1 F", f"* Test T6 (surge on B1), gates recorded from {name}", ".model SH SW(Ron=1 Roff=1e12 Vt=0.5 Vh=0)", "Vclk clk 0 PULSE(0 1 0 1u 1u 1m 1)"]
    for b in range(4):
        n += [f"C{b + 1} b{b + 1} 0 1 IC=0", f"Rl{b + 1} b{b + 1} 0 1e9", f"E{b + 1} f{b + 1} 0 b{b + 1} 0 1", f"S{b + 1} f{b + 1} h{b + 1} clk 0 SH", f"Ch{b + 1} h{b + 1} 0 1u IC=0"]        # queue capacitor + 1 s sample and hold
    for b in range(3):
        n += [f"Vg{b + 1} g{b + 1} 0 " + pwl(R.t, R.gates[:, b]), f"Va{b + 1} a{b + 1} 0 " + pwl(R.t, R.arr[:, b]), f"Ba{b + 1} 0 b{b + 1} I=V(a{b + 1})", f"Bd{b + 1} b{b + 1} b4 I=V(g{b + 1})*min({CAP[b]},max(V(h{b + 1}),0))"]
    n += ["Bx b4 0 I=min(0.45,max(V(h4),0))", ".tran 0.05 600 0 0.05 uic"]
    return n


def layer_b():
    D = lambda k, a, c: f"BD{k} {a} {c} I=(V({a},{c})-0.6+sqrt((V({a},{c})-0.6)*(V({a},{c})-0.6)+4e-4))/0.6+1e-8*V({a},{c})"     # 0.6 V and 0.3 ohm with a 10 mV round corner
    seq = np.array([[0, 0, 0, 0], [.25, 1, 0, 0], [.35, 0, 0, 0], [.37, 0, 1, 0], [.47, 0, 0, 0], [.49, 0, 0, 1], [.59, 0, 0, 0], [.62, 1, 1, 0], [.64, 0, 0, 0], [.7, 0, 0, 0]])
    n = ["* Layer B, power path of SITRA Junction: 230 V mains, 36 V transformer, bridge, DC link, 24 V buck converter, three signal heads", "* Left out: over-current latch and under-voltage trip (neither acts in this test)", ".model MOS SW(Ron=0.01 Roff=1e7 Vt=5 Vh=0)",
         "Vac p 0 SIN(0 325.269 50)", "Rp p 0 1e6", "Et s1 s2 p 0 0.156522", "Rs s1 s3 0.2", "Ls s3 s4 0.5m", "Rref s2 0 1e7", "* numerical damping only, not in the Simscape model", "Rsn s4 sn 100", "Csn sn s2 10n", "Rsw sw sm 100", "Csw sm 0 10n", D(1, "s4", "dc"), D(2, "s2", "dc"), D(3, "0", "s4"), D(4, "0", "s2"),
         "Resr dc dcc 0.05", "Cdc dcc 0 2200u IC=0", "Rbleed dc 0 10k", "S0 dc sw gb 0 MOS", D(5, "0", "sw"), "Lb sw bus 2m IC=0", "Cb bus 0 3300u IC=0", "Rd bus dm 1", "Cd dm 0 4.7m IC=0", "Rmin bus 0 240",
         "* PI controller with feed-forward and 10 kHz PWM", "Be e 0 V=24-V(bus)", "Bi 0 i I=25*V(e)*(1-u(0.03*V(e)+V(i)-0.5)*u(V(e))-u(-0.5-0.03*V(e)-V(i))*u(-V(e)))", "Ci i 0 1 IC=0", "Ri i 0 1e9",
         "Bdu d 0 V=min(0.95,max(0,max(-0.5,min(0.5,0.03*V(e)+V(i)))+24/max(V(dc),1)))", "Bc c 0 V=time*1e4-floor(time*1e4)", "Bg gb 0 V=10*u(V(d)-V(c))", "* one-green interlock and three channels"]
    for b in range(3): n += [f"Vg{b + 1} g{b + 1} 0 " + pwl(seq[:, 0], seq[:, b + 1], 1e-6), f"Bk{b + 1} k{b + 1} 0 V=10*V(g{b + 1})*u(1.5-V(g1)-V(g2)-V(g3))", f"SQ{b + 1} bus l{b + 1} k{b + 1} 0 MOS", f"RL{b + 1} l{b + 1} 0 24"]
    return n + [".options reltol=0.002 abstol=1e-6 vntol=1e-4 method=gear itl4=200", ".tran 10u 0.7 0 1u uic"]


def run(name, n, vec):
    open(f"{H}/spice/{name}.cir", "w").write("\n".join(n) + "\n.end\n")
    open(f"{W}/{name}.cir", "w").write("\n".join(n) + f"\n.control\nset wr_singlescale\nset wr_vecnames\noption numdgt=9\nrun\nlinearize {vec}\nwrdata {W}/{name}.txt {vec}\nquit\n.endc\n.end\n")
    r = subprocess.run(["ngspice", "-b", f"{W}/{name}.cir"], capture_output=True, text=True); open(f"{W}/{name}.log", "w").write(r.stdout + r.stderr); assert "aborted" not in r.stdout + r.stderr, r.stderr[-800:]
    return np.genfromtxt(f"{W}/{name}.txt", skip_header=1)


if __name__ == "__main__":
    out = {}; which = sys.argv[2] if len(sys.argv) > 2 else "AB"
    if "A" in which:
        for k, nm in (("SITRA", "SITRA MPC"), ("ICTMTetris", "ICTM-Tetris")):
            R = getattr(PH, k); x = run(f"layer_a_T6_{k}", layer_a(nm, R), "v(b1) v(b2) v(b3) v(b4)"); v = np.stack([np.interp(R.t - .001, x[:, 0], x[:, 1 + b]) for b in range(4)], 1); v[0] = 0; d = abs(v - R.vC)
            print(k, "largest difference to Simscape (V)", d.max(0).round(5), "mean", d.mean().round(6), "peak", R.vC.max(0).round(2)); out[f"A_{k}"] = v; out[f"A_{k}_simscape"] = R.vC
        np.savez_compressed(f"{H}/data/spice_layer_a.npz", **out)
    if "B" in which:
        x = run("layer_b_power_path", layer_b(), "v(bus) v(dc) v(l1) v(l2) v(l3)"); p = np.genfromtxt(f"{ROOT}/Results/Journal_Final/data/fig_s4_power_path_transient.csv", delimiter=",", names=True); t = p["Time_s"]; g = lambda c: np.interp(t, x[:, 0], x[:, c]); w = (t >= .25) & (t <= .7)
        for nm, a, b in (("bus", g(1), p["Vbus_V"]), ("DC link", g(2), p["Vdc_V"])): print(nm, "SPICE mean/min/max after 0.25 s", a[w].mean().round(2), a[w].min().round(2), a[w].max().round(2), "| Simscape", b[w].mean().round(2), b[w].min().round(2), b[w].max().round(2), "| largest difference", abs(a - b)[w].max().round(2), "rms", np.sqrt(((a - b)[w] ** 2).mean()).round(3))
        print("lamp currents SPICE max", [(g(3 + i) / 24).max().round(3) for i in range(3)], "Simscape", [p[f"iCh{i + 1}_A"].max() for i in range(3)], "two on:", int((np.stack([g(3 + i) for i in range(3)]) > 1).sum(0).max()))
        np.savez_compressed(f"{H}/data/spice_layer_b.npz", t=t, bus=g(1), dc=g(2), lamps=np.stack([g(3 + i) / 24 for i in range(3)], 1), bus_simscape=p["Vbus_V"], dc_simscape=p["Vdc_V"])
