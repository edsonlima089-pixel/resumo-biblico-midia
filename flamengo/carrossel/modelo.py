"""Modelo dos carrosseis do Flamengo em Alta (1080x1350 JPG).
Uso: python3 modelo.py roteiro.json PASTA_DAS_FOTOS PASTA_DE_SAIDA
Gera 1.jpg, 2.jpg... e folha.jpg (so para conferir; nao publicar).
Cada slide: foto (arquivo ou null), zoom (% da largura; 100 = largura inteira),
pos (background-position), altura (px da foto, 700 a 1010), filtro (CSS),
selo, titulo (HTML; <i> = amarelo), tamanho (fonte do titulo, 124 ou 158),
texto, gancho (null no ultimo), credito, placar opcional
{"esq","num","dir","pct","rotulo"}.
"""
import json,os,sys
from playwright.sync_api import sync_playwright
from PIL import Image
CSS='''*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;background:#0b0909;color:#fff;font-family:Inter;position:relative;overflow:hidden}
.ph{position:absolute;left:0;top:0;width:1080px;background-repeat:no-repeat}
.ph{overflow:hidden}.sh{position:absolute;left:0;top:0;width:1080px;background:linear-gradient(180deg,rgba(11,9,9,.85) 0,rgba(11,9,9,.5) 9%,rgba(11,9,9,0) 24%,rgba(11,9,9,0) 48%,rgba(11,9,9,.7) 78%,#0b0909 95%)}
.top{position:absolute;top:52px;left:64px;right:64px;display:flex;justify-content:space-between;align-items:center;font:400 32px Anton;letter-spacing:.5px;text-shadow:0 2px 10px #000a}
.top b{font-weight:400;background:#d3121d;padding:2px 10px;margin-right:4px}.n{font:700 28px Inter;font-variant-numeric:tabular-nums}
.bt{position:absolute;left:64px;right:64px;bottom:56px}
.k{display:inline-block;background:#d3121d;font:700 32px Inter;padding:10px 20px;margin-bottom:24px}
h1{font:400 VARpx/1.1 Anton;text-transform:uppercase;text-shadow:0 4px 24px #000b}h1 i{font-style:normal;color:#ffc42e}
p{font:500 37px/1.38 Inter;color:#f3eeee;margin-top:24px;max-width:930px;text-wrap:pretty}
.f{display:flex;justify-content:space-between;align-items:center;margin-top:34px;height:52px}
.nx{font:700 32px Inter;color:#ffc42e;display:flex;gap:18px;align-items:center}
.cr{font:500 19px Inter;color:#b9b0b0;position:absolute;left:64px;bottom:22px}
.sc{position:absolute;top:124px;left:64px;right:64px;display:flex;align-items:center;gap:24px}
.pl{background:#0b0909e8;font:400 40px Anton;padding:8px 20px;white-space:nowrap}.pl b{font-weight:400;color:#ffc42e;margin:0 14px}
.tb{flex:1;height:10px;background:#fff5;position:relative}.tb u{position:absolute;left:0;top:0;bottom:0;background:#ffc42e}
.m{font:400 46px Anton;color:#ffc42e;text-shadow:0 2px 8px #000}
.gl{position:absolute;inset:0;background:radial-gradient(circle at 50% 32%,#6b0a10 0,#26080a 42%,#0b0909 68%)}'''
AR='<svg width="64" height="28" viewBox="0 0 64 28" fill="none" stroke="#ffc42e" stroke-width="5"><path d="M0 14h58M46 3l12 11-12 11"/></svg>'
rot,fotos,out=sys.argv[1:4]
S=json.load(open(rot,encoding='utf-8'));N=len(S);os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport=dict(width=1080,height=1350))
  for i,s in enumerate(S,1):
    if s.get('foto'):
      f=os.path.abspath(os.path.join(fotos,s['foto']));assert os.path.exists(f),f
      h=s.get('altura',850)
      ph=f'<div class="ph" style="height:{h}px;background-image:url(\'file://{f}\');background-size:{s.get("zoom",100)}% auto;background-position:{s.get("pos","50% 50%")};filter:{s.get("filtro","none")}"></div><div class="sh" style="height:{h+2}px"></div>'
    else: ph='<div class="gl"></div>'
    c=s.get('placar');sc=''
    if c: sc=f'<div class="sc"><div class="pl">{c["esq"]}<b>{c["num"]}</b>{c["dir"]}</div><div class="tb"><u style="width:{c["pct"]}%"></u></div><div class="m">{c["rotulo"]}</div></div>'
    g=s.get('gancho');nx=f'{g}{AR}' if g else 'Siga @flamengoemalta'
    html=f'<meta charset=utf8><style>{CSS.replace("VAR",str(s.get("tamanho",124)))}</style>{ph}<div class="top"><span><b>FLAMENGO</b> EM ALTA</span><span class="n">{i}/{N}</span></div>{sc}<div class="bt"><div class="k">{s["selo"]}</div><h1>{s["titulo"]}</h1><p>{s["texto"]}</p><div class="f"><div class="nx">{nx}</div></div></div>'+(f'<div class="cr">{s["credito"]}</div>' if s.get('credito') else '')
    t=os.path.join(out,'_s.html');open(t,'w',encoding='utf-8').write(html)
    pg.goto('file://'+os.path.abspath(t));pg.wait_for_timeout(300)
    assert pg.evaluate("document.querySelector('h1').scrollWidth<=document.querySelector('h1').clientWidth"),f'titulo largo demais no slide {i}'
    pg.screenshot(path=f'{out}/{i}.jpg',type='jpeg',quality=94)
  b.close();os.remove(t)
F=Image.new('RGB',(4*480,((N+3)//4)*600))
for i in range(N): F.paste(Image.open(f'{out}/{i+1}.jpg').resize((480,600)),(i%4*480,i//4*600))
F.save(f'{out}/folha.jpg',quality=88)
