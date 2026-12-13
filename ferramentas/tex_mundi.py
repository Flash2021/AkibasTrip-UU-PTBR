"""Mapa-múndi (F25F989E): nomes de rua minúsculos (texto em blocos 2x2 sobre uma caixinha lisa).
1) reconstrói a rua na área do texto antigo copiando o próprio padrão da rua (deslocamento horizontal
   escolhido pelo menor erro na borda); 2) desenha a caixinha lisa e o texto novo em meia resolução,
   ampliado 2x sem suavizar (mesmo aspecto em blocos do original).
Uso: tex_mundi.py analise/texturas_png build/patch pasta_previa"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims, encode_patch, check_dxt5

H = 'F25F989E'
# (caixa do texto antigo x0,y0,x1,y1 ; texto novo)
RUAS = [((414, 573, 508, 601), 'Avenida Central'),
        ((410, 1268, 518, 1296), 'Avenida Showa')]
FONTE = r'C:\Windows\Fonts\bahnschrift.ttf'

def reconstroi(a, box, pad=3):
    x0, y0, x1, y1 = box
    best = None
    for s in list(range(-176, 0, 1)) + list(range(1, 177, 1)):
        if x0 - pad + s < 0 or x1 + pad + s > a.shape[1]: continue
        if abs(s) < (x1 - x0) + 2 * pad: continue          # a fonte não pode encostar no texto
        # erro na moldura em volta da caixa
        ring = np.ones((y1 - y0 + 2 * pad, x1 - x0 + 2 * pad), bool); ring[pad:-pad, pad:-pad] = False
        dst = a[y0 - pad:y1 + pad, x0 - pad:x1 + pad, :3]
        src = a[y0 - pad:y1 + pad, x0 - pad + s:x1 + pad + s, :3]
        e = np.abs(dst - src)[ring].mean()
        if best is None or e < best[0]: best = (e, s)
    e, s = best
    a[y0:y1, x0:x1] = a[y0:y1, x0 + s:x1 + s]
    return e, s

def main(src, out, prev):
    png = glob.glob(os.path.join(src, H + '_*.png'))[0]
    orig = np.asarray(Image.open(png).convert('RGBA')).astype(np.int16)
    a = orig.copy()
    os.makedirs(prev, exist_ok=True)
    for (x0, y0, x1, y1), txt in RUAS:
        o = orig[y0:y1, x0:x1, :3]
        lum = o.mean(2)
        ink = o[lum < 95].mean(0)                                # cor da letra (miolo)
        flat = np.median(o[(lum > 200) & (lum < 212)], axis=0)  # cor da caixinha lisa
        e, s = reconstroi(a, (x0, y0, x1, y1))
        # texto em meia resolução: altura de maiúscula 10 px (20 px no atlas)
        f = ImageFont.truetype(FONTE, 14)
        f.set_variation_by_axes([700, 75])
        size = 8
        while True:
            g = ImageFont.truetype(FONTE, size + 1); g.set_variation_by_axes([700, 75])
            bb = g.getbbox('MS')
            if bb[3] - bb[1] > 10: break
            size += 1
        f = ImageFont.truetype(FONTE, size); f.set_variation_by_axes([700, 75])
        bb = f.getbbox(txt)
        w, h = bb[2] - bb[0] + 1, f.getbbox('MS')[3] - f.getbbox('MS')[1]
        lay = Image.new('L', (w + 2, 14), 0)
        ImageDraw.Draw(lay).text((1 - bb[0], 1 - f.getbbox('MS')[1]), txt, font=f, fill=255)
        lay = lay.resize((int(lay.width * 0.84), lay.height), Image.LANCZOS)   # o original é mais apertado
        cov = np.asarray(lay.resize((lay.width * 2, lay.height * 2), Image.NEAREST)).astype(np.float32) / 255
        # posição: centralizado no texto antigo, topo da maiúscula igual (2 px abaixo do topo da caixa + 1)
        cx = (x0 + x1) / 2
        tx = int(round(cx - cov.shape[1] / 2)); ty = y0 + 1
        # caixinha lisa atrás (texto + margem 2 px)
        bx0, bx1 = tx - 2, tx + cov.shape[1] + 2
        by0, by1 = y0 + 1, y0 + 1 + 2 * (h + 2) + 2
        a[by0:by1, bx0:bx1, :3] = flat
        rng = np.random.default_rng(1)
        var = rng.integers(-12, 13, size=(cov.shape[0] // 2, cov.shape[1] // 2)).repeat(2, 0).repeat(2, 1)[..., None]
        reg = a[ty:ty + cov.shape[0], tx:tx + cov.shape[1], :3].astype(np.float32)
        c = cov[..., None]
        newv = reg * (1 - c) + np.clip(ink + var, 0, 255) * c
        a[ty:ty + cov.shape[0], tx:tx + cov.shape[1], :3] = newv.astype(np.int16)
        print(txt, 'fonte', size, 'texto', (tx, ty, tx + cov.shape[1], ty + cov.shape[0]), 'caixa', (bx0, by0, bx1, by1),
              'fundo copiado de', s, 'erro borda', round(float(e), 1))
        for nm, arr in (('ORIGINAL', orig), ('PTBR', a)):
            c2 = Image.fromarray(arr[y0 - 30:y1 + 30, 300:660].astype(np.uint8))
            c2.resize((c2.width * 4, c2.height * 4), Image.NEAREST).convert('RGB').save(
                os.path.join(prev, f"zoom_{txt.replace(' ', '_')}_{nm}.png"))
    img = Image.fromarray(a.astype(np.uint8))
    Image.composite(img, Image.new('RGBA', img.size, (255, 255, 255, 255)), img).convert('RGB').save(
        os.path.join(prev, 'mapa_mundi_PTBR_fundo_branco.png'))
    b = open(os.path.join(src, H + '.phyre'), 'rb').read()
    w, hh, hdr = dims(b)
    st = ImageOps.flip(img)
    data, n, chg = encode_patch(st, b[hdr:])
    print('blocos recodificados', n, 'ruins/pior', check_dxt5(st, data, chg))
    open(os.path.join(out, H + '.bin'), 'wb').write(b[:hdr] + data)

if __name__ == '__main__':
    main(*sys.argv[1:4])
