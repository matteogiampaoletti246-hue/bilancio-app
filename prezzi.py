# Prezzi LSX (la fonte di Getquin), con Yahoo/Xetra come riserva.
# g: ultimo prezzo di ogni giorno · i: un punto ogni 10 minuti nell'ultima seduta, ogni ora nei 40 giorni prima
import json,urllib.request,datetime,time,zoneinfo
LSX={'EUNL.DE':44039,'IS3N.DE':49598,'IS3S.DE':154155}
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
        t=sorted(i);fine=giorno(t[-1]) if t else ''
        i=[[a,i[a]] for n,a in enumerate(t) if a>time.time()-40*86400 and (giorno(a)==fine or a%3600==0 or giorno(t[n+1])!=giorno(a))]
        out[s]={'v':3,'i':i,'n':m.get('shortName',s),'g':g}
    except Exception as e:
        print(s,e);errors+=1
json.dump(out,open('prezzi.json','w'),separators=(',',':'))
if errors: raise SystemExit(1)
