"""Genera solucion_problema1.html a partir de p1.json (resultados del solver)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parent
d = json.load(open(D / "p1.json"))
S = {int(k): v for k, v in d["states"].items()}
r = d["ideal"]; sat = d["sat"]; sc = sat["sat_c"]
h = {n: S[n]["h"] for n in S}
f = lambda v, n=2: "—" if v is None else f"{v:.{n}f}"

fase = {"superheated_vapor": "vapor sobrecal.", "two_phase_mixture": "mezcla"}
rows = "".join(
    f"<tr><td>{n}</td><td>{S[n]['P_bar']:g}</td><td>{f(S[n]['T_C']) if n not in (2,4) else '≈T'+('1' if n==2 else '3')}</td>"
    f"<td>{f(S[n]['x'],4)}</td><td>{f(S[n]['h'])}</td><td>{f(S[n]['s'],4)}</td>"
    f"<td>{fase.get(S[n]['fase'], S[n]['fase'])}</td><td>{S[n]['como']}</td></tr>" for n in sorted(S))

interp_rows = ""
for n, evs in sorted(d["interpolations"].items(), key=lambda kv: int(kv[0])):
    for e in evs:
        interp_rows += (f"<tr><td>{n}</td><td>{e['property_name']}({e['x_name']})</td><td>{e['note']}</td>"
                        f"<td>({e['x1']:.6g}, {e['y1']:.6g})</td><td>({e['x2']:.6g}, {e['y2']:.6g})</td>"
                        f"<td><b>({e['x']:.6g}, {e['result']:.6g})</b></td></tr>")
svgs = ""
for n, evs in sorted(d["interpolations"].items(), key=lambda kv: int(kv[0])):
    for e in evs:
        svgs += f'<div class="fig">{(D/"interpolaciones"/e["svg"]).read_text()}</div>'

ts = (D / "diagrama_Ts.svg").read_text().replace('width="900" height="620"', 'viewBox="0 0 900 620"', 1)

def blk(title, plan, res, out):
    return (f'<div class="blk"><h4>{title}</h4><p><b>PLANTEAMIENTO:</b> {plan}</p>'
            f'<p><b>RESOLUCIÓN:</b> {res}</p><p class="res"><b>RESULTADO:</b> {out}</p></div>')

z = r["z"]; y1 = r["y1"]; y2 = r["y2"]
carnot = 1 - (sc["T_C"] + 273.15) / (500 + 273.15)
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Problema 1 - Rankine regenerativo con recalentamiento</title>
<style>
@page {{ size: A4; margin: 16mm 14mm; }}
body {{ font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; color:#111; }}
h1 {{ font-size: 17pt; margin:0 0 4px; }} h2 {{ font-size: 13pt; border-bottom: 2px solid #1f4e9c; color:#1f4e9c; margin-top:18px; }}
h4 {{ margin: 6px 0 2px; }}
table {{ border-collapse: collapse; width: 100%; margin: 6px 0; font-size: 9.3pt; }}
th, td {{ border: 1px solid #999; padding: 3px 5px; text-align: center; }} th {{ background:#e8eef8; }}
.blk {{ border-left: 3px solid #1f4e9c; padding: 2px 10px; margin: 6px 0; page-break-inside: avoid; }}
.blk p {{ margin: 2px 0; }} .res {{ color:#0b5d1e; }}
.big {{ font-size: 12pt; }} .note {{ color:#555; font-size: 9pt; }}
.fig {{ display:inline-block; width:48%; margin:1%; page-break-inside: avoid; }} .fig svg {{ width:100%; height:auto; }}
.ts svg {{ width:100%; height:auto; }} .pb {{ page-break-before: always; }}
</style></head><body>
<h1>PROBLEMA 1 – Ciclo Rankine ideal regenerativo con recalentamiento</h1>
<p class="note">Propiedades: base SQLite <code>thermodynamic_tables.sqlite</code> (repositorio Tablas.KchaParedes). Cálculo: Python.
Supuestos: turbinas y bombas isentrópicas; 1, 3 y 11 líquido saturado; trampa h12 = h11; T5 = T11 = Tsat(1.5 MPa).</p>

<h2>Resultados</h2>
<table class="big"><tr><th>Magnitud</th><th>Valor</th></tr>
<tr><td>Flujo másico a la turbina, ṁ</td><td><b>{r['m']:.2f} kg/s</b></td></tr>
<tr><td>Vapor al calentador cerrado, ṁ7 (y1 = {y1:.4f})</td><td><b>{r['m7']:.2f} kg/s</b></td></tr>
<tr><td>Vapor al calentador abierto, ṁ9 (y2 = {y2:.4f})</td><td><b>{r['m9']:.2f} kg/s</b></td></tr>
<tr><td>Vapor al condensador, ṁ10</td><td>{r['m10']:.2f} kg/s</td></tr>
<tr><td>w<sub>T</sub> / w<sub>B</sub> / w<sub>neto</sub></td><td>{r['wT']:.2f} / {r['wP']:.2f} / {r['wnet']:.2f} kJ/kg</td></tr>
<tr><td>q<sub>in</sub> / q<sub>out</sub></td><td>{r['qin']:.2f} / {r['qout']:.2f} kJ/kg</td></tr>
<tr><td>Q̇<sub>in</sub> / Q̇<sub>out</sub> / Ẇ<sub>T</sub> / Ẇ<sub>B</sub></td><td>{r['Q_in_MW']:.2f} / {r['Q_out_MW']:.2f} / {r['W_T_MW']:.2f} / {r['W_P_MW']:.2f} MW</td></tr>
<tr><td><b>Eficiencia térmica η</b></td><td><b>{r['eta']*100:.2f} %</b></td></tr>
<tr><td>Referencia Carnot (40.30 °C – 500 °C)</td><td>{carnot*100:.2f} %</td></tr></table>

<h2>1. Tabla de estados</h2>
<p class="note">Unidades: P en bar (7.5 MPa = 75; 1.5 MPa = 15; 500 kPa = 5; 7.5 kPa = 0.075), T en °C, h en kJ/kg, s en kJ/(kg·K).</p>
<table><tr><th>E</th><th>P</th><th>T</th><th>x</th><th>h</th><th>s</th><th>Fase</th><th>Cómo se halló</th></tr>{rows}</table>

{blk("Estado 2 – Bomba 1", f"h2 = h1 + v1(P2 − P1), v1 = {sat['v1']:.7f} m³/kg",
     f"h2 = {h[1]:.2f} + {sat['v1']:.7f}·(500 − 7.5)", f"h2 = {h[2]:.2f} kJ/kg")}
{blk("Estado 4 – Bomba 2", f"h4 = h3 + v3(P4 − P3), v3 = {sat['v3']:.7f} m³/kg",
     f"h4 = {h[3]:.2f} + {sat['v3']:.7f}·(7500 − 500)", f"h4 = {h[4]:.2f} kJ/kg")}
{blk("Estado 7 – Expansión isentrópica AP", "s7 = s6; a 15 bar s7 &gt; s<sub>g</sub> = %.4f → vapor sobrecalentado" % sat['sg_15'],
     "interpolación h(s) a 15 bar (ver tabla de interpolaciones)", f"h7 = {h[7]:.2f} kJ/kg, T7 = {S[7]['T_C']:.2f} °C")}
{blk("Estado 9 – Expansión isentrópica BP", "s9 = s8 a 5 bar → vapor sobrecalentado",
     "interpolación h(s) a 5 bar", f"h9 = {h[9]:.2f} kJ/kg, T9 = {S[9]['T_C']:.2f} °C")}
{blk("Estado 10 – Salida de turbina", "s10 = s8; x10 = (s10 − s<sub>f</sub>)/s<sub>fg</sub>; h10 = h<sub>f</sub> + x10·h<sub>fg</sub>",
     f"x10 = ({S[10]['s']:.4f} − {sc['s_f']:.5f})/{sc['s_fg']:.4f} = {S[10]['x']:.4f}; h10 = {sc['h_f']:.2f} + {S[10]['x']:.4f}·{sc['h_fg']:.1f}",
     f"h10 = {h[10]:.2f} kJ/kg")}
{blk("Estado 12 – Trampa de vapor", "h12 = h11; x12 = (h12 − h<sub>f</sub>)/h<sub>fg</sub> a 5 bar",
     f"x12 = ({h[12]:.2f} − {h[3]:.2f})/h<sub>fg</sub>(5 bar)", f"h12 = {h[12]:.2f} kJ/kg, x12 = {S[12]['x']:.4f}")}

<h3>Interpolaciones lineales &nbsp;<span class="note">y = y1 + (x − x1)/(x2 − x1)·(y2 − y1)</span></h3>
<table><tr><th>E</th><th>Propiedad</th><th>Condición</th><th>A (x1, y1)</th><th>B (x2, y2)</th><th>P (x, y)</th></tr>{interp_rows}</table>
<p class="note">Ejemplo (estado 7): h7 = 2945.9 + (6.7601 − 6.7521)/(6.7738 − 6.7521)·(2957.5 − 2945.9) = {h[7]:.2f} kJ/kg.
Estado 5: interpolación bilineal (T a 74 y 76 bar, luego P = 75 bar).</p>

<h2>2. Diagrama T–s</h2>
<div class="ts">{ts}</div>
<p class="note">Esquema no a escala exacta. Domo y estados desde la base; T2 ≈ T1 y T4 ≈ T3 (no calculados).</p>

<h2>3. Flujo másico de vapor a la turbina</h2>
{blk("Calentador cerrado", "y1(h7 − h11) = h5 − h4 → y1 = (h5 − h4)/(h7 − h11)",
     f"y1 = ({h[5]:.2f} − {h[4]:.2f})/({h[7]:.2f} − {h[11]:.2f})", f"y1 = {y1:.5f}")}
{blk("Calentador abierto", "y2·h9 + y1·h12 + (1 − y1 − y2)·h2 = h3 → y2 = [h3 − h2 − y1(h12 − h2)]/(h9 − h2)",
     f"y2 = [{h[3]:.2f} − {h[2]:.2f} − {y1:.5f}·({h[12]:.2f} − {h[2]:.2f})]/({h[9]:.2f} − {h[2]:.2f})", f"y2 = {y2:.5f}; 1 − y1 − y2 = {z:.5f}")}
{blk("Trabajo de turbina", "w<sub>T</sub> = (h6 − h7) + (1 − y1)(h8 − h9) + (1 − y1 − y2)(h9 − h10)",
     f"w<sub>T</sub> = ({h[6]:.2f} − {h[7]:.2f}) + {1-y1:.5f}·({h[8]:.2f} − {h[9]:.2f}) + {z:.5f}·({h[9]:.2f} − {h[10]:.2f})", f"w<sub>T</sub> = {r['wT']:.2f} kJ/kg")}
{blk("Trabajo de bombas", "w<sub>B</sub> = (1 − y1 − y2)(h2 − h1) + (h4 − h3)",
     f"w<sub>B</sub> = {z:.5f}·({h[2]:.2f} − {h[1]:.2f}) + ({h[4]:.2f} − {h[3]:.2f})", f"w<sub>B</sub> = {r['wP']:.2f} kJ/kg")}
{blk("Trabajo neto", "w<sub>neto</sub> = w<sub>T</sub> − w<sub>B</sub>", f"w<sub>neto</sub> = {r['wT']:.2f} − {r['wP']:.2f}", f"w<sub>neto</sub> = {r['wnet']:.2f} kJ/kg")}
{blk("Flujo másico", "ṁ = Ẇ<sub>neto</sub>/w<sub>neto</sub>", f"ṁ = 250 000/{r['wnet']:.2f}", f"ṁ = {r['m']:.2f} kg/s")}

<h2>4. Flujo de vapor a cada calentador</h2>
{blk("Calentador cerrado", "ṁ7 = y1·ṁ", f"ṁ7 = {y1:.5f}·{r['m']:.2f}", f"ṁ7 = {r['m7']:.2f} kg/s")}
{blk("Calentador abierto", "ṁ9 = y2·ṁ", f"ṁ9 = {y2:.5f}·{r['m']:.2f}", f"ṁ9 = {r['m9']:.2f} kg/s")}

<h2>5. Eficiencia térmica</h2>
{blk("Calor suministrado", "q<sub>in</sub> = (h6 − h5) + (1 − y1)(h8 − h7)",
     f"q<sub>in</sub> = ({h[6]:.2f} − {h[5]:.2f}) + {1-y1:.5f}·({h[8]:.2f} − {h[7]:.2f})", f"q<sub>in</sub> = {r['qin']:.2f} kJ/kg")}
{blk("Calor rechazado", "q<sub>out</sub> = (1 − y1 − y2)(h10 − h1)",
     f"q<sub>out</sub> = {z:.5f}·({h[10]:.2f} − {h[1]:.2f})", f"q<sub>out</sub> = {r['qout']:.2f} kJ/kg")}
{blk("Eficiencia térmica", "η = w<sub>neto</sub>/q<sub>in</sub>  (comprobación: η = 1 − q<sub>out</sub>/q<sub>in</sub>)",
     f"η = {r['wnet']:.2f}/{r['qin']:.2f};  1 − {r['qout']:.2f}/{r['qin']:.2f}", f"η = {r['eta']*100:.2f} %")}
{blk("Referencia de Carnot", "η<sub>C</sub> = 1 − T<sub>L</sub>/T<sub>H</sub>",
     f"η<sub>C</sub> = 1 − ({sc['T_C']:.2f} + 273.15)/(500 + 273.15)", f"η<sub>C</sub> = {carnot*100:.2f} %")}

<h2 class="pb">Anexo – Gráficos de interpolación X–Y</h2>
<p class="note">Generados por el repositorio. Esquemas representativos, no a escala.</p>
{svgs}
</body></html>"""
(D / "solucion_problema1.html").write_text(html, encoding="utf-8")
print("ok")
