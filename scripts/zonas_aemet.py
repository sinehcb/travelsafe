# Zona de aviso de AEMET (nombre) -> índice de provincia (código INE - 1) por palabras clave
import unicodedata
def n(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
K={0:['alava','araba'],1:['albacete','alcaraz','hellin'],2:['alicante','alacant','litoral norte de alicante','litoral sur de alicante'],3:['almeria','poniente y almeria','levante almeriense','valle del almanzora'],4:['avila','gredos'],5:['badajoz','vegas del guadiana','barros y serena'],
6:['mallorca','menorca','ibiza','formentera','tramuntana','balears'],7:['barcelona','prelitoral de barcelona','depresion central de barcelona','pirineo de barcelona','prepirineo de barcelona'],8:['burgos','condado de trevino','ribera del duero de burgos'],9:['caceres','sierra de gata','las villuercas','tajo y alagon','meseta caceren'],
10:['cadiz','gaditan','grazalema','estrecho'],11:['castellon','castello'],12:['ciudad real','campo de calatrava','la mancha de ciudad real','montes del norte','valle del guadiana'],13:['cordoba','campina cordobesa','subbetica','pedroches'],14:['a coruna','coruna'],15:['cuenca','serrania de cuenca','alcarria de cuenca'],
16:['girona','ampurdan','emporda'],17:['granada','nevada y alpujarras','cuenca del genil','baza','guadix'],18:['guadalajara','alcarria de guadalajara','parameras de molina'],19:['gipuzkoa'],20:['huelva','andevalo','aracena','condado'],21:['huesca','oscense','pirineo oscense','ribagorza'],
22:['jaen','cazorla','segura','morena y condado','campina jiennense'],23:['leon','bierzo','cordillera cantabrica de leon'],24:['lleida','pirineo de lleida','depresion central de lleida','prepirineo de lleida','arán','aran'],25:['rioja'],26:['lugo','a marina','a mariña','montana de lugo','miño de lugo','mino de lugo'],
27:['madrid','sierra de madrid','metropolitana y henares','sur, vegas y oeste'],28:['malaga','sol y guadalhorce','ronda','axarquia','antequera'],29:['murcia','altiplano de murcia','noroeste de murcia','vega del segura','campo de cartagena','valle del guadalentin'],30:['navarra','pirineo navarro','ribera del ebro de navarra','vertiente cantabrica de navarra','centro de navarra'],
31:['ourense','sanabria'] ,32:['asturias','cordillera y picos de europa','litoral occidental','litoral oriental','suroccidental asturiana','central de asturias'],33:['palencia'],34:['gran canaria','lanzarote','fuerteventura','las palmas'],35:['pontevedra','rias baixas','miño de pontevedra'],36:['salamanca','sierra de bejar'],
37:['tenerife','la palma','la gomera','el hierro'],38:['cantabria','liebana','litoral cantabro','centro y valle de villaverde','sur de cantabria'],39:['segovia'],40:['sevilla','campina sevillana'],41:['soria'],42:['tarragona','litoral sur de tarragona','litoral norte de tarragona','ribera del ebro de tarragona'],43:['teruel','gudar','maestrazgo','albarracin','bajo aragon de teruel'],
44:['toledo','montes de toledo','sierra de san vicente','la mancha toledana'],45:['valencia','valencia','litoral sur de valencia','litoral norte de valencia','interior norte de valencia','interior sur de valencia'],46:['valladolid'],47:['bizkaia'],48:['zamora'],49:['zaragoza','moncayo','iberica zaragozana','ribera del ebro de zaragoza','cinco villas','sur de zaragoza'],50:['ceuta'],51:['melilla']}
# 'sanabria' es de Zamora
K[48].append('sanabria');K[31].remove('sanabria')
ORD=sorted(((len(w),w,p) for p,ws in K.items() for w in ws),reverse=True)
def prov(z):
    s=n(z)
    for _,w,p in ORD:
        if n(w) in s: return p
    return None
