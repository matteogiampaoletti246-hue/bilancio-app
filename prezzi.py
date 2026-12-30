# Prezzi LSX (la fonte di Getquin), con Yahoo/Xetra come riserva.
# g: ultimo prezzo di ogni giorno · i: un punto ogni 10 minuti nell'ultima seduta, ogni ora nei 40 giorni prima
import json,urllib.request,datetime,time,zoneinfo
LSX={'EUNL.DE':44039,'IS3N.DE':49598,'IS3S.DE':154155}
# stessi ETF, in euro, su Amsterdam e Milano: servono nei giorni in cui la borsa tedesca chiude prima o non apre
ALTRE={'EUNL.DE':['IWDA.AS','SWDA.MI'],'IS3N.DE':['EMIM.AS','EIMI.MI'],'IS3S.DE':['IWVL.AS','IWVL.MI']}
def apri(u):return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))
giorno=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).date().isoformat()
def yahoo(sym,r,i):
    d=apri(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={r}&interval={i}')['chart']['result'][0]
    return d['meta'],[(t,v) for t,v in zip(d['timestamp'],d['indicators']['quote'][0]['close']) if v]
def lsx(i):
    s=apri(f'https://www.ls-tc.de/_rpc/json/instrument/chart/dataForInstrument?container=chart1&instrumentId={i}&marketId=1&quotetype=mid&series=intraday,history&type=&localeId=2')['series']
    f=lambda k:[(x[0]//1000,x[1]) for x in (s.get(k) or {}).get('data',[]) if x[1]]
    return [(vera(t),v) for t,v in f('intraday')],f('history')
# LSX scrive l'ora tedesca come se fosse UTC
def vera(t):return int(datetime.datetime.fromtimestamp(t,datetime.timezone.utc).replace(tzinfo=zoneinfo.ZoneInfo('Europe/Berlin')).timestamp())
def ogni(p,passo):
    # prezzo a ogni scadenza esatta (l'ultimo noto in quel momento), più il primo e l'ultimo della seduta
    out={p[0][0]:p[0][1],p[-1][0]:p[-1][1]};j=0
    for t in range((p[0][0]//passo+1)*passo,p[-1][0]+1,passo):
        while j+1<len(p) and p[j+1][0]<=t:j+=1
        out[t]=p[j][1]
    return out
try: vecchi=json.load(open('prezzi.json'))
except Exception: vecchi={}
syms=[l.strip() for l in open('titoli.txt') if l.strip() and l[0]!='#']
out={k:v for k,v in vecchi.items() if k in syms}
fx={};errors=0
for s in syms:
    try:
        v=vecchi.get(s,{});m,g0=yahoo(s,'2y','1d');cur=m.get('currency','EUR');div=1
        if cur=='GBp':cur,div='GBP',100
        cambio={}
        if cur!='EUR':
            if cur not in fx:fx[cur]={giorno(t):x for t,x in yahoo(f'EUR{cur}=X','2y','1d')[1]}
            cambio=fx[cur]
        def euro(t,x,_c=cambio):
            if not _c:return round(x/div,4)
            d=max((k for k in _c if k<=giorno(t)),default=min(_c));return round(x/div/_c[d],4)
        g={giorno(t):euro(t,x) for t,x in g0}
        i=dict(map(tuple,v.get('i',[]))) if v.get('v')==3 else {}
        try:
            ore=yahoo(s,'1mo','60m')[1];avuti={giorno(t) for t in i if t%86400>=16*3600} # giornate salvate a metà: si completano con Yahoo
            i={t:x for t,x in i.items() if giorno(t) in avuti or giorno(t) not in {giorno(q) for q,_ in ore}}
            for n,(t,x) in enumerate(ore):
                if giorno(t) not in avuti:
                    ultimo=n+1==len(ore) or giorno(ore[n+1][0])!=giorno(t)
                    i[t if ultimo else t+3600]=euro(t,x)
        except Exception as e:print(s,'ore',e)
        if s in LSX:
            try:
                oggi,storia=lsx(LSX[s])
                inizio=min(g)
                g={giorno(t):x for t,x in storia if giorno(t)>=inizio} or g
                if oggi:
                    d=giorno(oggi[-1][0]);oggi=[p for p in oggi if giorno(p[0])==d];g[d]=oggi[-1][1]
                    i={t:x for t,x in i.items() if giorno(t)!=d};i.update(ogni(oggi,600))
            except Exception as e:print(s,'lsx',e);errors+=1
        # x: chiusure prese dalle altre borse, da conservare (LSX non le conosce)
        x=dict(v.get('x',{}))
        for alt in ALTRE.get(s,[]):
            try:
                m2,tutti=yahoo(alt,'5d','15m')
                if m2.get('currency')!='EUR' or abs(tutti[-1][1]/g[max(g)]-1)>.06:continue
                for d in sorted({giorno(t) for t,_ in tutti}):
                    q=[p for p in tutti if giorno(p[0])==d];fino=max((t for t in i if giorno(t)==d),default=0)
                    if q[-1][0]-fino>1200 or (d in x and q[-1][0]>fino):i.update({t:round(p,4) for t,p in q if t>fino});x[d]=round(q[-1][1],4)
                break
            except Exception as e:print(alt,e)
        # se poi LSX ha prezzi piu' recenti per quel giorno, valgono i suoi
        x={d:p for d,p in x.items() if d not in g or any(giorno(t)==d and abs(i[t]-p)<1e-6 for t in [max((t for t in i if giorno(t)==d),default=0)] if t)}
        g.update(x)
        t=sorted(i);fine=giorno(t[-1]) if t else ''
        i=[[a,i[a]] for n,a in enumerate(t) if a>time.time()-40*86400 and (giorno(a)==fine or a%3600==0 or giorno(t[n+1])!=giorno(a))]
        out[s]={'v':3,'i':i,'n':m.get('shortName',s),'g':g,**({'x':x} if x else {})}
    except Exception as e:
        print(s,e);errors+=1
# Robo advisor: paniere dei suoi ETF (pesi di Revolut, 29 dicembre) agganciato al valore letto quel giorno: diventa un'unica serie "ROBO"
PANIERE={'LYP5':29.9,'LYMS':20.22,'WELK':11.21,'LEMA':10.97,'XDWI':8.15,'PRAJ':4.94,'LYP6':4.84,'EMXC':2.92,'LKOR':2.2,'LYTR':1.72,'UBUD':1.34,'HNDX':.77}
CASSA,VALORE,RIF=.81,20.85,1798535940 # 29/12/2026 10:19
# un frazionamento (es. LYP5 1:100) lascia in Yahoo i prezzi vecchi non corretti: si riportano alla scala di oggi
def senza_split(p):
    f=1;out=[];dopo=None
    for t,x in reversed(p):
        if dopo:
            r=x*f/dopo
            if r>3 or r<1/3:f*=1/round(r) if r>1 else round(1/r)
        dopo=x*f;out.append((t,dopo))
    return out[::-1]
def robo(vecchio):
    serie={};nomi=vecchio.get('s',{})
    for k in PANIERE:
        for suf in ([nomi[k][len(k):]] if k in nomi else ['.DE','.PA','.MI','.AS']):
            try:
                m,g=yahoo(k+suf,'1y','1d')
                if m.get('currency')!='EUR' or len(g)<100:continue
                serie[k]=(senza_split(g),senza_split(yahoo(k+suf,'1mo','30m')[1]));nomi[k]=k+suf;break
            except Exception as e:print(k+suf,e)
        if k not in serie:raise RuntimeError('prezzo mancante: '+k)
    def a(p,t):
        v=p[0][1]
        for q,x in p:
            if q>t:break
            v=x
        return v
    rif=(vecchio.get('rif') if 'dbg' not in vecchio else None) or {k:a(sorted(g+i) if i[0][0]<=RIF else g,RIF) for k,(g,i) in serie.items()}
    tot=sum(PANIERE.values())+CASSA
    val=lambda pr:round(VALORE*(CASSA+sum(w*pr[k]/rif[k] for k,w in PANIERE.items()))/tot,4)
    gg={k:{giorno(t):x for t,x in g} for k,(g,i) in serie.items()};ultimo={};g={}
    for d in sorted(set().union(*gg.values())):
        ultimo.update({k:gg[k][d] for k in gg if d in gg[k]})
        if d>='2026-05-18' and len(ultimo)==len(PANIERE):g[d]=val(ultimo)
    ii={k:dict(i) for k,(g_,i) in serie.items()};ultimo={};punti={}
    for t in sorted(set().union(*ii.values())):
        ultimo.update({k:ii[k][t] for k in ii if t in ii[k]})
        if len(ultimo)==len(PANIERE):punti[t]=val(ultimo)
    t=sorted(punti);fine=giorno(t[-1])
    i=[[a_,punti[a_]] for n,a_ in enumerate(t) if giorno(a_)==fine or a_%3600==0 or giorno(t[n+1])!=giorno(a_)]
    g[fine]=punti[t[-1]]
    # lo storico usa i pesi di oggi: si raccorda perché il 20 maggio valga il prezzo di carico (19,964 €); i valori da RIF in poi non cambiano
    t0=1779278400;g20=g.get('2026-05-20')
    if g20:
        c=20/g20-1
        agg=lambda t_,x:round(x*(1+c*min(1,max(0,(RIF-t_)/(RIF-t0)))),4)
        g={d:agg(datetime.datetime.fromisoformat(d+'T00:00+00:00').timestamp(),x) for d,x in g.items()}
        i=[[a_,agg(a_,x)] for a_,x in i]
    return {'v':3,'n':'Robo advisor','g':g,'i':i,'rif':rif,'s':nomi}
try: out['ROBO']=robo(vecchi.get('ROBO',{}))
except Exception as e:
    print('robo',e);errors+=1
    if 'ROBO' in vecchi:out['ROBO']=vecchi['ROBO']
json.dump(out,open('prezzi.json','w'),separators=(',',':'))
if errors: raise SystemExit(1)
