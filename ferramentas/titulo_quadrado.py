"""Monta 'OPÇÕES' reaproveitando os glifos originais do título OPTIONS (fonte quadrada do jogo).
Glifos O, P, S originais; C e E derivados do O/P; til e cedilha desenhados no mesmo traço.
Uso: titulo_quadrado.py original_desvirado.png saida_desvirada.png"""
import sys
from PIL import Image, ImageDraw

src, dst = sys.argv[1:3]
im = Image.open(src).convert('RGBA')
X0, Y0, X1, Y1 = 0, 721, 252, 768          # caixa do título (imagem desvirada)
reg = im.crop((X0, Y0, X1, Y1))
a = reg.split()[3]
W, H = reg.size
cols = [any(a.getpixel((x, y)) > 40 for y in range(H)) for x in range(W)]
segs, s = [], None
for x, c in enumerate(cols + [False]):
    if c and s is None: s = x
    if not c and s is not None: segs.append((s, x)); s = None
rows = [y for y in range(H) if any(a.getpixel((x, y)) > 40 for x in range(W))]
top, bot = rows[0], rows[-1] + 1
g = {k: reg.crop((segs[i][0], top, segs[i][1], bot)) for k, i in (('O', 0), ('P', 1), ('T', 2), ('S', 6))}
col = max((p for p in reg.getdata() if p[3] > 200), key=lambda p: (p[3], p))  # cor do traço
col = (178, 182, 60, 255)
gw, gh = g['O'].size
sw = 6   # largura do traço vertical
bh = 5   # altura do traço horizontal

def clear(img, box):
    ImageDraw.Draw(img).rectangle(box, fill=(0, 0, 0, 0))

# C = O sem a haste direita do meio (fica um toco em cima, como no S)
C = g['O'].copy(); clear(C, (gw - sw - 1, bh + 6, gw, gh - bh - 7))
# E = O sem haste direita + barra do meio (da altura da barra do P)
E = g['O'].copy(); clear(E, (gw - sw - 1, bh, gw, gh - bh - 1))
pa = g['P'].split()[3]
mid = [y for y in range(gh // 3, gh - bh) if sum(pa.getpixel((x, y)) > 128 for x in range(gw)) > gw * 0.6]
ImageDraw.Draw(E).rectangle((0, mid[0], int(gw * 0.85), mid[-1]), fill=col)
# limpa canto chanfrado do O em baixo à direita do E e completa a barra inferior reta
ImageDraw.Draw(E).rectangle((sw - 2, gh - bh, gw - 1, gh - 1), fill=col)
ImageDraw.Draw(E).rectangle((sw - 2, 0, gw - 1, bh - 1), fill=col)

CAP = 31  # altura reduzida para caber til e cedilha
def fit(img): return img.resize((img.width, CAP), Image.LANCZOS)
glyphs = {'O': fit(g['O']), 'P': fit(g['P']), 'C': fit(C), 'E': fit(E), 'S': fit(g['S'])}

def tilde(w):
    # til quadrado: baixo-alto-baixo-alto, traço de 3px
    t = Image.new('RGBA', (w, 6), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    x0 = (w - 24) // 2
    d.rectangle((x0, 3, x0 + 5, 5), fill=col); d.rectangle((x0 + 3, 0, x0 + 11, 2), fill=col)
    d.rectangle((x0 + 3, 0, x0 + 5, 5), fill=col)
    d.rectangle((x0 + 9, 3, x0 + 20, 5), fill=col); d.rectangle((x0 + 9, 0, x0 + 11, 5), fill=col)
    d.rectangle((x0 + 18, 0, x0 + 23, 2), fill=col); d.rectangle((x0 + 18, 0, x0 + 20, 5), fill=col)
    return t
def cedilha(w):
    # cedilha quadrada: toco no centro + gancho para a direita e de volta
    t = Image.new('RGBA', (w, 6), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    cx = w // 2
    d.rectangle((cx - 1, 0, cx + 2, 2), fill=col)
    d.rectangle((cx - 1, 1, cx + 6, 2), fill=col)
    d.rectangle((cx + 4, 1, cx + 6, 5), fill=col)
    d.rectangle((cx - 4, 4, cx + 6, 5), fill=col)
    return t

text = ['O', 'P', 'Ç', 'Õ', 'E', 'S']
gap = segs[1][0] - segs[0][1]
ytop = Y1 - 7 - CAP     # base fica 1px acima da original (rodapé para a cedilha)
im.paste((0, 0, 0, 0), (X0, Y0, X1, Y1))
x = X0 + segs[0][0]
for ch in text:
    base = {'Ç': 'C', 'Õ': 'O'}.get(ch, ch)
    gl = glyphs[base]
    im.alpha_composite(gl, (x, ytop))
    if ch == 'Õ': im.alpha_composite(tilde(gl.width), (x, ytop - 8))
    if ch == 'Ç': im.alpha_composite(cedilha(gl.width), (x, ytop + CAP + 1))
    x += gl.width + gap
im.save(dst)
print('largura usada', x - gap - X0, 'de', X1 - X0, 'topo', ytop, 'til em', ytop - 7)
