"""Texture of the inner kiswah (illustration): green silk, gold zigzag bands carrying the Shahada, and the name of Allah in
diamonds between the bands. One tile = 2.4 m x 1.2 m of wall (2048 x 1024 px), repeating both ways. Drawn in Chromium (Arabic
shaping) with the Amiri font -> tex/silk.png"""
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
html = r"""<html><head><style>@font-face{font-family:Amiri;src:url('file://REPO/assets/fonts/Amiri-Bold.ttf')}body{margin:0}</style></head>
<body><canvas id=c width=2048 height=1024></canvas><script>
const c=document.getElementById('c'), g=c.getContext('2d'), W=2048, H=1024, A=H*0.17, BH=H*0.25;
const SH="لا إله إلا الله محمد رسول الله", NAME="الله";
document.fonts.load("60px Amiri").then(()=>{
  // silk
  g.fillStyle="#0b5a2c"; g.fillRect(0,0,W,H);
  for(let i=0;i<9000;i++){ g.fillStyle=`rgba(${Math.random()<.5?255:0},${Math.random()<.5?255:60},${Math.random()<.5?160:0},.025)`; g.fillRect(Math.random()*W,Math.random()*H,2+Math.random()*30,1); }
  const P=W/2, yc=(x,o)=>o+(Math.abs(((x/P)%1+1)%1-.5)*2-.5)*2*A;   // zigzag centre line
  for(const o of [-H/2, H/2, 3*H/2]){
    // band fill, slightly darker, and gold edges
    g.beginPath(); for(let x=0;x<=W;x+=8) g.lineTo(x,yc(x,o)-BH/2); for(let x=W;x>=0;x-=8) g.lineTo(x,yc(x,o)+BH/2); g.closePath(); g.fillStyle="rgba(0,40,18,.35)"; g.fill();
    for(const d of [-BH/2,BH/2]){ g.beginPath(); for(let x=0;x<=W;x+=8) g.lineTo(x,yc(x,o)+d); g.strokeStyle="#d9b25a"; g.lineWidth=9; g.stroke();
      g.beginPath(); for(let x=0;x<=W;x+=8) g.lineTo(x,yc(x,o)+d+(d<0?16:-16)); g.strokeStyle="rgba(217,178,90,.6)"; g.lineWidth=3; g.stroke(); }
    // the Shahada along each straight run of the band
    for(let k=0;k<4;k++){ const x0=k*P/2, x1=x0+P/2, y0=yc(x0+1,o), y1=yc(x1-1,o), ang=Math.atan2(y1-y0,x1-x0), len=Math.hypot(x1-x0,y1-y0);
      g.save(); g.translate((x0+x1)/2,(y0+y1)/2); g.rotate(ang); g.font="bold 62px Amiri"; g.direction="rtl"; g.textAlign="center"; g.textBaseline="middle";
      const s=Math.min(1,(len*0.78)/g.measureText(SH).width); g.scale(s,s); g.fillStyle="#f3e7c4"; g.fillText(SH,0,4); g.restore(); }
  }
  // diamonds with the name of Allah between the bands
  for(const o of [0, H]) for(let k=0;k<4;k++){ const x=k*P/2+P/4, y=yc(x,o)+0; const r=A*0.95;
      g.save(); g.translate(x,y); g.beginPath(); g.moveTo(0,-r); g.lineTo(r*.8,0); g.lineTo(0,r); g.lineTo(-r*.8,0); g.closePath(); g.strokeStyle="#d9b25a"; g.lineWidth=6; g.stroke();
      g.font="bold 70px Amiri"; g.direction="rtl"; g.textAlign="center"; g.textBaseline="middle"; g.fillStyle="#f3e7c4"; g.fillText(NAME,0,6); g.restore(); }
  document.title="done";
});
</script></body></html>""".replace("REPO", str(REPO))
(HERE / "tex").mkdir(exist_ok=True); p = HERE / "tex" / "_silk.html"; p.write_text(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 2048, "height": 1024}); pg.goto(f"file://{p}"); pg.wait_for_function("document.title=='done'")
    pg.locator("#c").screenshot(path=str(HERE / "tex" / "silk.png")); b.close()
p.unlink(); print("ok")
