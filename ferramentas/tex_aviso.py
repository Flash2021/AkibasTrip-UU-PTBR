"""Traduz a tela de aviso (title_warning, 5BA46A6F): apaga o texto sobre o céu com inpainting (OpenCV)
e escreve o português centralizado na mesma cor/tamanho. A arte fica girada 90° no atlas.
Uso: tex_aviso.py analise/texturas_png build/patch previa.png"""
import sys, os, glob, io
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims

FD = os.path.join(os.path.dirname(__file__), 'fontes')
H = '5BA46A6F'
AVISO = '<AVISO>'
P1 = ["Os prédios e monumentos",
      "do jogo AKIBA'S TRIP",
      "foram baseados na região de Akihabara",
      "entre o outono de 2012 e o verão de 2013."]
P2 = ["Pirataria de software é crime!",
      "A transmissão não autorizada de jogos",
      "pela internet (seja upload ou download)",
      "prejudica distribuidoras, desenvolvedoras,",
      "o pessoal do bufê, os pais do pessoal",
      "do bufê e a sua própria",
      "alma imortal.",
      "",
      "E ainda vamos mandar capangas atrás de você."]

def textmask(rgb, box):
    x0, y0, x1, y1 = box
    sub = rgb[y0:y1, x0:x1].astype(np.int16)
    lum = (sub[..., 0] * 3 + sub[..., 1] * 6 + sub[..., 2]) // 10
    bg = cv2.medianBlur(lum.astype(np.uint8), 15).astype(np.int16)
    m = ((bg - lum) > 18).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    full = np.zeros(rgb.shape[:2], np.uint8); full[y0:y1, x0:x1] = m
    return full

def main(src, out, prev):
    png = glob.glob(os.path.join(src, H + '_*.png'))[0]
    atlas = Image.open(png).convert('RGBA')
    art = atlas.crop((0, 0, 1460, 1280)).rotate(90, expand=True)  # 1280 x 1460, texto na horizontal
    a = np.array(art)
    rgb = np.ascontiguousarray(a[..., :3])
    # áreas: (faixa amarela, bloco de texto) de cada painel
    panels = [((300, 130, 980, 198), (300, 300, 990, 520), P1),
              ((300, 860, 980, 928), (330, 950, 960, 1400), P2)]
    mask = np.zeros(rgb.shape[:2], np.uint8)
    for band, txt, _ in panels:
        mask |= textmask(rgb, txt)
        # faixa: tudo que não é amarelo vira máscara
        bx0, by0, bx1, by1 = band
        s = rgb[by0:by1, bx0:bx1].astype(np.int16)
        nonyel = ((s[..., 2] > 90) | (s[..., 0] < 180)).astype(np.uint8) * 255
        # só as linhas internas da faixa (bordas escuras da faixa ficam)
        inner = np.zeros_like(nonyel); inner[6:-6, :] = nonyel[6:-6, :]
        inner = cv2.dilate(inner, np.ones((3, 3), np.uint8), iterations=1)
        mask[by0:by1, bx0:bx1] |= inner
    clean = cv2.inpaint(rgb, mask, 5, cv2.INPAINT_TELEA)
    a[..., :3] = clean
    img = Image.fromarray(a)
    d = ImageDraw.Draw(img)
    tcol = (40, 40, 48, 255)
    f = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 27)
    fb = ImageFont.truetype(os.path.join(FD, 'Michroma.ttf'), 38)
    for (band, txt, lines) in panels:
        bx0, by0, bx1, by1 = band
        # título da faixa com espaçamento
        trk = 8
        w = sum(fb.getlength(c) for c in AVISO) + trk * (len(AVISO) - 1)
        x = 640 - w / 2
        tb = fb.getbbox('NOTICE')
        y = (by0 + by1) / 2 - (tb[1] + tb[3]) / 2
        for c in AVISO:
            d.text((x, y), c, font=fb, fill=(64, 64, 64, 255), stroke_width=1, stroke_fill=(64, 64, 64, 255)); x += fb.getlength(c) + trk
        # bloco de texto centralizado
        lh = 46
        y = txt[1] + 20
        for ln in lines:
            if ln:
                w = f.getlength(ln)
                d.text((640 - w / 2, y), ln, font=f, fill=tcol)
            y += lh
    art2 = img.rotate(-90, expand=True)
    atlas.paste(art2, (0, 0))
    if prev:
        (img.convert('RGB') if prev.endswith('.png') else img.convert('RGB').resize((640, 730))).save(prev)
    b = open(os.path.join(src, H + '.phyre'), 'rb').read()
    w, hh, hdr = dims(b)
    from phyre_tex import encode_patch, check_dxt5
    st = ImageOps.flip(atlas); data, nblk, chg = encode_patch(st, b[hdr:])
    print('blocos recodificados', nblk, 'ruins/pior', check_dxt5(st, data, chg))
    open(os.path.join(out, H + '.bin'), 'wb').write(b[:hdr] + data)
    print('ok')

if __name__ == '__main__':
    main(*sys.argv[1:4])
