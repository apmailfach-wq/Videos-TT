// Calm profile picture matching the bulletin look: NODE_PATH=$(npm root -g) node logo-klar.js
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1080}});
await p.setContent(`<body style="margin:0;background:linear-gradient(#17406a,#0b1c33);width:1080px;height:1080px;display:grid;place-items:center;font-family:Inter;color:#fff"><div style="border-left:26px solid #4da3ff;padding:6px 0 14px 48px;line-height:1.0;letter-spacing:-.02em"><div style="font-size:232px;font-weight:800">News</div><div style="font-size:148px;font-weight:700;color:#cfe3f8;margin-top:14px">für dich</div></div>`);
await p.screenshot({path:path.join(__dirname,'../../logo/logo-klar.png')});await b.close()})();
