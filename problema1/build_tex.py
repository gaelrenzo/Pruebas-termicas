"""Genera solucion_problema1.tex (LaTeX) a partir de p1.json, la salida del solver.
Todas las cifras proceden de p1.json; aquí solo se maqueta."""
import json
from pathlib import Path

D = Path(__file__).resolve().parent
d = json.load(open(D / "p1.json"))
S = {int(k): v for k, v in d["states"].items()}
r = d["ideal"]; sat = d["sat"]; sc = sat["sat_c"]
h = {n: S[n]["h"] for n in S}
s = {n: S[n]["s"] for n in S}
T = {n: S[n]["T_C"] for n in S}
y1, y2, z = r["y1"], r["y2"], r["z"]
carnot = 1 - (sc["T_C"] + 273.15) / (500 + 273.15)


def n_(v, k=2):
    return "--" if v is None else f"{v:.{k}f}"


PBAR = {75.0: r"7.5~\text{MPa}", 15.0: r"1.5~\text{MPa}", 5.0: r"500~\text{kPa}", 0.075: r"7.5~\text{kPa}"}
FASE = {"líq. sat.": "Líquido saturado", "líq. comp.": "Líquido comprimido", "vapor sobrec.": "Vapor sobrecalentado",
        "superheated_vapor": "Vapor sobrecalentado", "two_phase_mixture": "Mezcla", "mezcla": "Mezcla"}
COMO = {1: r"$x=0$ a 7.5 kPa", 2: r"$s_2=s_1$ (bomba isentrópica)", 3: r"$x=0$ a 500 kPa",
        4: r"$s_4=s_3$ (bomba isentrópica)", 5: r"$T_5=T_{11}$, tabla $P$--$T$", 6: r"Tabla $P$--$T$",
        7: r"$s_7=s_6$, búsqueda $P$--$s$", 8: r"Tabla $P$--$T$", 9: r"$s_9=s_8$, búsqueda $P$--$s$",
        10: r"$s_{10}=s_8$, mezcla", 11: r"$x=0$ a 1.5 MPa", 12: r"$h_{12}=h_{11}$ (trampa)"}

state_rows = "\n".join(
    f"{n} & ${PBAR[S[n]['P_bar']]}$ & {n_(T[n])} & {n_(S[n]['x'],4)} & {n_(h[n])} & {n_(s[n],4)} & "
    f"{FASE.get(S[n]['fase'], S[n]['fase'])} & {COMO[n]} \\\\" for n in sorted(S))

ts_rows = "\n".join(f"{n} & ${PBAR[S[n]['P_bar']]}$ & {n_(T[n])} & {n_(s[n],4)} \\\\" for n in sorted(S))


def paso(titulo, plan, res, out):
    return rf"""
\begin{{paso}}{{{titulo}}}
\textbf{{Planteamiento:}}\hfill$\displaystyle {plan}$\hfill\null\par\smallskip
\textbf{{Resolución:}}\hfill$\displaystyle {res}$\hfill\null\par\smallskip
\resultado{{{out}}}
\end{{paso}}"""


# ---------- interpolaciones ----------
SYM = {"h": "h", "s": "s", "T": "T", "T_sat": "T_{sat}"}
XU = {"kJ/(kg·K)": r"kJ/(kg$\cdot$K)", "kJ/kg": "kJ/kg", "°C": r"$^\circ$C", "bar": "bar"}
interp_rows, interp_figs = [], []
for st, evs in sorted(d["interpolations"].items(), key=lambda kv: int(kv[0])):
    for e in evs:
        yname, xname = SYM.get(e["property_name"], e["property_name"]), SYM.get(e["x_name"], e["x_name"])
        note = e["note"].replace("Después de evaluar", "tras evaluar").replace("°C", r"$^\circ$C")
        interp_rows.append(
            f"{st} & ${yname}({xname})$ & {note} & $({e['x1']:.6g},\\ {e['y1']:.6g})$ & "
            f"$({e['x2']:.6g},\\ {e['y2']:.6g})$ & $\\mathbf{{({e['x']:.6g},\\ {e['result']:.6g})}}$ \\\\")
        t = (e["x"] - e["x1"]) / (e["x2"] - e["x1"])
        rising = e["y2"] >= e["y1"]
        X1, X2 = 0.5, 5.0
        ya, yb = (0.5, 2.8) if rising else (2.8, 0.5)
        xp, yp = X1 + t * (X2 - X1), ya + t * (yb - ya)
        g = lambda v: f"{v:.6g}"
        sub = (rf"${yname}={g(e['y1'])}+\dfrac{{{g(e['x'])}-{g(e['x1'])}}}{{{g(e['x2'])}-{g(e['x1'])}}}"
               rf"\,({g(e['y2'])}-{g(e['y1'])})=\mathbf{{{g(e['result'])}}}$")
        interp_figs.append(rf"""
\begin{{minipage}}[t]{{0.485\textwidth}}\centering
\begin{{tikzpicture}}[scale=0.82,font=\scriptsize]
\draw[-latex,thick] (0,0)--(5.6,0) node[right]{{${xname}$}};
\draw[-latex,thick] (0,0)--(0,3.4) node[above]{{${yname}$}};
\draw[azul,thick] ({X1},{ya})--({X2},{yb});
\draw[dashed,gray!70] ({X1},0)--({X1},{ya})--(0,{ya});
\draw[dashed,gray!70] ({X2},0)--({X2},{yb})--(0,{yb});
\draw[dashed,rojo!70] ({xp:.3f},0)--({xp:.3f},{yp:.3f})--(-1.45,{yp:.3f});
\fill[azul] ({X1},{ya}) circle (1.8pt);
\fill[azul] ({X2},{yb}) circle (1.8pt);
\fill[rojo] ({xp:.3f},{yp:.3f}) circle (2.1pt);
\node[{'below right' if rising else 'above right'},azul] at ({X1},{ya}) {{A({g(e['x1'])}; {g(e['y1'])})}};
\node[{'above left' if rising else 'below left'},azul] at ({X2},{yb}) {{B({g(e['x2'])}; {g(e['y2'])})}};
\node[{('above right,yshift=7pt' if t < 0.3 else 'above left') if rising else 'above right'},rojo,fill=white,inner sep=1pt] at ({xp:.3f},{yp:.3f}) {{\textbf{{P({g(e['x'])}; {g(e['result'])})}}}};
\node[below] at ({X1},0) {{{g(e['x1'])}}};
\node[below] at ({X2},0) {{{g(e['x2'])}}};
\node[below,rojo] at ({xp:.3f},-0.33) {{\textbf{{{g(e['x'])}}}}};
\node[left] at (0,{ya}) {{{g(e['y1'])}}};
\node[left] at (0,{yb}) {{{g(e['y2'])}}};
\node[left,rojo,fill=white,inner sep=1pt] at (-1.45,{yp:.3f}) {{\textbf{{{g(e['result'])}}}}};
\end{{tikzpicture}}\\[2pt]
{{\scriptsize\textbf{{Estado {st}:}} ${yname}({xname})$, {note}}}\\[1pt]
{{\scriptsize {sub}}}
\end{{minipage}}""")
figs_tex = "\\hfill".join(interp_figs[:2])
for i in range(2, len(interp_figs), 2):
    figs_tex += "\n\n\\vspace{14pt}\n" + "\\hfill".join(interp_figs[i:i + 2])

# ---------- diagrama T-s ----------
dome = d["dome"]
liq = [(r_[1], r_[0]) for r_ in dome][::4] + [(dome[-1][1], dome[-1][0])]
vap = [(r_[2], r_[0]) for r_ in dome][::4] + [(dome[-1][2], dome[-1][0])]
coords = lambda pts: " ".join(f"({a:.4f},{b:.3f})" for a, b in pts)
P = {n: (s[n], T[n]) for n in S}
a75, b75 = (sat["sf_75"], sat["Tsat_75"]), (sat["sg_75"], sat["Tsat_75"])
cyc = [P[1], P[2], P[3], P[4], P[5], a75, b75, P[6], P[7], P[8], P[9], P[10], P[1]]
lab = {1: "below left", 2: "below right", 3: "left", 4: "below right", 5: "left", 6: "above right", 7: "below right",
       8: "above right", 9: "right", 10: "below right", 11: "above right", 12: "below right"}
marks = "\n".join(rf"\node[circle,fill=azul,inner sep=1.4pt,label={{{lab[n]}:\textbf{{{n}}}}}] at (axis cs:{P[n][0]:.4f},{P[n][1]:.3f}) {{}};" for n in sorted(P))

tex = rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{lmodern}}
\usepackage[spanish,es-nodecimaldot,es-noshorthands]{{babel}}
\usepackage[margin=2cm,top=2.2cm]{{geometry}}
\usepackage{{amsmath,amssymb,booktabs,array,longtable,multirow,xcolor,tikz,pgfplots,fancyhdr,enumitem,caption}}
\usepackage[most]{{tcolorbox}}
\pgfplotsset{{compat=1.17}}
\definecolor{{azul}}{{RGB}}{{31,78,156}}
\definecolor{{rojo}}{{RGB}}{{192,57,43}}
\definecolor{{verde}}{{RGB}}{{11,93,30}}
\definecolor{{fondo}}{{RGB}}{{240,244,251}}
\captionsetup{{font=small,labelfont=bf}}
\pagestyle{{fancy}}\fancyhf{{}}
\lhead{{\small\color{{azul}}Problema 1 -- Rankine regenerativo con recalentamiento}}
\rhead{{\small\thepage}}
\renewcommand{{\headrulewidth}}{{0.4pt}}
\newtcolorbox{{paso}}[1]{{enhanced,breakable,colback=white,colframe=azul,boxrule=0.6pt,arc=2pt,left=6pt,right=6pt,top=9pt,bottom=3pt,
  title={{#1}},fonttitle=\bfseries\small,coltitle=white,colbacktitle=azul,attach boxed title to top left={{xshift=6pt,yshift=-2mm}},boxed title style={{arc=1pt,boxrule=0pt}},before skip=10pt}}
\newcommand{{\resultado}}[1]{{\par\noindent\colorbox{{verde!8}}{{\color{{verde}}\textbf{{Resultado:}}\ $\displaystyle #1$}}}}
\newcommand{{\pct}}{{\mbox{{\char37}}}}
\setlength{{\parindent}}{{0pt}}
\renewcommand{{\arraystretch}}{{1.18}}
\abovedisplayskip=4pt \belowdisplayskip=4pt
\begin{{document}}

\begin{{tcolorbox}}[colback=azul,colframe=azul,coltext=white,arc=3pt]
{{\LARGE\bfseries Problema 1}}\\[2pt]
{{\large Ciclo Rankine ideal regenerativo con recalentamiento}}\\[2pt]
{{\small Un calentador cerrado (1.5 MPa) y uno abierto (500 kPa) \textbullet\ $\dot W_{{neto}}=250$ MW}}
\end{{tcolorbox}}

\begin{{tcolorbox}}[colback=fondo,colframe=fondo,arc=2pt]
\small\textbf{{Fuente de propiedades:}} base SQLite \texttt{{thermodynamic\_tables.sqlite}} (repositorio \emph{{Tablas.KchaParedes}}). Cálculo en Python.\\
\textbf{{Supuestos:}} turbinas y bombas isentrópicas; estados 1, 3 y 11 líquido saturado; trampa $h_{{12}}=h_{{11}}$; $T_5=T_{{11}}=T_{{sat}}(1.5~\text{{MPa}})$.
\end{{tcolorbox}}

\section*{{Resumen de resultados}}
\begin{{center}}
\begin{{tabular}}{{lr}}
\toprule
\textbf{{Magnitud}} & \textbf{{Valor}}\\ \midrule
Flujo másico a la turbina, $\dot m$ & $\mathbf{{{r['m']:.2f}~kg/s}}$\\
Vapor al calentador cerrado, $\dot m_7$ \;($y_1={y1:.4f}$) & $\mathbf{{{r['m7']:.2f}~kg/s}}$\\
Vapor al calentador abierto, $\dot m_9$ \;($y_2={y2:.4f}$) & $\mathbf{{{r['m9']:.2f}~kg/s}}$\\
Vapor al condensador, $\dot m_{{10}}$ & ${r['m10']:.2f}$ kg/s\\ \midrule
$w_T$ \,/\, $w_B$ \,/\, $w_{{neto}}$ & ${r['wT']:.2f}$ / ${r['wP']:.2f}$ / ${r['wnet']:.2f}$ kJ/kg\\
$q_{{in}}$ \,/\, $q_{{out}}$ & ${r['qin']:.2f}$ / ${r['qout']:.2f}$ kJ/kg\\
$\dot Q_{{in}}$ \,/\, $\dot Q_{{out}}$ & ${r['Q_in_MW']:.2f}$ / ${r['Q_out_MW']:.2f}$ MW\\
$\dot W_T$ \,/\, $\dot W_B$ & ${r['W_T_MW']:.2f}$ / ${r['W_P_MW']:.2f}$ MW\\ \midrule
\textbf{{Eficiencia térmica}} $\eta$ & $\mathbf{{{r['eta']*100:.2f}\,\pct}}$\\
Referencia de Carnot (40.30\,$^\circ$C -- 500\,$^\circ$C) & ${carnot*100:.2f}\,\pct$\\
\bottomrule
\end{{tabular}}
\end{{center}}

\section*{{1. Tabla de propiedades de los estados}}
{{\footnotesize\setlength{{\tabcolsep}}{{4pt}}
\begin{{longtable}}{{c c r r r r l l}}
\toprule
E & $P$ & $T$ ($^\circ$C) & $x$ & $h$ (kJ/kg) & $s$ (kJ/kg$\cdot$K) & Fase & Cómo se halló\\ \midrule
{state_rows}
\bottomrule
\end{{longtable}}}}

\subsection*{{Justificación estado por estado}}
{paso("Estado 1 -- Salida del condensador", r"P_1=7.5~\text{kPa},\quad x_1=0", r"h_1=h_f,\quad s_1=s_f,\quad v_1=1/\rho_f", rf"h_1={h[1]:.2f}~\text{{kJ/kg}},\ s_1={s[1]:.4f}~\text{{kJ/kg·K}},\ v_1={sat['v1']:.7f}~\text{{m}}^3/\text{{kg}}")}
{paso("Estado 2 -- Bomba 1", r"h_2=h_1+v_1\,(P_2-P_1),\qquad s_2=s_1", rf"h_2={h[1]:.2f}+{sat['v1']:.7f}\,(500-7.5)", rf"h_2={h[2]:.2f}~\text{{kJ/kg}},\quad T_2={T[2]:.2f}~^\circ\text{{C}}")}
{paso("Estado 3 -- Salida del calentador abierto", r"P_3=500~\text{kPa},\quad x_3=0", r"h_3=h_f,\quad s_3=s_f,\quad v_3=1/\rho_f", rf"h_3={h[3]:.2f}~\text{{kJ/kg}},\ T_3={T[3]:.2f}~^\circ\text{{C}},\ v_3={sat['v3']:.7f}~\text{{m}}^3/\text{{kg}}")}
{paso("Estado 4 -- Bomba 2", r"h_4=h_3+v_3\,(P_4-P_3),\qquad s_4=s_3", rf"h_4={h[3]:.2f}+{sat['v3']:.7f}\,(7500-500)", rf"h_4={h[4]:.2f}~\text{{kJ/kg}},\quad T_4={T[4]:.2f}~^\circ\text{{C}}")}
{paso("Estado 5 -- Salida del calentador cerrado", r"P_5=7.5~\text{MPa},\quad T_5=T_{11}=T_{sat}(1.5~\text{MPa})", rf"\text{{interpolación bilineal en }}T={T[5]:.2f}~^\circ\text{{C entre 74 y 76 bar}}", rf"h_5={h[5]:.2f}~\text{{kJ/kg}},\quad s_5={s[5]:.4f}~\text{{kJ/kg·K}}")}
{paso("Estado 6 -- Entrada a la turbina AP", r"P_6=7.5~\text{MPa},\quad T_6=500~^\circ\text{C}", r"\text{interpolación en }P\text{ entre 74 y 76 bar}", rf"h_6={h[6]:.2f}~\text{{kJ/kg}},\quad s_6={s[6]:.4f}~\text{{kJ/kg·K}}")}
{paso("Estado 7 -- Primera extracción", rf"s_7=s_6={s[6]:.4f}\ >\ s_g(1.5~\text{{MPa}})={sat['sg_15']:.4f}\ \Rightarrow\ \text{{vapor sobrecalentado}}", r"\text{interpolación } h(s)\text{ y } T(s)\text{ a 1.5 MPa}", rf"h_7={h[7]:.2f}~\text{{kJ/kg}},\quad T_7={T[7]:.2f}~^\circ\text{{C}}")}
{paso("Estado 8 -- Salida del recalentador", r"P_8=1.5~\text{MPa},\quad T_8=450~^\circ\text{C}", r"\text{lectura directa de la tabla}", rf"h_8={h[8]:.2f}~\text{{kJ/kg}},\quad s_8={s[8]:.4f}~\text{{kJ/kg·K}}")}
{paso("Estado 9 -- Segunda extracción", r"s_9=s_8\ >\ s_g(500~\text{kPa})\ \Rightarrow\ \text{vapor sobrecalentado}", r"\text{interpolación } h(s)\text{ y } T(s)\text{ a 500 kPa}", rf"h_9={h[9]:.2f}~\text{{kJ/kg}},\quad T_9={T[9]:.2f}~^\circ\text{{C}}")}
{paso("Estado 10 -- Salida de la turbina BP", r"x_{10}=\frac{s_{10}-s_f}{s_{fg}},\qquad h_{10}=h_f+x_{10}\,h_{fg}", rf"x_{{10}}=\frac{{{s[10]:.4f}-{sc['s_f']:.5f}}}{{{sc['s_fg']:.4f}}}={S[10]['x']:.4f},\qquad h_{{10}}={sc['h_f']:.2f}+{S[10]['x']:.4f}\,({sc['h_fg']:.1f})", rf"x_{{10}}={S[10]['x']:.4f},\quad h_{{10}}={h[10]:.2f}~\text{{kJ/kg}}")}
{paso("Estado 11 -- Dren del calentador cerrado", r"P_{11}=1.5~\text{MPa},\quad x_{11}=0", r"h_{11}=h_f,\quad s_{11}=s_f", rf"h_{{11}}={h[11]:.2f}~\text{{kJ/kg}},\quad T_{{11}}={T[11]:.2f}~^\circ\text{{C}}")}
{paso("Estado 12 -- Trampa de vapor", r"h_{12}=h_{11},\qquad x_{12}=\frac{h_{12}-h_f}{h_{fg}}\Big|_{500~\text{kPa}}", rf"x_{{12}}=\frac{{{h[12]:.2f}-{h[3]:.2f}}}{{h_{{fg}}(500~\text{{kPa}})}}", rf"h_{{12}}={h[12]:.2f}~\text{{kJ/kg}},\quad x_{{12}}={S[12]['x']:.4f}")}

\subsection*{{Interpolaciones lineales}}
\[
y = y_1 + \frac{{x-x_1}}{{x_2-x_1}}\,(y_2-y_1)
\qquad\text{{con }}A(x_1,y_1),\ B(x_2,y_2),\ P(x,y)
\]
Ejemplo (estado 7):
\[
h_7 = 2945.9+\frac{{6.7601-6.7521}}{{6.7738-6.7521}}\,(2957.5-2945.9) = \mathbf{{{h[7]:.2f}~kJ/kg}}
\]
{{\footnotesize
\begin{{longtable}}{{c c p{{4.3cm}} c c c}}
\toprule
E & Prop. & Condición & $A(x_1,y_1)$ & $B(x_2,y_2)$ & $P(x,y)$\\ \midrule
{chr(10).join(interp_rows)}
\bottomrule
\end{{longtable}}}}

\subsubsection*{{Gráficos de interpolación $X$--$Y$}}
{{\small\color{{gray}} Esquemas representativos, no a escala.}}\par\medskip
{figs_tex}

\newpage
\section*{{2. Diagrama $T$--$s$}}
\begin{{center}}
\begin{{tikzpicture}}
\begin{{axis}}[width=\textwidth,height=0.72\textwidth,xmin=0,xmax=9,ymin=0,ymax=560,
  xlabel={{$s$ [kJ/(kg$\cdot$K)]}},ylabel={{$T$ [$^\circ$C]}},grid=major,grid style={{gray!20}},
  legend style={{at={{(0.02,0.98)}},anchor=north west,font=\footnotesize}}]
\addplot[gray,thick,smooth] coordinates {{{coords(liq)} {coords(list(reversed(vap)))}}};
\addlegendentry{{Domo de saturación}}
\addplot[azul,very thick] coordinates {{{coords(cyc)}}};
\addlegendentry{{Ciclo}}
\addplot[rojo,dashed,thick] coordinates {{{coords([P[7], P[11]])}}};
\addlegendentry{{Extracciones}}
\addplot[rojo,dashed,thick,forget plot] coordinates {{{coords([P[9], P[3]])}}};
\addplot[rojo,dotted,thick,forget plot] coordinates {{{coords([P[11], P[12]])}}};
{marks}
\end{{axis}}
\end{{tikzpicture}}
\end{{center}}
{{\small\color{{gray}} Esquema no a escala exacta. Domo y estados desde la base. Los pares 1--2 y 3--4 casi se superponen porque la bomba eleva la temperatura menos de 1\,$^\circ$C.}}

\begin{{center}}
\begin{{tabular}}{{c c r r}}
\toprule
E & $P$ & $T$ ($^\circ$C) & $s$ (kJ/kg$\cdot$K)\\ \midrule
{ts_rows}
\bottomrule
\end{{tabular}}
\end{{center}}

\newpage
\section*{{3. Flujo másico de vapor a la turbina}}
{paso("Balance del calentador cerrado", r"y_1\,(h_7-h_{11}) = h_5-h_4 \quad\Rightarrow\quad y_1=\frac{h_5-h_4}{h_7-h_{11}}", rf"y_1=\frac{{{h[5]:.2f}-{h[4]:.2f}}}{{{h[7]:.2f}-{h[11]:.2f}}}", rf"y_1={y1:.5f}")}
{paso("Balance del calentador abierto", r"y_2h_9+y_1h_{12}+(1-y_1-y_2)h_2=h_3\ \Rightarrow\ y_2=\frac{h_3-h_2-y_1(h_{12}-h_2)}{h_9-h_2}", rf"y_2=\frac{{{h[3]:.2f}-{h[2]:.2f}-{y1:.5f}\,({h[12]:.2f}-{h[2]:.2f})}}{{{h[9]:.2f}-{h[2]:.2f}}}", rf"y_2={y2:.5f},\qquad 1-y_1-y_2={z:.5f}")}
{paso("Trabajo de turbina", r"w_T=(h_6-h_7)+(1-y_1)(h_8-h_9)+(1-y_1-y_2)(h_9-h_{10})", rf"\begin{{aligned}}w_T&=({h[6]:.2f}-{h[7]:.2f})+{1-y1:.5f}\,({h[8]:.2f}-{h[9]:.2f})\\&\quad+{z:.5f}\,({h[9]:.2f}-{h[10]:.2f})\end{{aligned}}", rf"w_T={r['wT']:.2f}~\text{{kJ/kg}}")}
{paso("Trabajo de bombas", r"w_B=(1-y_1-y_2)(h_2-h_1)+(h_4-h_3)", rf"w_B={z:.5f}\,({h[2]:.2f}-{h[1]:.2f})+({h[4]:.2f}-{h[3]:.2f})", rf"w_B={r['wP']:.2f}~\text{{kJ/kg}}")}
{paso("Trabajo neto", r"w_{neto}=w_T-w_B", rf"w_{{neto}}={r['wT']:.2f}-{r['wP']:.2f}", rf"w_{{neto}}={r['wnet']:.2f}~\text{{kJ/kg}}")}
{paso("Flujo másico", r"\dot m=\frac{\dot W_{neto}}{w_{neto}}", rf"\dot m=\frac{{250\,000~\text{{kW}}}}{{{r['wnet']:.2f}~\text{{kJ/kg}}}}", rf"\dot m={r['m']:.2f}~\text{{kg/s}}")}

\section*{{4. Flujo de vapor a cada calentador}}
{paso("Calentador cerrado", r"\dot m_7=y_1\,\dot m", rf"\dot m_7={y1:.5f}\,({r['m']:.2f})", rf"\dot m_7={r['m7']:.2f}~\text{{kg/s}}")}
{paso("Calentador abierto", r"\dot m_9=y_2\,\dot m", rf"\dot m_9={y2:.5f}\,({r['m']:.2f})", rf"\dot m_9={r['m9']:.2f}~\text{{kg/s}}")}

\section*{{5. Eficiencia térmica}}
{paso("Calor suministrado", r"q_{in}=(h_6-h_5)+(1-y_1)(h_8-h_7)", rf"q_{{in}}=({h[6]:.2f}-{h[5]:.2f})+{1-y1:.5f}\,({h[8]:.2f}-{h[7]:.2f})", rf"q_{{in}}={r['qin']:.2f}~\text{{kJ/kg}}")}
{paso("Calor rechazado", r"q_{out}=(1-y_1-y_2)(h_{10}-h_1)", rf"q_{{out}}={z:.5f}\,({h[10]:.2f}-{h[1]:.2f})", rf"q_{{out}}={r['qout']:.2f}~\text{{kJ/kg}}")}
{paso("Eficiencia térmica", r"\eta=\frac{w_{neto}}{q_{in}}\qquad\Big(\text{comprobación: }\eta=1-\frac{q_{out}}{q_{in}}\Big)", rf"\eta=\frac{{{r['wnet']:.2f}}}{{{r['qin']:.2f}}},\qquad 1-\frac{{{r['qout']:.2f}}}{{{r['qin']:.2f}}}", rf"\eta={r['eta']*100:.2f}\,\pct")}
{paso("Referencia de Carnot", r"\eta_C=1-\frac{T_L}{T_H}", rf"\eta_C=1-\frac{{{sc['T_C']:.2f}+273.15}}{{500+273.15}}", rf"\eta_C={carnot*100:.2f}\,\pct")}

\end{{document}}
"""
(D / "solucion_problema1.tex").write_text(tex, encoding="utf-8")
print("ok")
