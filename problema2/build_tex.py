"""Genera solucion_problema2.tex a partir de p2.json (salida del solver). Aquí solo se maqueta."""
import json
from pathlib import Path

D = Path(__file__).resolve().parent
d = json.load(open(D / "p2.json"))
S = {int(k): v for k, v in d["states"].items()}
r = d["cycle"]; sat = d["sat"]; sc = sat["sat_c"]; so = sat["sat_o"]
h = {n: S[n]["h"] for n in S}
s = {n: S[n]["s"] for n in S}
T = {n: S[n]["T_C"] for n in S}
y2, y3, z = r["y2"], r["y3"], r["z"]


def n_(v, k=2):
    return "--" if v is None else f"{v:.{k}f}"


PBAR = {120.0: r"120~\text{bar}", 20.0: r"20~\text{bar}", 3.0: r"3~\text{bar}", 0.06: r"0.06~\text{bar}"}
FASE = {"líq. sat.": "Líquido saturado", "líq. comp.": "Líquido comprimido", "vapor sobrec.": "Vapor sobrecalentado",
        "superheated_vapor": "Vapor sobrecalentado", "two_phase_mixture": "Mezcla", "mezcla": "Mezcla"}
COMO = {1: r"Tabla $P$--$T$ (dato)", 2: r"$s_2=s_1$, búsqueda $P$--$s$", 3: r"$s_3=s_1$, mezcla",
        4: r"$s_4=s_1$, mezcla", 5: r"$x=0$ a 0.06 bar", 6: r"$s_6=s_5$ (bomba 1)", 7: r"$x=0$ a 3 bar",
        8: r"$s_8=s_7$ (bomba 2)", 9: r"Tabla $P$--$T$ (dato)", 10: r"$x=0$ a 20 bar", 11: r"$h_{11}=h_{10}$ (purgador)"}

state_rows = "\n".join(
    f"{n} & ${PBAR[S[n]['P_bar']]}$ & {n_(T[n])} & {n_(S[n]['x'],4)} & {n_(h[n])} & {n_(s[n],4)} & "
    f"{FASE.get(S[n]['fase'], S[n]['fase'])} & {COMO[n]} \\\\" for n in sorted(S))
SATN = [("sat_c", r"0.06 bar"), ("sat_o", r"3 bar"), ("sat_cl", r"20 bar"), ("sat_hi", r"120 bar")]
sat_rows = "\n".join(f"{lab} & {sat[k]['T_C']:.3f} & {sat[k]['v_f']:.7f} & {sat[k]['h_f']:.2f} & {sat[k]['h_fg']:.1f} & {sat[k]['h_g']:.1f} & {sat[k]['s_f']:.5f} & {sat[k]['s_fg']:.4f} & {sat[k]['s_g']:.4f} \\\\" for k, lab in SATN)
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
ahi, bhi = (sat["sf_hi"], sat["Tsat_hi"]), (sat["sg_hi"], sat["Tsat_hi"])
cyc = [P[5], P[6], P[7], P[8], P[9], ahi, bhi, P[1], P[2], P[3], P[4], P[5]]
lab = {1: "above right", 2: "right", 3: "right", 4: "below right", 5: "below left", 6: "below right", 7: "left",
       8: "below right", 9: "left", 10: "above left", 11: "below right"}
marks = "\n".join(rf"\node[circle,fill=azul,inner sep=1.4pt,label={{{lab[n]}:\textbf{{{n}}}}}] at (axis cs:{P[n][0]:.4f},{P[n][1]:.3f}) {{}};" for n in sorted(P))
carnot = r["carnot"]
tex = rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage{{lmodern}}
\usepackage[spanish,es-nodecimaldot,es-noshorthands]{{babel}}
\usepackage[margin=2cm,top=2.2cm]{{geometry}}
\usepackage{{amsmath,amssymb,booktabs,array,longtable,multirow,xcolor,tikz,pgfplots,fancyhdr,enumitem,caption}}
\usepackage[most]{{tcolorbox}}
\usepackage{{graphicx}}
\usepackage[hidelinks]{{hyperref}}
\pgfplotsset{{compat=1.17}}
\definecolor{{azul}}{{RGB}}{{31,78,156}}
\definecolor{{rojo}}{{RGB}}{{192,57,43}}
\definecolor{{verde}}{{RGB}}{{11,93,30}}
\definecolor{{fondo}}{{RGB}}{{240,244,251}}
\captionsetup{{font=small,labelfont=bf}}
\pagestyle{{fancy}}\fancyhf{{}}
\lhead{{\small\color{{azul}}Problema 2 -- Rankine regenerativo (CAA cerrado + abierto)}}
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
{{\LARGE\bfseries Problema 2}}\\[2pt]
{{\large Ciclo Rankine ideal regenerativo}}\\[2pt]
{{\small Calentador cerrado (20 bar) y abierto (3 bar) \textbullet\ $\dot m_1=150$ kg/s \textbullet\ 120 bar, 480\,$^\circ$C \textbullet\ condensador 0.06 bar}}
\end{{tcolorbox}}

\begin{{tcolorbox}}[colback=fondo,colframe=fondo,arc=2pt]
\small\textbf{{Fuente de propiedades:}} base SQLite \texttt{{thermodynamic\_tables.sqlite}} (repositorio \emph{{Tablas.KchaParedes}}). Cálculo en Python.\\
\textbf{{Datos y supuestos (del enunciado):}} expansión isentrópica en tres etapas; bombas isentrópicas; 5, 7 y 10 líquido saturado; purgador $h_{{11}}=h_{{10}}$; estado 9: 120 bar y 210\,$^\circ$C. Fracciones referidas a $\dot m_1$.\\ \textbf{{Unidades de presión:}} 12 MPa = 120 bar; 2 MPa = 20 bar; 0.3 MPa = 3 bar; 6 kPa = 0.06 bar \;(1 bar = 100 kPa, por eso $v\,\Delta P$ lleva el factor 100).
\end{{tcolorbox}}


\section*{{Enunciado}}
\begin{{tcolorbox}}[colback=white,colframe=gray!40,arc=2pt,boxrule=0.5pt]
\small Los datos para un ciclo de potencia de vapor regenerativo que utiliza un calentador de agua de alimentación cerrado y uno abierto se muestran en la figura. El flujo de vapor que ingresa a la turbina de alta presión es de 150 kg/s a 12 MPa y 480\,$^\circ$C (estado 1) y se expande isentrópicamente en tres etapas hasta la presión del condensador, 6 kPa (estado 4). El líquido saturado que sale del condensador (estado 5) es bombeado isentrópicamente hasta el estado 6 y entra al calentador abierto. Entre la primera y la segunda etapa se extrae vapor a 2 MPa (estado 2) hacia el calentador cerrado; este flujo sale como líquido saturado a 2 MPa (estado 10), se estrangula hasta 0.3 MPa (estado 11) y entra al calentador abierto. Entre la segunda y la tercera etapa se extrae vapor a 0.3 MPa (estado 3) hacia el calentador abierto. El líquido saturado a 0.3 MPa que sale del calentador abierto (estado 7) se bombea isentrópicamente hasta el estado 8 y entra al calentador cerrado. El agua de alimentación sale del calentador cerrado a 12 MPa y 210\,$^\circ$C (estado 9) y entra al generador de vapor.
\begin{{enumerate}}[leftmargin=*,itemsep=0pt,topsep=3pt]
\item Llene la tabla de propiedades de los estados justificando cómo los halló.
\item Grafique el diagrama $T$--$s$.
\item Determine la potencia neta que se genera.
\item Determine el flujo másico de vapor hacia cada uno de los calentadores.
\item Determine las eficiencias térmicas del ciclo.
\end{{enumerate}}
\end{{tcolorbox}}

\begin{{minipage}}[c]{{0.52\textwidth}}\centering
\includegraphics[width=\linewidth]{{esquema.png}}\\[2pt]
{{\scriptsize Esquema de la planta (tomado del enunciado).}}
\end{{minipage}}\hfill
\begin{{minipage}}[c]{{0.45\textwidth}}\centering\small
\begin{{tabular}}{{c l}}
\toprule
\textbf{{Estado}} & \textbf{{Dato conocido}}\\ \midrule
1 & 120 bar, 480\,$^\circ$C, $\dot m_1=150$ kg/s\\
2 & 20 bar, $s_2=s_1$\\
3 & 3 bar, $s_3=s_1$\\
4 & 0.06 bar, $s_4=s_1$\\
5 & 0.06 bar, líquido saturado\\
6 & 3 bar, $s_6=s_5$\\
7 & 3 bar, líquido saturado\\
8 & 120 bar, $s_8=s_7$\\
9 & 120 bar, 210\,$^\circ$C\\
10 & 20 bar, líquido saturado\\
11 & 3 bar, $h_{{11}}=h_{{10}}$\\
\bottomrule
\end{{tabular}}
\end{{minipage}}

\section*{{Resumen de resultados}}
\begin{{center}}
\begin{{tabular}}{{lr}}
\toprule
\textbf{{Magnitud}} & \textbf{{Valor}}\\ \midrule
\textbf{{Potencia neta}} $\dot W_{{neto}}$ & $\mathbf{{{r['W_net_MW']:.2f}~MW}}$\\
Vapor al calentador cerrado, $\dot m_2$ \;($y_2={y2:.4f}$) & $\mathbf{{{r['m2']:.2f}~kg/s}}$\\
Vapor al calentador abierto, $\dot m_3$ \;($y_3={y3:.4f}$) & $\mathbf{{{r['m3']:.2f}~kg/s}}$\\
Vapor al condensador, $\dot m_4$ & ${r['m4']:.2f}$ kg/s\\ \midrule
$w_T$ \,/\, $w_B$ \,/\, $w_{{neto}}$ & ${r['wT']:.2f}$ / ${r['wB']:.2f}$ / ${r['wnet']:.2f}$ kJ/kg\\
$q_{{in}}$ \,/\, $q_{{out}}$ & ${r['qin']:.2f}$ / ${r['qout']:.2f}$ kJ/kg\\
$\dot W_T$ \,/\, $\dot W_B$ & ${r['W_T_MW']:.2f}$ / ${r['W_B_MW']:.2f}$ MW\\
$\dot Q_{{in}}$ \,/\, $\dot Q_{{out}}$ & ${r['Q_in_MW']:.2f}$ / ${r['Q_out_MW']:.2f}$ MW\\ \midrule
\textbf{{Eficiencia térmica}} $\eta$ & $\mathbf{{{r['eta']*100:.2f}\,\pct}}$\\
Referencia de Carnot ({sc['T_C']:.2f}\,$^\circ$C -- 480\,$^\circ$C) & ${carnot*100:.2f}\,\pct$\\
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


\subsection*{{Propiedades de saturación leídas de la base}}
{{\footnotesize\setlength{{\tabcolsep}}{{4pt}}
\begin{{center}}
\begin{{tabular}}{{c r r r r r r r r}}
\toprule
$P$ & $T_{{sat}}$ ($^\circ$C) & $v_f$ (m$^3$/kg) & $h_f$ & $h_{{fg}}$ & $h_g$ & $s_f$ & $s_{{fg}}$ & $s_g$\\ \midrule
{sat_rows}
\bottomrule
\end{{tabular}}
\end{{center}}}}
{{\scriptsize\color{{gray}} $h$ en kJ/kg, $s$ en kJ/(kg$\cdot$K). Todas son lecturas exactas de la tabla (sin interpolar); $v_f=1/\rho_f$.}}

\subsection*{{Justificación estado por estado}}
{paso("Estado 1 -- Entrada a la turbina", r"P_1=120~\text{bar},\quad T_1=480~^\circ\text{C}>T_{sat}", r"\text{lectura directa de la tabla de vapor sobrecalentado}", rf"h_1={h[1]:.2f}~\text{{kJ/kg}},\quad s_1={s[1]:.4f}~\text{{kJ/kg·K}}")}
{paso("Estado 2 -- Extracción a 20 bar", rf"s_2=s_1={s[1]:.4f}\ >\ s_g(20~\text{{bar}})={sat['sg_cl']:.4f}\ \Rightarrow\ \text{{vapor sobrecalentado}}", r"\text{interpolación } h(s)\text{ y } T(s)\text{ a 20 bar}", rf"h_2={h[2]:.2f}~\text{{kJ/kg}},\quad T_2={T[2]:.2f}~^\circ\text{{C}}")}
{paso("Estado 3 -- Extracción a 3 bar", rf"s_3=s_1<s_g(3~\text{{bar}})={sat['sg_op']:.4f}\Rightarrow x_3=\frac{{s_3-s_f}}{{s_{{fg}}}},\ h_3=h_f+x_3h_{{fg}}", rf"x_3=\frac{{{s[3]:.4f}-{so['s_f']:.5f}}}{{{so['s_fg']:.4f}}}={S[3]['x']:.4f},\qquad h_3={so['h_f']:.2f}+{S[3]['x']:.4f}\,({so['h_fg']:.1f})", rf"x_3={S[3]['x']:.4f},\quad h_3={h[3]:.2f}~\text{{kJ/kg}}")}
{paso("Estado 4 -- Salida al condensador", r"s_4=s_1,\quad x_4=\frac{s_4-s_f}{s_{fg}},\quad h_4=h_f+x_4h_{fg}", rf"x_4=\frac{{{s[4]:.4f}-{sc['s_f']:.5f}}}{{{sc['s_fg']:.4f}}}={S[4]['x']:.4f},\qquad h_4={sc['h_f']:.2f}+{S[4]['x']:.4f}\,({sc['h_fg']:.1f})", rf"x_4={S[4]['x']:.4f},\quad h_4={h[4]:.2f}~\text{{kJ/kg}}")}
{paso("Estado 5 -- Salida del condensador", r"P_5=0.06~\text{bar},\quad x_5=0", r"h_5=h_f,\quad s_5=s_f,\quad v_5=1/\rho_f", rf"h_5={h[5]:.2f}~\text{{kJ/kg}},\ s_5={s[5]:.4f}~\text{{kJ/kg·K}},\ v_5={sat['v5']:.7f}~\text{{m}}^3/\text{{kg}}")}
{paso("Estado 6 -- Bomba 1", r"h_6=h_5+v_5\,(P_6-P_5)\cdot 100,\qquad s_6=s_5", rf"h_6={h[5]:.2f}+{sat['v5']:.7f}\,(3-0.06)\times 100", rf"h_6={h[6]:.2f}~\text{{kJ/kg}},\quad T_6={T[6]:.2f}~^\circ\text{{C}}")}
{paso("Estado 7 -- Salida del calentador abierto", r"P_7=3~\text{bar},\quad x_7=0", r"h_7=h_f,\quad s_7=s_f,\quad v_7=1/\rho_f", rf"h_7={h[7]:.2f}~\text{{kJ/kg}},\ T_7={T[7]:.2f}~^\circ\text{{C}},\ v_7={sat['v7']:.7f}~\text{{m}}^3/\text{{kg}}")}
{paso("Estado 8 -- Bomba 2", r"h_8=h_7+v_7\,(P_8-P_7)\cdot 100,\qquad s_8=s_7", rf"h_8={h[7]:.2f}+{sat['v7']:.7f}\,(120-3)\times 100", rf"h_8={h[8]:.2f}~\text{{kJ/kg}},\quad T_8={T[8]:.2f}~^\circ\text{{C}}")}
{paso("Estado 9 -- Entrada al generador de vapor", r"P_9=120~\text{bar},\quad T_9=210~^\circ\text{C}<T_{sat}\Rightarrow\text{líquido comprimido}", r"\text{lectura directa de la tabla de líquido comprimido}", rf"h_9={h[9]:.2f}~\text{{kJ/kg}},\quad s_9={s[9]:.4f}~\text{{kJ/kg·K}}")}
{paso("Estado 10 -- Dren del calentador cerrado", r"P_{10}=20~\text{bar},\quad x_{10}=0", r"h_{10}=h_f,\quad s_{10}=s_f", rf"h_{{10}}={h[10]:.2f}~\text{{kJ/kg}},\quad T_{{10}}={T[10]:.2f}~^\circ\text{{C}}")}
{paso("Estado 11 -- Purgador", r"h_{11}=h_{10},\qquad x_{11}=\frac{h_{11}-h_f}{h_{fg}}\Big|_{3~\text{bar}}", rf"x_{{11}}=\frac{{{h[11]:.2f}-{so['h_f']:.2f}}}{{{so['h_fg']:.1f}}}", rf"h_{{11}}={h[11]:.2f}~\text{{kJ/kg}},\quad x_{{11}}={S[11]['x']:.4f}")}

\subsection*{{Interpolaciones lineales}}
\[
y = y_1 + \frac{{x-x_1}}{{x_2-x_1}}\,(y_2-y_1)
\qquad\text{{con }}A(x_1,y_1),\ B(x_2,y_2),\ P(x,y)
\]
{{\footnotesize
\begin{{longtable}}{{c c p{{3.2cm}} c c c}}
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
\begin{{axis}}[width=\textwidth,height=0.72\textwidth,xmin=0,xmax=9,ymin=0,ymax=520,
  xlabel={{$s$ [kJ/(kg$\cdot$K)]}},ylabel={{$T$ [$^\circ$C]}},grid=major,grid style={{gray!20}},
  legend style={{at={{(0.02,0.98)}},anchor=north west,font=\footnotesize}}]
\addplot[gray,thick,smooth] coordinates {{{coords(liq)} {coords(list(reversed(vap)))}}};
\addlegendentry{{Domo de saturación}}
\addplot[azul,very thick] coordinates {{{coords(cyc)}}};
\addlegendentry{{Ciclo}}
\addplot[rojo,dashed,thick] coordinates {{{coords([P[2], P[10]])}}};
\addlegendentry{{Extracciones}}
\addplot[rojo,dashed,thick,forget plot] coordinates {{{coords([P[3], P[7]])}}};
\addplot[rojo,dotted,thick,forget plot] coordinates {{{coords([P[10], P[11]])}}};
{marks}
\end{{axis}}
\end{{tikzpicture}}
\end{{center}}
{{\small\color{{gray}} Esquema no a escala exacta. Domo y estados desde la base. Los pares 5--6 y 7--8 casi se superponen: las bombas elevan la temperatura muy poco.}}

\begin{{center}}
\begin{{tabular}}{{c c r r}}
\toprule
E & $P$ & $T$ ($^\circ$C) & $s$ (kJ/kg$\cdot$K)\\ \midrule
{ts_rows}
\bottomrule
\end{{tabular}}
\end{{center}}

\newpage
\section*{{3. Potencia neta}}
{paso("Balance del calentador cerrado", r"y_2\,(h_2-h_{10}) = h_9-h_8 \quad\Rightarrow\quad y_2=\frac{h_9-h_8}{h_2-h_{10}}", rf"y_2=\frac{{{h[9]:.2f}-{h[8]:.2f}}}{{{h[2]:.2f}-{h[10]:.2f}}}", rf"y_2={y2:.5f}")}
{paso("Balance del calentador abierto", r"y_3h_3+y_2h_{11}+(1-y_2-y_3)h_6=h_7\ \Rightarrow\ y_3=\frac{h_7-h_6-y_2(h_{11}-h_6)}{h_3-h_6}", rf"y_3=\frac{{{h[7]:.2f}-{h[6]:.2f}-{y2:.5f}\,({h[11]:.2f}-{h[6]:.2f})}}{{{h[3]:.2f}-{h[6]:.2f}}}", rf"y_3={y3:.5f},\qquad 1-y_2-y_3={z:.5f}")}
{paso("Trabajo de turbina", r"w_T=(h_1-h_2)+(1-y_2)(h_2-h_3)+(1-y_2-y_3)(h_3-h_4)", rf"\begin{{aligned}}w_T&=({h[1]:.2f}-{h[2]:.2f})+{1-y2:.5f}\,({h[2]:.2f}-{h[3]:.2f})\\&\quad+{z:.5f}\,({h[3]:.2f}-{h[4]:.2f})\end{{aligned}}", rf"w_T={r['wT']:.2f}~\text{{kJ/kg}}")}
{paso("Trabajo de bombas", r"w_B=(1-y_2-y_3)(h_6-h_5)+(h_8-h_7)", rf"w_B={z:.5f}\,({h[6]:.2f}-{h[5]:.2f})+({h[8]:.2f}-{h[7]:.2f})", rf"w_B={r['wB']:.2f}~\text{{kJ/kg}}")}
{paso("Trabajo neto", r"w_{neto}=w_T-w_B", rf"w_{{neto}}={r['wT']:.2f}-{r['wB']:.2f}", rf"w_{{neto}}={r['wnet']:.2f}~\text{{kJ/kg}}")}
{paso("Potencia neta", r"\dot W_{neto}=\dot m_1\,w_{neto}", rf"\dot W_{{neto}}=150~\text{{kg/s}}\times{r['wnet']:.2f}~\text{{kJ/kg}}", rf"\dot W_{{neto}}={r['W_net_MW']*1000:.0f}~\text{{kW}}={r['W_net_MW']:.2f}~\text{{MW}}")}

\section*{{4. Flujo de vapor a cada calentador}}
{paso("Calentador cerrado (extracción a 20 bar)", r"\dot m_2=y_2\,\dot m_1", rf"\dot m_2={y2:.5f}\,(150)", rf"\dot m_2={r['m2']:.2f}~\text{{kg/s}}")}
{paso("Calentador abierto (extracción a 3 bar)", r"\dot m_3=y_3\,\dot m_1", rf"\dot m_3={y3:.5f}\,(150)", rf"\dot m_3={r['m3']:.2f}~\text{{kg/s}}")}

\section*{{5. Eficiencia térmica}}
{paso("Calor suministrado", r"q_{in}=h_1-h_9", rf"q_{{in}}={h[1]:.2f}-{h[9]:.2f}", rf"q_{{in}}={r['qin']:.2f}~\text{{kJ/kg}}\quad(\dot Q_{{in}}={r['Q_in_MW']:.2f}~\text{{MW}})")}
{paso("Calor rechazado", r"q_{out}=(1-y_2-y_3)(h_4-h_5)", rf"q_{{out}}={z:.5f}\,({h[4]:.2f}-{h[5]:.2f})", rf"q_{{out}}={r['qout']:.2f}~\text{{kJ/kg}}\quad(\dot Q_{{out}}={r['Q_out_MW']:.2f}~\text{{MW}})")}
{paso("Eficiencia térmica", r"\eta=\frac{w_{neto}}{q_{in}}\qquad\Big(\text{comprobación: }\eta=1-\frac{q_{out}}{q_{in}}\Big)", rf"\eta=\frac{{{r['wnet']:.2f}}}{{{r['qin']:.2f}}},\qquad 1-\frac{{{r['qout']:.2f}}}{{{r['qin']:.2f}}}", rf"\eta={r['eta']*100:.2f}\,\pct")}
{paso("Referencia de Carnot", r"\eta_C=1-\frac{T_L}{T_H}", rf"\eta_C=1-\frac{{{sc['T_C']:.2f}+273.15}}{{480+273.15}}", rf"\eta_C={carnot*100:.2f}\,\pct")}

{paso("Comprobación: balance global de energía", r"\dot Q_{in}=\dot W_{neto}+\dot Q_{out}", rf"{r['Q_in_MW']:.2f}~\text{{MW}}\ \approx\ {r['W_net_MW']:.2f}+{r['Q_out_MW']:.2f}={r['W_net_MW']+r['Q_out_MW']:.2f}~\text{{MW}}", r"\text{el balance cierra}")}

\section*{{Respuestas finales}}
\begin{{tcolorbox}}[colback=verde!6,colframe=verde,arc=3pt,boxrule=0.8pt]
\begin{{tabular}}{{p{{0.62\linewidth}} r}}
1. Tabla de estados & ver sección 1\\
2. Diagrama $T$--$s$ & ver sección 2\\
3. Potencia neta & $\mathbf{{\dot W_{{neto}}={r['W_net_MW']:.2f}~MW}}$\\
4. Vapor al calentador cerrado (20 bar) & $\mathbf{{\dot m_2={r['m2']:.2f}~kg/s}}$\\
\phantom{{4.}} Vapor al calentador abierto (3 bar) & $\mathbf{{\dot m_3={r['m3']:.2f}~kg/s}}$\\
5. Eficiencia térmica del ciclo & $\mathbf{{\eta={r['eta']*100:.2f}\,\pct}}$\\
\phantom{{5.}} Referencia de Carnot (mismas $T$ extremas) & $\eta_C={carnot*100:.2f}\,\pct$\\
\end{{tabular}}
\end{{tcolorbox}}

\end{{document}}
"""
(D / "solucion_problema2.tex").write_text(tex, encoding="utf-8")
print("ok")
