"""Rótulos que pedem tratamento próprio (rodar DEPOIS do tex_jobs.py; parte do build/patch atual):
  - 8D202375: 'Attack' / 'Defence' escritos em arco em volta do emblema -> 'Ataque' / 'Defesa'
  - FFC821D8: 'NEW!' do mapa sobre o disco branco -> 'NOVO!' (reconstrói o disco)
Uso: tex_extra.py analise/texturas_png build/patch pasta_previa"""
import sys, os, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims, decode_dxt5, encode_patch, check_dxt5

FD = os.path.join(os.path.dirname(__file__), 'fontes')
ESC = (16, 16, 16)

def carrega(src, out, h):
    orig = open(os.path.join(src, h + '.phyre'), 'rb').read()
    w, hh, hdr = dims(orig)
    cur = os.path.join(out, h + '.bin')
    base = open(cur, 'rb').read() if os.path.exists(cur) else orig
    return orig, hdr, base, ImageOps.flip(decode_dxt5(base[hdr:], w, hh))

def grava(out, h, orig, hdr, base, im):
    st = ImageOps.flip(im)
    data, n, chg = encode_patch(st, base[hdr:])
    print(h, 'blocos recodificados', n, 'ruins/pior', check_dxt5(st, data, chg))
    open(os.path.join(out, h + '.bin'), 'wb').write(orig[:hdr] + data)

def glifo(ch, f, cor, borda):
    l, t, r, b = f.getbbox(ch, stroke_width=borda)
    g = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).text((2 - l, 2 - t), ch, font=f, fill=cor + (255,), stroke_width=borda, stroke_fill=ESC + (255,))
    return g, f.getlength(ch)

def arco(im, cx, cy, R, ang_ini, ang_fim, r_apaga, txt, cor, fonte, tam, borda=2, trk=0.0, margem=8, cor_velha=None, th_min=-999):
    """apaga o texto antigo (anel r >= r_apaga entre os ângulos) e escreve txt centrado no mesmo arco.
    Ângulo 0 = topo, positivo = sentido horário."""
    a = np.array(im)
    H, W = a.shape[:2]
    y0, y1 = int(cy - R - 40), int(cy + R + 40); x0, x1 = int(cx - R - 40), int(cx + R + 40)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    r = np.hypot(xs - cx, ys - cy); th = np.degrees(np.arctan2(xs - cx, -(ys - cy)))
    sel = (r >= r_apaga) & (r <= R + 30) & (th >= ang_ini - margem) & (th <= ang_fim + margem)
    sub = a[y0:y1, x0:x1]
    sub[sel] = 0
    if cor_velha is not None:
        # pedaços do texto antigo que entram no emblema (r < r_apaga) viram a cor escura do emblema
        perto = np.abs(sub[..., :3].astype(int) - np.array(cor_velha)).max(-1) <= 115
        dentro = (r < r_apaga) & (r >= r_apaga - 12) & (th >= max(ang_ini - margem, th_min)) & (th <= ang_fim + margem) & perto & (sub[..., 3] > 0)
        sub[dentro] = list(ESC) + [255]
    # repinta a borda do emblema sob o texto (sobras do contorno antigo: pontinhos e riscos): miolo + aro escuro
    jan = (th >= max(ang_ini - margem, th_min)) & (th <= ang_fim + margem)
    sub[jan & (r >= r_apaga - 8) & (r <= r_apaga + 1.5)] = [5, 5, 0, 179]   # cor do miolo do emblema
    a[y0:y1, x0:x1] = sub
    im = Image.fromarray(a)
    f = ImageFont.truetype(os.path.join(FD, fonte), tam)
    gl = [glifo(ch, f, cor, borda) for ch in txt]
    total = sum(adv for _, adv in gl) + trk * (len(gl) - 1)
    meio = (ang_ini + ang_fim) / 2
    ang = math.radians(meio) - total / (2 * R)
    for g, adv in gl:
        c = ang + (adv / 2) / R
        px, py = cx + R * math.sin(c), cy - R * math.cos(c)
        gr = g.rotate(-math.degrees(c), expand=True, resample=Image.BICUBIC)
        im.alpha_composite(gr, (int(round(px - gr.width / 2)), int(round(py - gr.height / 2))))
        ang += (adv + trk) / R
    # fecha a fresta transparente entre o emblema e o contorno das letras novas (aparecia como risco claro)
    a = np.array(im)
    sub = a[y0:y1, x0:x1]
    banda = (r >= r_apaga - 3) & (r <= r_apaga + 1.5) & (th >= ang_ini - margem) & (th <= ang_fim + margem) & (sub[..., 3] < 170)
    sub[banda] = list(ESC) + [200]
    a[y0:y1, x0:x1] = sub
    im = Image.fromarray(a)
    span = math.degrees(total / R)
    print(f'  {txt}: arco {meio - span / 2:.0f}..{meio + span / 2:.0f} graus (original {ang_ini}..{ang_fim})')
    return im

def mapa_novo(im, src_png):
    """NEW! do mapa: refaz o disco claro na faixa do texto e escreve NOVO! com degradê verde e contorno escuro."""
    a = np.array(im).astype(np.int16)
    og = np.asarray(Image.open(src_png).convert('RGBA')).astype(np.int16)
    bx0, by0, bx1, by1 = 1928, 133, 2016, 163          # faixa do texto (com contorno)
    # disco: centro/raio pelas bordas de alfa fora da faixa
    pts = []
    for y in list(range(104, 126)) + list(range(160, 176)):
        row = og[y, 1925:2025, 3]
        xs = np.nonzero(row > 128)[0]
        if len(xs): pts += [(1925 + xs[0], y), (1925 + xs[-1], y)]
    P = np.array(pts, float)
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; b = (P ** 2).sum(1)
    cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]; R = math.sqrt(c + cx * cx + cy * cy)
    # cor do disco logo acima/abaixo da faixa (o centro do disco é um pouco mais claro e deixava um risco)
    disco = np.concatenate([og[by0 - 4:by0, bx0 + 20:bx1 - 20, :3].reshape(-1, 3), og[by1:by1 + 4, bx0 + 20:bx1 - 20, :3].reshape(-1, 3)])
    cor_disco = np.median(disco[disco.min(1) > 200], axis=0)
    # perfil vertical do verde (linhas do preenchimento)
    prof = []
    for y in range(139, 158):                          # só as linhas do preenchimento verde
        row = og[y, bx0:bx1]
        g = row[(row[:, 1] > 120) & (row[:, 1] - row[:, 0] > 30) & (row[:, 3] > 200)][:, :3]
        if len(g) > 2: prof.append(g.mean(0))
    ys, xs = np.mgrid[by0:by1, bx0:bx1]
    dentro = np.hypot(xs - cx, ys - cy) <= R - 0.5
    reg = a[by0:by1, bx0:bx1]
    reg[dentro] = list(cor_disco) + [255]
    reg[~dentro] = 0
    a[by0:by1, bx0:bx1] = reg
    im = Image.fromarray(a.astype(np.uint8))
    # texto
    f = ImageFont.truetype(os.path.join(FD, 'RussoOne.ttf'), 30)
    txt = 'NOVO!'
    l, t, r, b = f.getbbox(txt, stroke_width=3)
    lay = Image.new('RGBA', (r - l + 6, b - t + 6), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((3 - l, 3 - t), txt, font=f, fill=(255, 0, 255, 255), stroke_width=3, stroke_fill=ESC + (255,))
    m = Image.new('L', lay.size, 0)
    ImageDraw.Draw(m).text((3 - l, 3 - t), txt, font=f, fill=255)
    G = np.zeros((lay.height, lay.width, 4), np.uint8); G[..., 3] = 255
    rows = np.nonzero(np.asarray(m).max(1) > 128)[0]
    for y in range(lay.height):
        k = min(1, max(0, (y - rows[0]) / max(1, rows[-1] - rows[0])))
        G[y, :, :3] = prof[min(len(prof) - 1, int(k * (len(prof) - 1)))]
    lay.paste(Image.fromarray(G), mask=m)
    lay = lay.crop(lay.getbbox())
    s = min((bx1 - bx0) / lay.width, (by1 - by0) / lay.height)
    lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    im.alpha_composite(lay, (int(bx0 + (bx1 - bx0 - lay.width) / 2), int(by0 + (by1 - by0 - lay.height) / 2)))
    print(f'  NOVO! do mapa: disco centro ({cx:.1f},{cy:.1f}) raio {R:.1f}, texto {lay.size}')
    return im

def main(src, out, prev):
    os.makedirs(prev, exist_ok=True)
    h = '8D202375'
    orig, hdr, base, im = carrega(src, out, h)
    im = arco(im, 1912.7, 3061.9, 56, -84, 26, 47, 'Defesa', (247, 247, 57), 'RussoOne.ttf', 19, trk=1, cor_velha=(247, 247, 57))
    im = arco(im, 1029.5, 3125, 52, -8, 80, 43, 'Ataque', (222, 28, 115), 'RussoOne.ttf', 19, trk=1, cor_velha=(222, 28, 115), th_min=-4)
    # caquinho do contorno do 'A' antigo à esquerda (fora da margem do arco); r >= 52 não pega a mão rosa
    a = np.array(im); ys, xs = np.mgrid[3040:3100, 990:1030]
    rr = np.hypot(xs - 1029.5, ys - 3125); tt = np.degrees(np.arctan2(xs - 1029.5, -(ys - 3125)))
    s = ((rr >= 52) & (rr <= 75) & (tt >= -24) & (tt < -15)) | ((rr >= 48) & (rr <= 58) & (tt >= -16.5) & (tt < -12)) | ((xs >= 1011) & (xs <= 1019) & (ys >= 3070) & (ys <= 3081) & (rr >= 48))
    sub = a[3040:3100, 990:1030]; sub[s] = 0; im = Image.fromarray(a)
    for nm, bx in (('defesa', (1830, 2980, 1970, 3085)), ('ataque', (950, 3025, 1105, 3140))):
        c = im.crop(bx); bg = Image.new('RGBA', c.size, (60, 60, 90, 255)); bg.alpha_composite(c)
        bg.resize((c.width * 4, c.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(prev, f'arco_{nm}.png'))
    grava(out, h, orig, hdr, base, im)
    h = 'FFC821D8'
    orig, hdr, base, im = carrega(src, out, h)
    im = mapa_novo(im, glob.glob(os.path.join(src, h + '_*.png'))[0])
    c = im.crop((1915, 90, 2030, 185)); bg = Image.new('RGBA', c.size, (60, 60, 90, 255)); bg.alpha_composite(c)
    bg.resize((c.width * 4, c.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(prev, 'mapa_novo.png'))
    grava(out, h, orig, hdr, base, im)

if __name__ == '__main__':
    main(*sys.argv[1:4])
