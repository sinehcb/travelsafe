"""red.json (cadenas) -> red.json compacto: nombres indexados y coordenadas enteras (1e-4 grados) en diferencias; densidades de referencia por clase"""
import json,sys,math,collections
src,out,tram,fac=sys.argv[1:5]
R=json.load(open(src));T=json.load(open(tram));F=json.load(open(fac))
names=sorted({r['c'] for r in R['r']});ix={n:i for i,n in enumerate(names)}
rows=[]
def hav(a,b):
    dl=math.radians(b[0]-a[0]);dn=math.radians(b[1]-a[1]);x=math.sin(dl/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(dn/2)**2;return 12742*math.asin(math.sqrt(x))
L=[0]*6
for r in R['r']:
    s=r['s'];la=[round(p[0]*1e4) for p in s];lo=[round(p[1]*1e4) for p in s]
    d=[la[0],lo[0]]
    for i in range(1,len(s)): d+= [la[i]-la[i-1],lo[i]-lo[i-1]]
    pk=[(round(p[2]*10) if p[2] is not None else -1) for p in s]
    rows.append([ix[r['c']],r['k'],d,pk if any(x>=0 for x in pk) else 0])
    L[r['k']]+=sum(hav(s[i-1],s[i]) for i in range(1,len(s)))
# accidentes en carreteras presentes en la red
cls={}
for r in R['r']: cls.setdefault(r['c'],collections.Counter())[r['k']]+=len(r['s'])
NY=len(T['anios']);N=[0]*6;G=[0]*6;out_t={}
for c,v in T['t'].items():
    if c not in cls: continue
    out_t[c]=v;k=cls[c].most_common(1)[0][0]
    for x in v: N[k]+=x[1];G[k]+=x[2]+x[3]
tot=sum(sum(x[1] for x in v) for v in T['t'].values())
F['ref']={'clase':['Autopista de peaje','Autopista libre / autovía','Multicarril','Convencional principal','Convencional 2º orden','Convencional 3er orden'],'km':[round(x) for x in L],'acc_km_anio':[round(N[k]/max(L[k],1)/NY,4) for k in range(6)],'grav':[round(G[k]/max(N[k],1),4) for k in range(6)],'n':N}
F['cobertura']=round(sum(N)/tot,3)
json.dump({'fuente':R['fuente'],'nombres':names,'r':rows,'cx':R['cx']},open(f'{out}/red.json','w'),separators=(',',':'))
json.dump({'anios':T['anios'],'t':out_t},open(f'{out}/tramos.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(F,open(f'{out}/factores.json','w'),ensure_ascii=False,separators=(',',':'))
print(F['ref'],F['cobertura'])
