"""Problema 2: Rankine ideal regenerativo, 1 calentador cerrado (2 MPa) + 1 abierto (0.3 MPa), sin recalentamiento.
Propiedades: exclusivamente ThermoDatabase (SQLite del repositorio Tablas.KchaParedes)."""
import json, sys
from pathlib import Path

REPO = Path("/home/user/dilmar231gabriel-ops/tablas.kchaparedes")
sys.path.insert(0, str(REPO / "src"))
from thermo_solver.database import ThermoDatabase

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
db = ThermoDatabase()
M1 = 150.0                                    # kg/s
P_HI, P_CL, P_OP, P_C = 120.0, 20.0, 3.0, 0.06  # bar
T1, T9 = 480.0, 210.0

S, EV = {}, {}
def st(n, P, T, x, h, s, fase, how, events=()):
    S[n] = dict(P_bar=P, T_C=T, x=x, h=h, s=s, fase=fase, como=how); EV[n] = list(events)

sat_c, sat_o, sat_cl, sat_hi = (db.saturation_by_pressure(p) for p in (P_C, P_OP, P_CL, P_HI))
# 1: entrada turbina AP
pt1 = db.pt(P_HI, T1)
st(1, P_HI, T1, None, pt1.h_kJkg, pt1.s_kJkgK, "vapor sobrec.", "P-T", pt1.events)
# 2, 3, 4: expansión isentrópica
for n, P in ((2, P_CL), (3, P_OP), (4, P_C)):
    ps = db.ps(P, pt1.s_kJkgK)
    st(n, P, ps.T_C, ps.x, ps.h_kJkg, ps.s_kJkgK, ps.phase, f"P-s, s{n}=s1", ps.events)
# 5: líquido saturado a 6 kPa
st(5, P_C, sat_c.T_C, 0.0, sat_c.h_f, sat_c.s_f, "líq. sat.", "x=0 @6 kPa", sat_c.events)
v5 = sat_c.v_f
h6 = sat_c.h_f + v5 * (P_OP - P_C) * 100
ps6 = db.ps(P_OP, sat_c.s_f)
st(6, P_OP, ps6.T_C, None, h6, sat_c.s_f, "líq. comp.", "h6=h5+v5(P6-P5); T6 por P-s, s6=s5",
   [e for e in ps6.events if e.x_name == "s"])
# 7: líquido saturado a 0.3 MPa
st(7, P_OP, sat_o.T_C, 0.0, sat_o.h_f, sat_o.s_f, "líq. sat.", "x=0 @0.3 MPa", sat_o.events)
v7 = sat_o.v_f
h8 = sat_o.h_f + v7 * (P_HI - P_OP) * 100
ps8 = db.ps(P_HI, sat_o.s_f)
st(8, P_HI, ps8.T_C, None, h8, sat_o.s_f, "líq. comp.", "h8=h7+v7(P8-P7); T8 por P-s, s8=s7",
   [e for e in ps8.events if e.x_name == "s"])
# 9: 12 MPa, 210 °C (líquido comprimido)
pt9 = db.pt(P_HI, T9)
st(9, P_HI, T9, None, pt9.h_kJkg, pt9.s_kJkgK, "líq. comp.", "P-T", pt9.events)
# 10: líquido saturado a 2 MPa
st(10, P_CL, sat_cl.T_C, 0.0, sat_cl.h_f, sat_cl.s_f, "líq. sat.", "x=0 @2 MPa", sat_cl.events)
# 11: purgador, h11=h10
x11 = (sat_cl.h_f - sat_o.h_f) / sat_o.h_fg
st(11, P_OP, sat_o.T_C, x11, sat_cl.h_f, sat_o.s_f + x11 * sat_o.s_fg, "mezcla", "h11=h10 (estrangulamiento)")

h = {n: S[n]["h"] for n in S}
y2 = (h[9] - h[8]) / (h[2] - h[10])                         # calentador cerrado
y3 = (h[7] - h[6] - y2 * (h[11] - h[6])) / (h[3] - h[6])    # calentador abierto
z = 1 - y2 - y3
wT = (h[1] - h[2]) + (1 - y2) * (h[2] - h[3]) + z * (h[3] - h[4])
wB1 = z * (h[6] - h[5]); wB2 = h[8] - h[7]; wB = wB1 + wB2
qin = h[1] - h[9]
qout = z * (h[4] - h[5])
wnet = wT - wB
R = dict(y2=y2, y3=y3, z=z, wT=wT, wB1=wB1, wB2=wB2, wB=wB, qin=qin, qout=qout, wnet=wnet,
         eta=wnet / qin, eta_check=1 - qout / qin, m1=M1, m2=y2 * M1, m3=y3 * M1, m4=z * M1,
         W_T_MW=M1 * wT / 1000, W_B_MW=M1 * wB / 1000, W_net_MW=M1 * wnet / 1000,
         Q_in_MW=M1 * qin / 1000, Q_out_MW=M1 * qout / 1000,
         carnot=1 - (sat_c.T_C + 273.15) / (T1 + 273.15))

ev_out = {}
for n, evs in EV.items():
    for e in evs:
        ev_out.setdefault(n, []).append(e.to_dict())
dome = []
with db.connect() as c:
    for r in c.execute("SELECT T_C,s_f,s_g FROM saturated_water ORDER BY CAST(T_C AS REAL)"):
        dome.append((float(r[0]), float(r[1]), float(r[2])))
json.dump(dict(states=S, cycle=R, interpolations=ev_out,
               sat={"Tsat_hi": sat_hi.T_C, "sf_hi": sat_hi.s_f, "sg_hi": sat_hi.s_g, "sg_cl": sat_cl.s_g,
                    "sg_op": sat_o.s_g, "sat_c": sat_c.to_dict(), "sat_o": sat_o.to_dict(), "sat_cl": sat_cl.to_dict(), "sat_hi": sat_hi.to_dict(), "v5": v5, "v7": v7},
               dome=dome), open(OUT / "p2.json", "w"), indent=1, default=str)

print(f"{'E':>3} {'P bar':>7} {'T °C':>9} {'x':>7} {'h kJ/kg':>10} {'s':>8}  cómo")
for n in sorted(S):
    d = S[n]
    T = f"{d['T_C']:.2f}" if d['T_C'] is not None else "—"
    x = f"{d['x']:.4f}" if d['x'] is not None else "—"
    print(f"{n:>3} {d['P_bar']:>7g} {T:>9} {x:>7} {d['h']:>10.2f} {d['s']:>8.4f}  {d['fase']}; {d['como']}")
print({k: round(v, 5) for k, v in R.items()})
for n, evs in ev_out.items():
    for e in evs:
        print(n, e["property_name"], e["x_name"], (e["x1"], e["y1"]), (e["x2"], e["y2"]), (e["x"], round(e["result"], 5)), e["note"])
