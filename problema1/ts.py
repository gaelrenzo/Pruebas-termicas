import json,sys
d=json.load(open(sys.argv[1])); S={int(k):v for k,v in d["states"].items()}; sat=d["sat"]
W,H,ml,mr,mt,mb=900,620,70,30,30,60
smin,smax,Tmin,Tmax=0,9,0,560
X=lambda s: ml+(s-smin)/(smax-smin)*(W-ml-mr)
Y=lambda T: H-mb-(T-Tmin)/(Tmax-Tmin)*(H-mt-mb)
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Arial" font-size="13"><rect width="100%" height="100%" fill="white"/>']
for s in range(0,10): o.append(f'<line x1="{X(s)}" y1="{Y(0)}" x2="{X(s)}" y2="{Y(Tmax)}" stroke="#eee"/><text x="{X(s)}" y="{Y(0)+18}" text-anchor="middle">{s}</text>')
for T in range(0,561,100): o.append(f'<line x1="{X(0)}" y1="{Y(T)}" x2="{X(smax)}" y2="{Y(T)}" stroke="#eee"/><text x="{X(0)-8}" y="{Y(T)+4}" text-anchor="end">{T}</text>')
o.append(f'<text x="{W/2}" y="{H-15}" text-anchor="middle">s [kJ/(kg·K)]</text><text x="18" y="{H/2}" transform="rotate(-90 18 {H/2})" text-anchor="middle">T [°C]</text>')
dome=d["dome"]
pts=[(r[1],r[0]) for r in dome]+[(r[2],r[0]) for r in reversed(dome)]
o.append('<polyline fill="none" stroke="#888" stroke-width="1.5" points="'+" ".join(f"{X(s):.1f},{Y(T):.1f}" for s,T in pts)+'"/>')
T2,T4=S[1]["T_C"],S[3]["T_C"]
P={n:(S[n]["s"],S[n]["T_C"]) for n in S if S[n]["T_C"] is not None}
P[2]=(S[2]["s"],T2); P[4]=(S[4]["s"],T4)
a=(sat["sf_75"],sat["Tsat_75"]); b=(sat["sg_75"],sat["Tsat_75"])
def line(seq,col="#1f4e9c",w=2.2,dash=""):
    o.append(f'<polyline fill="none" stroke="{col}" stroke-width="{w}" {dash} points="'+" ".join(f"{X(s):.1f},{Y(T):.1f}" for s,T in seq)+'"/>')
line([P[1],P[2],P[3],P[4],P[5],a,b,P[6],P[7],P[8],P[9],P[10],P[1]])
line([P[7],P[11]],"#c0392b",1.5,'stroke-dasharray="6 4"'); line([P[11],P[12]],"#c0392b",1.5,'stroke-dasharray="2 3"'); line([P[9],P[3]],"#c0392b",1.5,'stroke-dasharray="6 4"')
off={1:(-22,14),2:(10,14),3:(-24,0),4:(10,-6),5:(-24,-4),6:(8,-6),7:(8,14),8:(8,-6),9:(8,4),10:(8,14),11:(10,-8),12:(6,16)}
for n,(s,T) in P.items():
    dx,dy=off[n]; o.append(f'<circle cx="{X(s):.1f}" cy="{Y(T):.1f}" r="4" fill="#1f4e9c"/><text x="{X(s)+dx:.1f}" y="{Y(T)+dy:.1f}" font-weight="bold">{n}</text>')
o.append(f'<text x="{ml+10}" y="{mt+15}" font-weight="bold">Diagrama T-s - Rankine ideal regenerativo con recalentamiento (esquema, no a escala exacta)</text>')
o.append(f'<text x="{ml+10}" y="{mt+33}" fill="#555" font-size="11">Domo y estados desde la base SQLite. T2≈T1 y T4≈T3 (bomba: ΔT despreciable, no calculado). Rojo: extracciones 7→11→12 y 9→3.</text>')
o.append('</svg>'); open(sys.argv[2],"w").write("\n".join(o))
