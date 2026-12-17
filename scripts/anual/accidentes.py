"""Procesa los microdatos DGT de accidentes con víctimas -> tramos.json y factores.json"""
import pandas as pd, json, sys, glob, numpy as np
src=sys.argv[1] if len(sys.argv)>1 else 'dl/dgt'; out=sys.argv[2] if len(sys.argv)>2 else 'sig'
fs=sorted(glob.glob(f'{src}/acc*.pkl'))
df=pd.concat([pd.read_pickle(f) for f in fs],ignore_index=True)
anios=sorted(df.ANYO.unique().tolist()); NY=len(anios)
i=df[(df.ZONA_AGRUPADA==1)&df.KM.notna()&(df.CARRETERA!='No inventariada')].copy()
i['CARRETERA']=i.CARRETERA.astype(str).str.strip().str.upper().str.replace(' ','',regex=False)
i['k']=np.floor(i.KM.astype(float)).astype(int)
i['g']=i.TOTAL_MU30DF+i.TOTAL_HG30DF
i['noche']=i.CONDICION_ILUMINACION.isin([4,5,6]).astype(int)
i['moj']=i.CONDICION_FIRME.isin([3,4,5,6]).astype(int)
i['nie']=i.CONDICION_NIEBLA.isin([1,2]).astype(int)
TA={1:'frontal',2:'frontolateral',3:'lateral',4:'alcance',5:'múltiple',6:'colisión con obstáculo',7:'atropello',8:'atropello de animal',9:'vuelco',10:'caída',11:'salida de vía',12:'salida de vía',13:'salida de vía',14:'salida de vía',15:'salida de vía',16:'salida de vía',17:'salida de vía',18:'salida de vía',19:'salida de vía',20:'otro'}
i['ta']=i.TIPO_ACCIDENTE.map(TA).fillna('otro')
# tramos de 1 km: [km, accidentes, fallecidos, heridos hosp., noche, mojado, niebla, tipo principal]
T={}
for (c,k),g in i.groupby(['CARRETERA','k']):
    T.setdefault(c,[]).append([int(k),len(g),int(g.TOTAL_MU30DF.sum()),int(g.TOTAL_HG30DF.sum()),int(g.noche.sum()),int(g.moj.sum()),int(g.nie.sum()),g.ta.mode().iat[0]])
# resumen por carretera
R={}
for c,g in i.groupby('CARRETERA'):
    R[c]={'n':len(g),'mu':int(g.TOTAL_MU30DF.sum()),'hg':int(g.TOTAL_HG30DF.sum()),'tit':int(g.TITULARIDAD_VIA.mode().iat[0]),'tv':int(g.TIPO_VIA.mode().iat[0]),'prov':sorted(set(int(x) for x in g.COD_PROVINCIA.unique()))}
# factores temporales: gravedad relativa (fallecidos+hospitalizados por accidente) y reparto de accidentes
base=i.g.mean()
def tab(col,rng): 
    o=[]
    for v in rng:
        g=i[i[col]==v]; o.append({'v':int(v),'n':int(len(g)),'grav':round(float(g.g.mean()/base),3) if len(g) else 1})
    return o
F={'anios':[int(a) for a in anios],'nacc':int(len(i)),'base_grav':round(float(base),4),
   'hora':tab('HORA',range(24)),'dia':tab('DIA_SEMANA',range(1,8)),'mes':tab('MES',range(1,13)),
   'firme':{k:{'n':int((i.CONDICION_FIRME.isin(v)).sum()),'grav':round(float(i[i.CONDICION_FIRME.isin(v)].g.mean()/base),3)} for k,v in {'seco':[1],'mojado':[3,4],'hielo_nieve':[5,6]}.items()},
   'luz':{k:{'n':int((i.CONDICION_ILUMINACION.isin(v)).sum()),'grav':round(float(i[i.CONDICION_ILUMINACION.isin(v)].g.mean()/base),3)} for k,v in {'dia':[1],'crepusculo':[2,3],'noche_alumbrado':[4],'noche_sin_luz':[5,6]}.items()},
   'niebla':{'n':int(i.nie.sum()),'grav':round(float(i[i.nie==1].g.mean()/base),3)},
   'tipo':i.ta.value_counts().to_dict()}
json.dump({'anios':F['anios'],'t':T},open(f'{out}/tramos.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(R,open(f'{out}/carreteras.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(F,open(f'{out}/factores.json','w'),ensure_ascii=False,separators=(',',':'))
print(NY,len(i),len(T),sum(len(v) for v in T.values()))
