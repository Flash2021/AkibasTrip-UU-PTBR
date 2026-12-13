"""Tela de criação (setup.dds, 0B08A053): os rótulos são letras VAZADAS no canal alfa das barras.
Fecha os buracos antigos (alfa=255 + inpaint do RGB) e recorta o texto novo no alfa.
Uso: tex_setup.py analise/texturas_png build/patch previa.png
Obs.: deve rodar DEPOIS do tex_jobs.py (que também edita esta textura) — lê build/patch/0B08A053.bin se existir."""
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims, decode_dxt5, encode_patch, check_dxt5

H = '0B08A053'
ROTULOS = [((20, 14, 700, 66), 'Seu Avatar'),
           ((20, 104, 700, 156), 'Sua Irmã'),
           ((20, 194, 700, 246), 'Personagens')]
FONTE = r'C:\Windows\Fonts\consola.ttf'

def main(src, out, prev):
    orig = open(os.path.join(src, H + '.phyre'), 'rb').read()
    w, h, hdr = dims(orig)
    cur = os.path.join(out, H + '.bin')
    base = open(cur, 'rb').read() if os.path.exists(cur) else orig
    im = ImageOps.flip(decode_dxt5(base[hdr:], w, h))
    a = np.array(im)
    a0 = a.copy()  # estado original (para saber onde há buraco em cada barra)
    DY = 90        # as três barras têm o mesmo padrão de números, deslocadas 90 px
    size = None
    # período horizontal do padrão de números (autocorrelação num trecho sem letra da 1ª barra)
    tira = a0[18:62, 480:700, :3].mean(-1)
    tira = tira - tira.mean()
    PER = max(range(20, 150), key=lambda s: (tira[:, :-s] * tira[:, s:]).mean())
    print('período do padrão', PER)
    for k, ((x0, y0, x1, y1), txt) in enumerate(ROTULOS):
        reg = a[y0:y1, x0:x1]
        alpha = a0[y0:y1, x0:x1, 3]
        holes = (alpha < 250).astype(np.uint8)
        ys, xs = np.nonzero(alpha < 128)
        lx = xs.min(); top = ys.min()
        orig_txt = ['Your Avatar', 'Sister Setup', 'Character Setup'][k]
        pitch = (xs.max() - xs.min()) / (len(orig_txt) - 0.6)
        m = cv2.dilate(holes * 255, np.ones((3, 3), np.uint8), iterations=2) > 0
        # 1) preenche com o pixel equivalente de outra barra, onde lá não há letra
        #    e depois o da mesma barra (ou de outra) deslocado um número inteiro de períodos na horizontal
        fill = np.zeros_like(m)
        fontes = [(j, 0) for j in range(len(ROTULOS)) if j != k]
        fontes += [(j, s * PER) for s in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5) for j in range(len(ROTULOS))]
        for j, sx in fontes:
            sy = (j - k) * DY
            if x0 + sx < 0 or x1 + sx > 1270: continue   # a barra vai de 0 a ~1280
            src_rgb = a0[y0 + sy:y1 + sy, x0 + sx:x1 + sx, :3]
            src_ok = cv2.erode((a0[y0 + sy:y1 + sy, x0 + sx:x1 + sx, 3] >= 250).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            use = m & ~fill & src_ok
            reg[..., :3][use] = src_rgb[use]
            fill |= use
        # 2) o que sobrar, reconstrói
        rest = (m & ~fill).astype(np.uint8) * 255
        if rest.any():
            reg[..., :3] = cv2.inpaint(np.ascontiguousarray(reg[..., :3]), rest, 4, cv2.INPAINT_TELEA)
        reg[..., 3] = np.where(m, 255, alpha)
        # tamanho: altura das maiúsculas da 1ª barra (sem letras com perna), igual para as três
        if size is None:
            cap = ys.max() - ys.min() + 1
            size = 10
            while True:
                f = ImageFont.truetype(FONTE, size + 1)
                bb = f.getbbox('YAS')
                if bb[3] - bb[1] > cap: break
                size += 1
        f = ImageFont.truetype(FONTE, size)
        cov = Image.new('L', (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(cov)
        t0 = f.getbbox('YAS')[1]
        for i, ch in enumerate(txt):
            d.text((lx + i * pitch, top - t0), ch, font=f, fill=255, stroke_width=1, stroke_fill=255)
        c = np.asarray(cov).astype(np.float32) / 255
        reg[..., 3] = (reg[..., 3] * (1 - c)).astype(np.uint8)
        a[y0:y1, x0:x1] = reg
        print(txt, 'tam', size, 'passo', round(pitch, 1), 'preenchido de outra barra', int(fill.sum()), 'reconstruído', int((rest > 0).sum()))
    img = Image.fromarray(a)
    if prev:
        bg = Image.new('RGBA', (700, 260), (60, 60, 90, 255)); bg.alpha_composite(img.crop((0, 0, 700, 260)))
        bg.resize((1400, 520)).convert('RGB').save(prev)
    st = ImageOps.flip(img)
    data, n, chg = encode_patch(st, base[hdr:])
    print('blocos recodificados', n, 'ruins/pior', check_dxt5(st, data, chg))
    open(cur, 'wb').write(orig[:hdr] + data)

if __name__ == '__main__':
    main(*sys.argv[1:4])
