"""Problema 1: Rankine regenerativo con recalentamiento, 1 CAA cerrado + 1 CAA abierto.
Propiedades: exclusivamente ThermoDatabase (SQLite del repositorio)."""
import json, sys
from pathlib import Path

REPO = Path("/home/user/dilmar231gabriel-ops/tablas.kchaparedes")
sys.path.insert(0, str(REPO / "src"))
from thermo_solver.database import ThermoDatabase
from thermo_solver.interpolation import render_svg

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
db = ThermoDatabase()
W_NET_MW = 250.0
P_HI, P_RH, P_OP, P_C = 75.0, 15.0, 5.0, 0.075   # bar
T6, T8 = 500.0, 450.0
X10_ESQUEMA = 0.892

S = {}; EV = {}
def st(n, P, T, x, h, s, fase, how, events=()):
    S[n] = dict(P_bar=P, T_C=T, x=x, h=h, s=s, fase=fase, como=how); EV[n] = list(events)

sat_c, sat_o, sat_rh, sat_hi = (db.saturation_by_pressure(p) for p in (P_C, P_OP, P_RH, P_HI))
# 1: líquido saturado a 7.5 kPa
st(1, P_C, sat_c.T_C, 0.0, sat_c.h_f, sat_c.s_f, "líq. sat.", "x=0 @7.5 kPa", sat_c.events)
v1 = sat_c.v_f
# 2: bomba 1 isentrópica
h2 = sat_c.h_f + v1 * (P_OP - P_C) * 100
ps2 = db.ps(P_OP, sat_c.s_f)  # T2 desde la tabla de líquido comprimido (s2 = s1)
st(2, P_OP, ps2.T_C, None, h2, sat_c.s_f, "líq. comp.", "h2=h1+v1(P2-P1); T2 por P-s, s2=s1", ps2.events)
# 3: líquido saturado a 500 kPa (salida CAA abierto)
st(3, P_OP, sat_o.T_C, 0.0, sat_o.h_f, sat_o.s_f, "líq. sat.", "x=0 @500 kPa", sat_o.events)
v3 = sat_o.v_f
h4 = sat_o.h_f + v3 * (P_HI - P_OP) * 100
# T4: P-s a 74 y 76 bar (no hay 75 bar en la tabla) y luego interpolación en P
from thermo_solver.interpolation import linear_interpolate
a4, b4 = db.ps(74, sat_o.s_f), db.ps(76, sat_o.s_f)
t4ev = linear_interpolate(x=P_HI, x1=74, y1=a4.T_C, x2=76, y2=b4.T_C, property_name="T", x_name="P",
                          x_unit="bar", y_unit="°C", note=f"Después de evaluar s={sat_o.s_f:.4f} en ambas presiones")
st(4, P_HI, t4ev.result, None, h4, sat_o.s_f, "líq. comp.", "h4=h3+v3(P4-P3); T4 por P-s, s4=s3",
   [*[e for e in a4.events if e.x_name == "s"], *[e for e in b4.events if e.x_name == "s"], t4ev])
# 11: líquido saturado a 1.5 MPa (dren CAA cerrado)
st(11, P_RH, sat_rh.T_C, 0.0, sat_rh.h_f, sat_rh.s_f, "líq. sat.", "x=0 @1.5 MPa", sat_rh.events)
# 12: trampa, h12=h11
x12 = (sat_rh.h_f - sat_o.h_f) / sat_o.h_fg
st(12, P_OP, sat_o.T_C, x12, sat_rh.h_f, sat_o.s_f + x12 * sat_o.s_fg, "mezcla", "h12=h11 (estrangulamiento)")
# 5: agua de alimentación a 7.5 MPa y T5 = T11 (supuesto estándar)
pt5 = db.pt(P_HI, sat_rh.T_C)
st(5, P_HI, sat_rh.T_C, None, pt5.h_kJkg, pt5.s_kJkgK, "líq. comp.", "P-T, T5=T11=Tsat(1.5 MPa)", pt5.events)
# 6
pt6 = db.pt(P_HI, T6)
st(6, P_HI, T6, None, pt6.h_kJkg, pt6.s_kJkgK, "vapor sobrec.", "P-T", pt6.events)
# 7: s7=s6 a 1.5 MPa
ps7 = db.ps(P_RH, pt6.s_kJkgK)
st(7, P_RH, ps7.T_C, ps7.x, ps7.h_kJkg, ps7.s_kJkgK, ps7.phase, "P-s, s7=s6", ps7.events)
# 8
pt8 = db.pt(P_RH, T8)
st(8, P_RH, T8, None, pt8.h_kJkg, pt8.s_kJkgK, "vapor sobrec.", "P-T", pt8.events)
# 9, 10 isentrópicos desde 8
ps9 = db.ps(P_OP, pt8.s_kJkgK)
st(9, P_OP, ps9.T_C, ps9.x, ps9.h_kJkg, ps9.s_kJkgK, ps9.phase, "P-s, s9=s8", ps9.events)
ps10 = db.ps(P_C, pt8.s_kJkgK)
st(10, P_C, ps10.T_C, ps10.x, ps10.h_kJkg, ps10.s_kJkgK, ps10.phase, "P-s, s10=s8", ps10.events)

h = {n: S[n]["h"] for n in S}
def cycle(h10):
    y1 = (h[5] - h[4]) / (h[7] - h[11])
    y2 = (h[3] - h[2] - y1 * (h[12] - h[2])) / (h[9] - h[2])
    z = 1 - y1 - y2
    wt = (h[6] - h[7]) + (1 - y1) * (h[8] - h[9]) + z * (h[9] - h10)
    wp = z * (h[2] - h[1]) + (h[4] - h[3])
    qin = (h[6] - h[5]) + (1 - y1) * (h[8] - h[7])
    qout = z * (h10 - h[1])
    wn = wt - wp
    m = W_NET_MW * 1000 / wn
    return dict(y1=y1, y2=y2, z=z, wT=wt, wP=wp, qin=qin, qout=qout, wnet=wn,
                eta=wn / qin, eta_check=1 - qout / qin, m=m, m7=y1 * m, m9=y2 * m, m10=z * m,
                W_T_MW=m * wt / 1000, W_P_MW=m * wp / 1000, Q_in_MW=m * qin / 1000, Q_out_MW=m * qout / 1000)

ideal = cycle(h[10])
h10b = sat_c.h_f + X10_ESQUEMA * sat_c.h_fg
s10b = sat_c.s_f + X10_ESQUEMA * sat_c.s_fg
esquema = cycle(h10b)
esquema.update(h10=h10b, s10=s10b, eta_s_9_10=(h[9] - h10b) / (h[9] - h[10]))

ev_out = {}
for n, evs in EV.items():
    for i, e in enumerate(evs):
        f = OUT / f"interp_e{n}_{i+1}_{e.property_name}.svg"
        render_svg(e, f, title=f"Estado {n}: {e.property_name}({e.x_name}) - esquema no a escala")
        ev_out.setdefault(n, []).append({**e.to_dict(), "svg": f.name})

# Domo de saturación (datos de la base) para el T-s
dome = []
with db.connect() as c:
    for r in c.execute("SELECT T_C,s_f,s_g FROM saturated_water ORDER BY CAST(T_C AS REAL)"):
        dome.append((float(r[0]), float(r[1]), float(r[2])))
json.dump(dict(states=S, ideal=ideal, esquema_x10=esquema, interpolations=ev_out,
               sat={"Tsat_75": sat_hi.T_C, "sf_75": sat_hi.s_f, "sg_75": sat_hi.s_g,
                    "Tsat_15": sat_rh.T_C, "sg_15": sat_rh.s_g, "Tsat_5": sat_o.T_C,
                    "sat_c": sat_c.to_dict(), "v1": v1, "v3": v3},
               dome=dome), open(OUT / "p1.json", "w"), indent=1, default=str)

print(f"{'E':>3} {'P bar':>7} {'T °C':>9} {'x':>7} {'h kJ/kg':>10} {'s':>8}  cómo")
for n in sorted(S):
    d = S[n]
    T = f"{d['T_C']:.2f}" if d['T_C'] is not None else "—"
    x = f"{d['x']:.4f}" if d['x'] is not None else "—"
    print(f"{n:>3} {d['P_bar']:>7g} {T:>9} {x:>7} {d['h']:>10.2f} {d['s']:>8.4f}  {d['fase']}; {d['como']}")
print("v1", v1, "v3", v3)
for k, r in (("IDEAL", ideal), ("x10=0.892", esquema)):
    print(k, {a: round(b, 5) for a, b in r.items()})
for n, evs in ev_out.items():
    for e in evs:
        print(n, e["property_name"], e["x_name"], e["x"], (e["x1"], e["y1"]), (e["x2"], e["y2"]), e["result"], e["note"])
