import json,urllib.request,datetime
def get(sym):
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2y&interval=1d'
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))['chart']['result'][0]
    c=r['indicators']['quote'][0]['close']
    g={datetime.date.fromtimestamp(t).isoformat():v for t,v in zip(r['timestamp'],c) if v}
    return r['meta'],g
try: out=json.load(open('prezzi.json'))
except Exception: out={}
syms=[l.strip() for l in open('titoli.txt') if l.strip() and l[0]!='#']
out={k:v for k,v in out.items() if k in syms}
fx={};errors=0
for s in syms:
    try:
        m,g=get(s);cur=m.get('currency','EUR');div=1
        if cur=='GBp':cur,div='GBP',100
        if cur!='EUR':
            if cur not in fx:fx[cur]=get(f'EUR{cur}=X')[1]
            rate=None;conv={}
            for d in sorted(g):
                rate=fx[cur].get(d,rate)
                if rate:conv[d]=g[d]/div/rate
            g=conv
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=5d&interval=30m'
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))['chart']['result'][0]
            k=1 if cur=='EUR' else 1/(div*rate)
            intra=[[t,round(v*k,4)] for t,v in zip(r['timestamp'],r['indicators']['quote'][0]['close']) if v]
        except Exception as e:
            print(s,'intraday',e);intra=[]
        out[s]={'i':intra,'n':m.get('shortName',s),'g':{d:round(v/(div if cur=='EUR' else 1),4) for d,v in g.items()}}
    except Exception as e:
        print(s,e);errors+=1
json.dump(out,open('prezzi.json','w'),separators=(',',':'))
if errors: raise SystemExit(1)
