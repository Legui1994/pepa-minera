"""Arma un Short vertical (1080x1920) con clips de Pepa en 3D hechos en Google Flow (Veo).

A cada clip le pone arriba un cartel con el dato (estilo de los carruseles), abajo el
subtítulo de lo que dice Pepa y una etiqueta de que la animación es con IA. Después
agrega placas de cierre sobre el mismo río desenfocado, con el sonido del río de fondo.
No gasta créditos: solo usa ffmpeg y las poses de assets/.

Uso: python3 pipeline/short3d.py shorts/ID.json [salida.mp4]
Sale en out/shorts/ID/short.mp4, con una hoja de cuadros (hoja.jpg) para revisar.

Si un clip termina con Pepa hablando ("cut_end": true), el audio baja en 0,1 s para que
el corte no suene a golpe; el subtítulo muestra la frase entera igual.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carousel import (P, font, tsize, wrap, fit, pepa, shadowed, pill,
                      INK, CREAM, GOLD, COPPER, RED, BROWN, MUTED)

W, H, FPS, SR = 1080, 1920, 24, 48000
X0, X1 = 48, W - 48          # bordes del cartel
PAD = 44
SUB_W, SUB_CX, SUB_BOTTOM = 820, 510, 1500   # subtítulo: fuera de los botones de la derecha y del pie


def frames(t):
    return round(t * FPS) / FPS


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                         check=True, capture_output=True, text=True).stdout
    return float(out)


# ---------- dibujos ----------

def panel(d, y0, y1):
    d.rounded_rectangle([X0 + 6, y0 + 10, X1 + 6, y1 + 10], 38, fill=(0, 0, 0, 70))
    d.rounded_rectangle([X0, y0, X1, y1], 38, fill=CREAM + (246,), outline=INK, width=6)


def data_card(c, label):
    """Cartel de arriba del clip: etiqueta, dato grande, aclaraciones y aviso de IA."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    inner = X1 - X0 - 2 * PAD
    fb = fit(d, c['big'], 'black', c.get('big_size', 86), inner)
    bb = d.textbbox((0, 0), c['big'], font=fb); bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    unit = c.get('unit')   # "600" grande y "m³/s" más chico al lado, apoyados en la misma línea
    if unit:
        fu = font('black', round(fb.size * 0.42)); ub = d.textbbox((0, 0), unit, font=fu, anchor='ls')
        uw = ub[2] - ub[0]
    fs = font('bold', 38); fn = font('bold', 32)
    subs = [l for s in c.get('sub', []) for l in wrap(d, s, fs, inner)]
    notes = wrap(d, c['note'], fn, inner) if c.get('note') else []
    y0 = 120
    h = PAD + 66 + 26 + bh + 30 + len(subs) * 50 + (len(notes) * 42 + 12 if notes else 0) + PAD - 10
    y1 = y0 + h
    panel(d, y0, y1)
    pill(d, X0 + PAD, y0 + PAD - 6, c['kicker'], COPPER, size=32)
    y = y0 + PAD + 66 + 26
    x = X0 + PAD
    hw = bw + (22 + uw if unit else 0)
    d.rounded_rectangle([x - 12, y + bh * 0.55, x + hw + 12, y + bh + 14], 14, fill=GOLD)
    d.text((x - bb[0], y - bb[1]), c['big'], font=fb, fill=INK)
    if unit:
        d.text((x + bw + 22, y + bh), unit, font=fu, fill=INK, anchor='ls')
    y += bh + 30
    for l in subs:
        d.text((x, y), l, font=fs, fill=INK); y += 50
    if notes:
        y += 12
        for l in notes:
            d.text((x, y), l, font=fn, fill=RED); y += 42
    # aviso de IA, chiquito, debajo del cartel
    fl = font('semi', 26); tw, _ = tsize(d, label, fl)
    ly = y1 + 18
    d.rounded_rectangle([X0, ly, X0 + tw + 36, ly + 44], 18, fill=INK + (200,))
    d.text((X0 + 18, ly + 8), label, font=fl, fill=CREAM)
    return im


def subtitle(text):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font('black', 60)
    lines = wrap(d, text, f, SUB_W)
    lh = 76
    y = SUB_BOTTOM - len(lines) * lh
    for l in lines:
        tw, _ = tsize(d, l, f)
        d.text((SUB_CX - tw / 2, y), l, font=f, fill='white', stroke_width=9, stroke_fill=INK)
        y += lh
    return im


def end_card(c):
    """Placa de cierre: etiqueta, título, puntos (warn en rojo), Pepa y fuentes."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    inner = X1 - X0 - 2 * PAD
    ft = font('black', 74); fb = font('bold', 44); lh = round(fb.size * 1.24)
    tl = wrap(d, c['title'], ft, inner)
    bl = [wrap(d, b['text'], fb, inner - 100) for b in c['bullets']]
    pose_h = c.get('pose_height', 400)
    fsrc = font('semi', 26)
    src_w = inner - 330
    sl = wrap(d, c['source'], fsrc, src_w)
    y0 = 240
    body = 70 + 66 + 30 + len(tl) * 86 + 30 + sum(len(l) * lh + 40 for l in bl) + 14
    y1 = y0 + PAD + body + max(len(sl) * 34 + 20, pose_h - 120)
    panel(d, y0, y1)
    # cabecera de marca
    x = X0 + PAD; y = y0 + PAD
    d.ellipse([x, y + 4, x + 26, y + 30], fill=GOLD, outline=INK, width=4)
    d.text((x + 40, y), 'PEPA MINERA', font=font('black', 30), fill=INK)
    y += 70
    pill(d, x, y, c['kicker'], COPPER, size=34); y += 66 + 30
    for l in tl:
        d.text((x, y), l, font=ft, fill=INK); y += 86
    y += 30; k = 0
    for b, lines in zip(c['bullets'], bl):
        hh = len(lines) * lh
        if b.get('warn'):
            d.rounded_rectangle([x - 10, y - 16, X1 - PAD + 10, y + hh + 12], 22, fill=(255, 228, 205), outline=RED, width=5)
            d.ellipse([x + 6, y - 2, x + 66, y + 58], fill=RED, outline=INK, width=5); mk = '!'
        else:
            k += 1; mk = str(k)
            d.rounded_rectangle([x + 6, y - 2, x + 66, y + 58], 14, fill=GOLD, outline=INK, width=5)
        fm = font('black', 36); mb = d.textbbox((0, 0), mk, font=fm)
        d.text((x + 36 - (mb[2] - mb[0]) / 2 - mb[0], y + 28 - (mb[3] - mb[1]) / 2 - mb[1]), mk, font=fm,
               fill=CREAM if b.get('warn') else INK)
        for j, l in enumerate(lines):
            d.text((x + 96, y + 2 + j * lh), l, font=fb, fill=INK)
        y += hh + 40
    # fuentes abajo a la izquierda, Pepa abajo a la derecha (asomando del cartel)
    sy = y1 - PAD - len(sl) * 34 + 6
    for j, l in enumerate(sl):
        d.text((x, sy + j * 34), l, font=fsrc, fill=MUTED)
    p = pepa(c['pose'], pose_h)
    shadowed(im, p, (X1 - p.width + 10, y1 - p.height + 70))
    if c.get('follow'):
        d = ImageDraw.Draw(im)
        ff = font('black', 40); tw, _ = tsize(d, c['follow'], ff)
        fy = y1 + 110
        d.rounded_rectangle([X0, fy, X0 + tw + 60, fy + 76], 30, fill=GOLD, outline=INK, width=5)
        d.text((X0 + 30, fy + 14), c['follow'], font=ff, fill=INK)
    return im


# ---------- video ----------

ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'pcm_s16le', '-ar', str(SR), '-ac', '2']


def clip_segment(c, tmp, k, label):
    src = P(c['file'])
    start = frames(c.get('start', 0))
    end = frames(min(c.get('end', 99), probe_dur(src) - 0.01))
    dur = frames(end - start)
    card, sub = f'{tmp}/card{k}.png', f'{tmp}/sub{k}.png'
    data_card(c, label).save(card); subtitle(c['say']).save(sub)
    say_at = c.get('say_at', 0.3)
    fade = '0.10' if c.get('cut_end') else '0.04'
    out = f'{tmp}/seg{k}.mkv'
    fc = (f"[0:v]trim={start}:{end},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}[v];"
          f"[1:v]format=rgba,fade=in:st=0:d=0.25:alpha=1[c];"
          f"[2:v]format=rgba,fade=in:st={say_at}:d=0.15:alpha=1[s];"
          f"[v][c]overlay=0:0:shortest=1[v1];[v1][s]overlay=0:0:shortest=1,format=yuv420p[vo];"
          f"[0:a]atrim={start}:{end},asetpts=PTS-STARTPTS,aformat=sample_rates={SR}:channel_layouts=stereo,"
          f"apad,atrim=0:{dur},afade=t=in:d=0.03,afade=t=out:st={dur - float(fade):.3f}:d={fade}[ao]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-framerate', str(FPS), '-i', card,
         '-loop', '1', '-framerate', str(FPS), '-i', sub, '-filter_complex', fc,
         '-map', '[vo]', '-map', '[ao]', '-t', f'{dur}'] + ENC + [out])
    return out, dur


def cards_segment(spec, tmp):
    cards = spec['cards']
    durs = [frames(c['dur']) for c in cards]
    total = sum(durs)
    pngs = []
    for k, c in enumerate(cards):
        pngs.append(f'{tmp}/end{k}.png'); end_card(c).save(pngs[-1])
    bg = P(spec['card_bg']['file'])
    slow = (total + 0.2) / probe_dur(bg)
    amb = spec['card_ambience']
    a0, a1 = amb['from'], amb['to']
    n = round((a1 - a0) * SR)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', bg]
    for p in pngs:
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', p]
    cmd += ['-i', P(amb['file'])]
    fc = [f"[0:v]setpts={max(slow, 1):.4f}*PTS,scale={W}:{H},boxblur=28:3,"
          f"eq=brightness=-0.10:saturation=0.85,fps={FPS},setsar=1[bg0]"]
    t = 0.0; last = 'bg0'
    for k, d in enumerate(durs):
        fc.append(f"[{k + 1}:v]format=rgba,fade=in:st={t:.3f}:d=0.3:alpha=1[e{k}]")
        en = f"between(t,{t:.3f},{t + d - 0.001:.3f})"
        fc.append(f"[{last}][e{k}]overlay=x=0:y='max(0,60-60*(t-{t:.3f})/0.3)':eval=frame:enable='{en}'[bg{k + 1}]")
        last = f'bg{k + 1}'; t += d
    fc.append(f"[{last}]format=yuv420p,trim=0:{total}[vo]")
    ai = len(pngs) + 1
    # sonido del río: un tramo sin voz, ida y vuelta (no hace clic al repetirse)
    fc.append(f"[{ai}:a]atrim={a0}:{a1},asetpts=PTS-STARTPTS,aformat=sample_rates={SR}:channel_layouts=stereo,"
              f"asplit[r1][r2];[r2]areverse[rr];[r1][rr]concat=n=2:v=0:a=1,aloop=loop=-1:size={2 * n},"
              f"atrim=0:{total},afade=t=in:d=0.05,afade=t=out:st={total - 0.8:.3f}:d=0.8[ao]")
    out = f'{tmp}/seg_end.mkv'
    run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-t', f'{total}'] + ENC + [out])
    return out, total


def loudnorm(src, out):
    """Normaliza a -14 LUFS (lo que piden YouTube, TikTok e Instagram), en dos pasadas."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          f"aresample={SR}")
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k',
         '-movflags', '+faststart', out])


def contact_sheet(video, out, every=1.0):
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf',
         f'fps=1/{every},scale=270:480,tile=8x3:padding=6:color=white', '-frames:v', '1', out])


def main(spec_path, out=None):
    spec = json.load(open(spec_path, encoding='utf-8'))
    tmp = P(f"out/shorts/{spec['id']}"); os.makedirs(tmp, exist_ok=True)
    label = spec.get('ai_label', 'Animación hecha con IA')
    segs = [clip_segment(c, tmp, k, label) for k, c in enumerate(spec['clips'])]
    if spec.get('cards'):
        segs.append(cards_segment(spec, tmp))
    lst = f'{tmp}/lista.txt'
    with open(lst, 'w') as fh:
        fh.writelines(f"file '{s}'\n" for s, _ in segs)
    joined = f'{tmp}/junto.mkv'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    out = out or f'{tmp}/short.mp4'
    loudnorm(joined, out)
    contact_sheet(out, f'{tmp}/hoja.jpg')
    print(f"{out}  ({sum(d for _, d in segs):.1f} s)")


if __name__ == '__main__':
    main(*sys.argv[1:])
