"""Arma una guía en PDF para el celular, con texto que se puede copiar y enlaces que se tocan.
  python3 pipeline/guia_pdf.py primer-cv-minero    lee guias/ID.json y deja publish/guias/ID.pdf"""
import base64, io, json, os, subprocess, sys, tempfile
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def img(p, alto, jpg=False):
    a = Image.open(f'{R}/assets/{p}.png'); a = a.convert('RGB' if jpg else 'RGBA')
    if not jpg: a = a.crop(a.getchannel('A').getbbox())
    a.thumbnail((4000, alto)); b = io.BytesIO(); a.save(b, 'JPEG', quality=86) if jpg else a.save(b, 'PNG'); return f"data:image/{'jpeg' if jpg else 'png'};base64," + base64.b64encode(b.getvalue()).decode()
CSS = """@page{size:1080px 1600px;margin:0}*{box-sizing:border-box;margin:0}body{font-family:Inter;color:#28180f;-webkit-print-color-adjust:exact}
.p{width:1080px;height:1600px;position:relative;overflow:hidden;background:#f9edd2;padding:78px 72px 90px;page-break-after:always;border-top:18px solid #ffc327}
.e{display:inline-block;background:#c3622d;color:#f9edd2;font-weight:900;font-size:30px;padding:10px 24px;border:5px solid #28180f;border-radius:18px}
h1{font-weight:900;font-size:78px;line-height:1.05;letter-spacing:-.02em;margin:24px 0 26px;max-width:700px}.i{font-size:34px;line-height:1.35;font-weight:600;margin-bottom:26px}
.sinpose h1{max-width:none}.q{position:absolute;left:72px;right:72px;top:382px}.sinpose .q{position:static}.pose{position:absolute;right:50px;top:42px;height:290px}
li,.paso,.fila{list-style:none;background:#fff;border:4px solid #28180f;border-radius:22px;padding:20px 26px;margin-bottom:16px;font-size:33px;line-height:1.32}ul{padding:0}
.paso{padding:14px 26px;margin-bottom:12px;display:flex;gap:24px;align-items:center}.n{flex:none;width:62px;height:62px;border-radius:50%;background:#287468;color:#fff;font-weight:900;font-size:34px;display:flex;align-items:center;justify-content:center}.paso b,.fila b{font-size:36px}
.nota{background:#ffc327;border:4px solid #28180f;border-radius:22px;padding:20px 26px;font-size:32px;line-height:1.32;font-weight:700;margin-top:24px}
table{width:100%;border-collapse:separate;border-spacing:0 12px;font-size:32px;line-height:1.28}th{background:#287468;color:#fff;text-align:left;padding:14px 22px;font-weight:900}td{background:#fff;padding:18px 22px;vertical-align:middle}td:first-child{width:33%;font-weight:800}
.cv{background:#fff;border:4px solid #28180f;border-radius:14px;padding:38px 46px;font-size:28px;line-height:1.42}.cv h2{font-size:48px;font-weight:900}.cv .o{font-size:31px;font-weight:800;color:#287468}.cv h3{font-size:27px;font-weight:900;color:#c3622d;border-bottom:4px solid #ffc327;margin:22px 0 8px}
.cop{background:#fff;border:4px dashed #28180f;border-radius:18px;padding:28px 34px;font-size:28px;line-height:1.36}.fila a{color:#1b5d8a;font-weight:700;font-size:30px;word-break:break-all}.fila{padding:15px 26px;margin-bottom:13px;font-size:31px}
.con{columns:2;column-gap:26px;font-size:31px;line-height:1.3}.con div{break-inside:avoid;margin-bottom:14px;padding-left:46px;text-indent:-46px}.con div:before{content:"";display:inline-block;width:28px;height:28px;border:4px solid #28180f;border-radius:6px;background:#fff;margin-right:14px;vertical-align:-4px}
h4{font-size:38px;font-weight:900;margin:22px 0 14px}.pie{position:absolute;left:72px;right:72px;bottom:28px;font-size:23px;font-weight:600;color:#6b4a35;display:flex;justify-content:space-between}
.tapa{padding:0;border:0;color:#f9edd2}.tapa .f{position:absolute;width:100%;height:100%;object-fit:cover;object-position:50% 30%}.tapa .c{position:absolute;left:72px;top:80px}.tapa h1{font-size:150px;max-width:none;-webkit-text-stroke:22px #28180f;paint-order:stroke fill}.tapa .s{display:inline-block;background:#ffc327;color:#28180f;font-weight:900;font-size:40px;border:6px solid #28180f;border-radius:50px;padding:14px 32px}.tapa .pose{top:auto;bottom:60px;height:800px;right:130px}.tapa .pie{color:#f9edd2}"""
def pagina(p, n, N, G):
    if p.get('tipo') == 'tapa':
        t = ''.join(f"<div{' style=color:#ffc327' if '*' in x else ''}>{x.replace('*', '')}</div>" for x in p['titulo'])
        return f"<section class='p tapa'><img class=f src='{img('backgrounds/' + p['fondo'], 1920, True)}'><div class=c><div class=e>{p['etiqueta']}</div><h1>{t}</h1><div class=s>{p['sub']}</div></div><img class=pose src='{img('poses/' + p['pose'], 900)}'></section>"
    h = f"<section class='p{'' if 'pose' in p else ' sinpose'}'><div class=e>{p['etiqueta']}</div><h1>{p['titulo']}</h1>" + (f"<img class=pose src='{img('poses/' + p['pose'], 560)}'>" if 'pose' in p else '') + "<div class=q>"
    if 'intro' in p: h += f"<p class=i>{p['intro']}</p>"
    if 'lista' in p: h += '<ul>' + ''.join(f'<li>{x}</li>' for x in p['lista']) + '</ul>'
    for i, (a, b) in enumerate(p.get('pasos', []), 1): h += f'<div class=paso><div class=n>{i}</div><div><b>{a}</b><br>{b}</div></div>'
    if 'tabla' in p: h += '<table><tr>' + ''.join(f'<th>{x}</th>' for x in p['tabla'][0]) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in f) + '</tr>' for f in p['tabla'][1:]) + '</table>'
    if 'cv' in p: c = p['cv']; h += f"<div class=cv><h2>{c['nombre']}</h2><div class=o>{c['oficio']}</div>{c['datos']}" + ''.join(f'<h3>{a}</h3>' + ''.join(f'<div>{x}</div>' for x in L) for a, L in c['bloques']) + '</div>'
    if 'copiar' in p: h += f"<div class=cop>{p['copiar']}</div>"
    for a, b, u in p.get('enlaces', []): h += f"<div class=fila><b>{a}</b> · {b}<br><a href='{u}'>{u.split('//')[1].replace('www.', '')}</a></div>"
    if 'mensaje' in p: h += f"<h4>Mensaje para acompañarlo</h4><div class=cop>{p['mensaje']}</div>"
    if 'control' in p: h += '<h4>Antes de mandarlo, revisá</h4><div class=con>' + ''.join(f'<div>{x}</div>' for x in p['control']) + '</div>'
    if 'nota' in p or 'cierre' in p: h += f"<div class=nota>{p.get('nota') or p['cierre']}</div>"
    return h + f"</div><div class=pie><span>Pepa Minera · guía gratuita</span><span>Revisada el {G['revisado']} · {n} de {N}</span></div></section>"
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);
const m=await p.$$eval('.p .q',L=>L.map((q,i)=>[i+2,Math.round(q.getBoundingClientRect().bottom-q.parentElement.getBoundingClientRect().top)]));console.log(JSON.stringify(m));if(m.some(x=>x[1]>1530)){console.error('Se pasa de la página');process.exit(1)}
await p.pdf({path:process.argv[3],width:'1080px',height:'1600px',printBackground:true,tagged:true});await b.close()})()"""
if __name__ == '__main__':
    I = sys.argv[1]; G = json.load(open(f'{R}/guias/{I}.json')); N = len(G['paginas']); os.makedirs(f'{R}/publish/guias', exist_ok=True)
    with tempfile.TemporaryDirectory() as T:
        open(f'{T}/g.html', 'w').write(f"<!DOCTYPE html><html lang=es-AR><meta charset=utf-8><title>{G['titulo']} · Pepa Minera</title><style>{CSS}</style>" + ''.join(pagina(p, n, N, G) for n, p in enumerate(G['paginas'], 1)))
        open(f'{T}/g.js', 'w').write(JS); subprocess.run(['node', f'{T}/g.js', f'{T}/g.html', f'{R}/publish/guias/{I}.pdf'], check=True)
    print(f'OK publish/guias/{I}.pdf')
