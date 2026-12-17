"""Red de carreteras completa del IGN (RT, CNIG) -> red.json: cadenas simplificadas con PK, para rutas y siniestralidad.
Uso: python red_ign.py <carpeta RT_VIARIA_CARRETERA> <salida>"""
import sys, json, math, collections, numpy as np, pyogrio, shapely
src,out=sys.argv[1],sys.argv[2]
cols=['id_tramo','tipo_tramd','estadofisd','clased','tipo_viald','nombre','ordend','accesod']
meta,fid,geom,fields=pyogrio.raw.read(f'{src}/rt_tramo_vial.shp',columns=cols,read_geometry=True)
F={n:f for n,f in zip(meta['fields'],fields)}
N=len(geom);print('tramos',N,flush=True)
def clase(c,o,a):
    c=str(c);o=str(o)
    if 'peaje' in c or str(a) in('Peaje','2.0'): return 0
    if 'autov' in c.lower() or 'Autopista' in c: return 1
    if 'multicarril' in c: return 2
    if o in('Principal','Primer orden'): return 3
    if o=='Segundo orden': return 4
    return 5
seen={};keep=[]
for i in range(N):
    est=str(F['estadofisd'][i]);tv=str(F['tipo_viald'][i])
    if est not in('En servicio','1.0'): continue
    if tv not in('Carretera','Itinerario Europeo','CTRA'): continue
    nm=str(F['nombre'][i]).strip().upper().replace(' ','')
    tid=F['id_tramo'][i]
    if nm in('DESCONOCIDO','NAN',''): nm=''
    od=str(F['ordend'][i]);tt=str(F['tipo_tramd'][i])
    if od in('No catalogada','Desconocido') or not nm: continue
    if tt.startswith('Vía de servicio'): continue
    if tid in seen:  # mismo tramo con dos viales (p. ej. A-4 y E-5): preferir el que no es E-
        j=seen[tid]
        if keep[j][1].startswith('E-') and nm and not nm.startswith('E-'): keep[j]=(i,nm,keep[j][2],keep[j][3])
        continue
    seen[tid]=len(keep);keep.append((i,nm,clase(F['clased'][i],F['ordend'][i],F['accesod'][i]),tt))
print('validos',len(keep),flush=True)
G=shapely.from_wkb(geom[[k[0] for k in keep]])
# nodos por extremos
def key(x,y): return (round(x*1e5),round(y*1e5))
# rotondas: cada rotonda se reduce a un nodo
par={}
def fnd(x):
    while par.get(x,x)!=x:
        par[x]=par.get(par[x],par[x]);x=par[x]
    return x
for (i,nm,k,tt),g in zip(keep,G):
    if tt in('Rotonda','Nudo') and g is not None:
        c=shapely.get_coordinates(g)
        if tt=='Nudo' and shapely.length(g)>0.0025: continue
        a,b=fnd(key(*c[0])),fnd(key(*c[-1]))
        if a!=b: par[a]=b
segs=[];deg=collections.Counter()
for (i,nm,k,tt),g in zip(keep,G):
    if tt=='Rotonda' or (tt=='Nudo' and g is not None and shapely.length(g)<=0.0025): continue
    if g is None: continue
    if g.geom_type=='MultiLineString': parts=list(g.geoms)
    else: parts=[g]
    for p in parts:
        c=np.asarray(p.coords)[:,:2]
        if len(c)<2: continue
        a,b=fnd(key(*c[0])),fnd(key(*c[-1]))
        if a==b: continue
        if tt=='Nudo': c=c[[0,-1]]
        deg[a]+=1;deg[b]+=1;segs.append([a,b,nm,k,c])
print('segmentos',len(segs),flush=True)
# encadenar por nodos de grado 2 con mismo nombre y clase
adj=collections.defaultdict(list)
for si,s in enumerate(segs): adj[s[0]].append(si);adj[s[1]].append(si)
used=bytearray(len(segs));chains=[]
def stop(n,nm,k):
    L=adj[n]
    if len(L)!=2: return True
    s1,s2=segs[L[0]],segs[L[1]]
    return not(s1[2]==s2[2]==nm and s1[3]==s2[3]==k)
for si,s in enumerate(segs):
    if used[si]: continue
    used[si]=1;nm,k=s[2],s[3];pts=[s[4]];a,b=s[0],s[1]
    # extender hacia b
    cur=b
    while not stop(cur,nm,k):
        nx=[x for x in adj[cur] if not used[x]]
        if not nx: break
        x=nx[0];used[x]=1;t=segs[x];c=t[4]
        if t[0]==cur: pts.append(c);cur=t[1]
        else: pts.append(c[::-1]);cur=t[0]
    end=cur;cur=a;pre=[]
    while not stop(cur,nm,k):
        nx=[x for x in adj[cur] if not used[x]]
        if not nx: break
        x=nx[0];used[x]=1;t=segs[x];c=t[4]
        if t[1]==cur: pre.append(c);cur=t[0]
        else: pre.append(c[::-1]);cur=t[1]
    start=cur
    P=[c for c in pre[::-1]]+pts
    coords=np.vstack([P[0]]+[c[1:] for c in P[1:]])
    chains.append([start,end,nm,k,coords])
print('cadenas',len(chains),flush=True)
# PK del IGN
m2,_,g2,f2=pyogrio.raw.read(f'{src}/rt_ppkk_p.shp',columns=['nombre','numero'],read_geometry=True)
PKn=[str(x).strip().upper().replace(' ','') for x in f2[0]];PKv=f2[1];PKg=shapely.from_wkb(g2)
pkidx=collections.defaultdict(list)
for nm,v,g in zip(PKn,PKv,PKg):
    if g is None or v is None: continue
    try: v=float(v)
    except: continue
    pkidx[(nm,round(g.x*50),round(g.y*50))].append((g.x,g.y,v))
pkpts=collections.defaultdict(list)
for (nm,_,_),L in pkidx.items(): pkpts[nm].extend(L)
def pk_at(nm,x,y):
    best=None;bd=1e9;cx,cy=round(x*50),round(y*50)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for px,py,v in pkidx.get((nm,cx+dx,cy+dy),()):
                d=(px-x)**2+((py-y))**2
                if d<bd: bd=d;best=(v,px,py)
    if best is None or bd>(0.012)**2: return None
    v,px,py=best
    return v
# simplificar y asignar PK (interpolando entre vértices con PK conocido)
SP=0.6;R=[];total=0;C=collections.defaultdict(list)
def hav(a,b):
    dl=math.radians(b[1]-a[1]);dn=math.radians(b[0]-a[0]);x=math.sin(dl/2)**2+math.cos(math.radians(a[1]))*math.cos(math.radians(b[1]))*math.sin(dn/2)**2;return 12742*math.asin(math.sqrt(x))
for ci,(a,b,nm,k,c) in enumerate(chains):
    keepi=[0];acc=0;cum=[0.0]
    for i in range(1,len(c)):
        d=hav(c[i-1],c[i]);acc+=d;cum.append(cum[-1]+d)
        if acc>=SP or i==len(c)-1: keepi.append(i);acc=0
    total+=cum[-1]
    pts=[[round(c[i][1],5),round(c[i][0],5),None] for i in keepi]
    if nm and not nm.startswith('E-'):
        pk=[pk_at(nm,c[i][0],c[i][1]) for i in keepi];
        # rellenar huecos interpolando por distancia
        known=[(cum[keepi[j]],pk[j]) for j in range(len(keepi)) if pk[j] is not None]
        if len(known)>=2:
            ds=[x[0] for x in known];vs=[x[1] for x in known]
            for j in range(len(keepi)):
                if pk[j] is None:
                    t=cum[keepi[j]]
                    if ds[0]<=t<=ds[-1]: pk[j]=float(np.interp(t,ds,vs))
        for j in range(len(keepi)):
            if pk[j] is not None: pts[j][2]=round(pk[j],2)
    R.append({'c':nm,'k':k,'s':pts});C[a].append((ci,0));C[b].append((ci,len(pts)-1))
cx=[]
for n,L in C.items():
    for j in range(1,len(L)): cx.append([L[0][0],L[0][1],L[j][0],L[j][1]])
json.dump({'fuente':'Instituto Geográfico Nacional · Redes de Transporte (IGR-RT) 2026, CC BY 4.0','r':R,'cx':cx},open(f'{out}/red.json','w'),separators=(',',':'))
print('km',round(total),'cadenas',len(R),'vertices',sum(len(r['s']) for r in R),'conectores',len(cx),'con pk',sum(1 for r in R for p in r['s'] if p[2] is not None),flush=True)
