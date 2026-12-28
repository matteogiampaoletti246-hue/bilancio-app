// Quali fonti di prezzi permettono la lettura diretta dal sito dell'app (intestazione CORS)?
const O='https://matteogiampaoletti246-hue.github.io',H={Origin:O,'User-Agent':'Mozilla/5.0'};
const isin=['IE00B4L5Y983','IE00BKM4GZ66','IE00BP3QZB59'];
async function g(u,n=500){try{const r=await fetch(u,{headers:H,signal:AbortSignal.timeout(15000)});const t=await r.text();console.log('\n##',u,'\n',r.status,'ACAO=',r.headers.get('access-control-allow-origin'),'len',t.length,'cache',r.headers.get('cache-control'),'\n',t.slice(0,n));return t}catch(e){console.log('\n##',u,'ERR',e.message,e.cause?.code)}}
for(const [r,i] of [['1d','1m'],['1d','5m'],['1mo','60m']]){const t=await g(`https://query1.finance.yahoo.com/v8/finance/chart/EUNL.DE?range=${r}&interval=${i}`,300);try{const d=JSON.parse(t).chart.result[0];console.log('punti',d.timestamp.length,new Date(d.timestamp[0]*1e3),new Date(d.timestamp.at(-1)*1e3),d.indicators.quote[0].close.slice(-4))}catch(e){}}
for(const q of isin){const t=await g(`https://www.ls-tc.de/_rpc/json/.lstc/instrument/search/main?q=${q}&localeId=2`,500);
 let id;try{id=JSON.parse(t)[0].instrumentId}catch(e){}
 if(id){const c=await g(`https://www.ls-tc.de/_rpc/json/instrument/chart/dataForInstrument?container=chart1&instrumentId=${id}&marketId=1&quotetype=mid&series=intraday,history,flags&type=&localeId=2`,200);try{const d=JSON.parse(c);for(const k in d.series){const a=d.series[k].data||[];console.log(k,a.length,JSON.stringify(a.slice(0,2)),JSON.stringify(a.slice(-3)))}}catch(e){console.log('parse',e.message)}}}
await g('https://www.justetf.com/api/etfs/IE00B4L5Y983/quote?currency=EUR&locale=en');
await g('https://raw.githubusercontent.com/matteogiampaoletti246-hue/bilancio-app/main/version.txt');
process.exit(0);
