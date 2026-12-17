import sys, os, json, re, time, datetime, urllib.request, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonas_aemet import prov
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '.'
UA = {'User-Agent': 'Mozilla/5.0'}
def get(u, t=120):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r: return r.read()
        except Exception as e:
            if k == 3: raise
            time.sleep(15 * (k + 1))
def guardar(n, d):
    f = os.path.join(OUT, n + '.json'); json.dump(d, open(f + '.tmp', 'w'), ensure_ascii=False, separators=(',', ':')); os.replace(f + '.tmp', f)

NS = {'sit': 'http://levelC/schema/3/situation', 'loc': 'http://levelC/schema/3/locationReferencing',
      'com': 'http://levelC/schema/3/common', 'lse': 'http://levelC/schema/3/locationReferencingSpanishExtension'}
XSI = '{http://www.w3.org/2001/XMLSchema-instance}type'
TIPO = {'MaintenanceWorks': 'obras', 'RoadOrCarriagewayOrLaneManagement': 'restricción', 'AbnormalTraffic': 'retención',
        'GeneralObstruction': 'obstáculo', 'VehicleObstruction': 'vehículo detenido', 'PoorEnvironmentConditions': 'meteorología',
        'NonWeatherRelatedRoadConditions': 'estado de la vía', 'SpeedManagement': 'limitación de velocidad',
        'GeneralInstructionOrMessageToRoadUsers': 'aviso', 'GenericSituationRecord': 'incidencia', 'Accident': 'accidente',
        'WeatherRelatedRoadConditions': 'meteorología'}
def incidencias():
    root = ET.fromstring(get('https://nap.dgt.es/datex2/v3/dgt/SituationPublication/datex2_v37.xml'))
    pub = root.findtext('.//com:publicationTime', namespaces=NS); L = []
    for sr in root.iter('{%s}situationRecord' % NS['sit']):
        t = sr.get(XSI, '').split(':')[-1]
        if sr.findtext('.//com:validityStatus', namespaces=NS) not in (None, 'active'): continue
        pts = []
        for pc in sr.iter('{%s}pointCoordinates' % NS['loc']):
            try: pts.append((round(float(pc.findtext('loc:latitude', namespaces=NS)), 5), round(float(pc.findtext('loc:longitude', namespaces=NS)), 5)))
            except Exception: pass
        if not pts: continue
        kms = [float(k.text) for k in sr.iter('{%s}kilometerPoint' % NS['lse']) if k.text]
        det = ''
        for e in sr:
            tag = e.tag.split('}')[1]
            if tag.endswith('Type') and tag != 'causeType' and e.text and not len(e): det = e.text
        L.append({'t': TIPO.get(t, t), 'c': sr.findtext('.//sit:causeType', namespaces=NS) or '', 'd': det,
                  's': sr.findtext('sit:severity', namespaces=NS) or '', 'r': sr.findtext('.//loc:roadName', namespaces=NS) or '',
                  'k': [min(kms), max(kms)] if kms else None, 'p': pts[:2], 'm': sr.findtext('.//lse:municipality', namespaces=NS) or '',
                  'pr': sr.findtext('.//lse:province', namespaces=NS) or '', 'i': (sr.findtext('.//com:overallStartTime', namespaces=NS) or '')[:16]})
    if len(L) < 50: raise RuntimeError(f'Muy pocas incidencias ({len(L)}): respuesta anómala de la DGT')
    guardar('incidencias', {'pub': pub, 'n': len(L), 'inc': L}); print('incidencias', len(L))

EV = {'rain': 'lluvia', 'thunderstorm': 'tormentas', 'coastalevent': 'fenómenos costeros', 'fog': 'niebla', 'snow': 'nieve', 'wind': 'viento',
      'low-temperature': 'temperaturas mínimas', 'high-temperature': 'temperaturas máximas', 'snow-ice': 'nieve y hielo', 'ice': 'hielo',
      'dust': 'polvo en suspensión', 'avalanches': 'aludes', 'forest-fire': 'incendios', 'rain-flood': 'lluvias e inundaciones'}
PT_DIST = ['Aveiro', 'Beja', 'Braga', 'Bragança', 'Castelo Branco', 'Coimbra', 'Évora', 'Faro', 'Guarda', 'Leiria', 'Lisboa',
           'Portalegre', 'Porto', 'Santarém', 'Setúbal', 'Viana do Castelo', 'Vila Real', 'Viseu']
def prov_pt(z):
    return 53 + PT_DIST.index(z) if z in PT_DIST else None
def avisos():
    A = '{http://www.w3.org/2005/Atom}'; C = '{urn:oasis:names:tc:emergency:cap:1.2}'
    L = []; now = datetime.datetime.now(datetime.timezone.utc)
    for pais, fp in (('spain', prov), ('portugal', prov_pt)):
      try:
        root = ET.fromstring(get('https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-' + pais))
      except Exception as ex:
        if pais == 'spain': raise
        print('ERROR avisos portugal', ex); continue
      for e in root.iter(A + 'entry'):
        g = lambda k: e.findtext(C + k) or ''
        try:
            if datetime.datetime.fromisoformat(g('expires')) < now: continue
        except Exception: pass
        col = (re.match(r'(\w+)', e.findtext(A + 'title') or g('event') or '') or [None, ''])[1].lower()
        if col not in ('yellow', 'orange', 'red'): continue
        ev = g('event')
        ev = re.sub(r'^(Yellow|Orange|Red) ', '', ev); ev = re.sub(r'^(Moderate|Severe|Extreme) ', '', ev); ev = re.sub(r' [Ww]arning$', '', ev)
        k = ev.lower().replace(' event', '').replace(' ', '-').replace('coastal', 'coastalevent')
        L.append({'z': g('areaDesc') + (' (Portugal)' if pais == 'portugal' else ''), 'p': fp(g('areaDesc')), 'n': {'yellow': 'amarillo', 'orange': 'naranja', 'red': 'rojo'}[col],
                  'e': EV.get(k, EV.get(ev.lower(), ev)), 'on': g('onset'), 'ex': g('expires'), 'f': 'IPMA' if pais == 'portugal' else 'AEMET'})
    act = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime('%Y-%m-%dT%H:%M')
    guardar('avisos', {'act': act, 'av': L}); print('avisos', len(L))

B62 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def ch(n): return B62[max(0, min(61, round(n)))]
def wc(c): return 5 if c >= 95 else 4 if (71 <= c <= 77 or 85 <= c <= 86) else 3 if c >= 51 else 2 if 45 <= c <= 48 else 1 if c >= 2 else 0
def meteo():
    M = json.load(open(os.path.join(OUT, 'meteo.json'))); G = M['g']; t0 = None
    V = 'temperature_2m,precipitation,snowfall,wind_gusts_10m,visibility,weather_code'
    for i in range(0, len(G), 13):
        lote = G[i:i + 13]
        u = ('https://api.open-meteo.com/v1/forecast?latitude=' + ','.join(str(g[0]) for g in lote) + '&longitude=' + ','.join(str(g[1]) for g in lote)
             + f'&hourly={V}&forecast_days=14&timezone=Europe%2FMadrid')
        J = json.loads(get(u)); J = J if isinstance(J, list) else [J]
        for g, j in zip(lote, J):
            H = j['hourly']; t0 = H['time'][0]; s = ''
            for x in range(0, len(H['time']), 6):
                sl = lambda k: [v or 0 for v in H[k][x:x + 6]]
                vis = [v if v is not None else 99999 for v in H['visibility'][x:x + 6]]
                s += ch(sum(sl('precipitation')) * 2) + ch(sum(sl('snowfall')) * 2) + ch(max(sl('wind_gusts_10m')) / 3) + ch(min(min(vis) / 1000, 30)) \
                     + ch(min(sl('temperature_2m')) + 15) + ch(max(sl('temperature_2m')) + 15) + ch(wc(max(sl('weather_code'))))
            g[2] = s
        time.sleep(1)
    M['t0'] = t0; M['g'] = G; guardar('meteo', M); print('meteo', len(G), t0)

err = []
tareas = [incidencias, avisos] + ([meteo] if '--meteo' in sys.argv else [])
for f in tareas:
    try: f()
    except Exception as e: err.append(f'{f.__name__}: {e}'); print('ERROR', f.__name__, e)
if err: sys.exit('Fallos: ' + ' | '.join(err))
