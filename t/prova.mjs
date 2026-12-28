const O='https://matteogiampaoletti246-hue.github.io',H={Origin:O,'User-Agent':'Mozilla/5.0'};
const ws=(u,pr,msgs,ms=15000)=>new Promise(r=>{let w;const f=x=>{console.log('-- fine',u,x);try{w.close()}catch(e){}r()};try{w=new WebSocket(u,{protocols:pr,headers:H})}catch(e){return f(e.message)}
w.onopen=()=>{console.log('\n## aperto',u,w.protocol);msgs.forEach(m=>w.send(m))};let n=0;w.onmessage=e=>{console.log(String(e.data).slice(0,600));if(++n>25)f('ok')};w.onerror=e=>f('errore '+(e.message||e.error?.message||''));setTimeout(()=>f('tempo'),ms)});
const CS=q=>'create_session\r\n'+new URLSearchParams({LS_adapter_set:'WALLSTREETONLINE',LS_cid:'mgQkwtwdysogQz2BJ4Ji kOj2Bg',LS_send_sync:'false',...q});
const SUB='control\r\n'+new URLSearchParams({LS_reqId:'1',LS_op:'add',LS_subId:'1',LS_mode:'MERGE',LS_group:'44039@1 49598@1 154155@1',LS_schema:'instrumentId bid ask mid midTime trade tradeTime',LS_data_adapter:'QUOTE',LS_snapshot:'true'});
await ws('wss://push.ls-tc.de/lightstreamer',['TLCP-2.1.0.lightstreamer.com'],['wsok',CS({}),SUB]);
try{const r=await fetch('https://push.ls-tc.de/lightstreamer/create_session.txt?LS_protocol=TLCP-2.1.0',{method:'POST',headers:{...H,'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({LS_adapter_set:'WALLSTREETONLINE',LS_cid:'mgQkwtwdysogQz2BJ4Ji kOj2Bg',LS_polling:'true',LS_polling_millis:'0',LS_idle_millis:'0'})});console.log('\n## http',r.status,'ACAO=',r.headers.get('access-control-allow-origin'),(await r.text()).slice(0,400))}catch(e){console.log('http ERR',e.message,e.cause?.code)}
await ws('wss://streamer.finance.yahoo.com/?version=2',[],[JSON.stringify({subscribe:['EUNL.DE','BTC-USD']})],8000);
process.exit(0);
