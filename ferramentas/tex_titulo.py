"""Substitui um título dentro de um atlas PNG (já desvirado ou não) apagando a caixa e escrevendo o texto novo
na mesma cor, ajustado à caixa. A imagem do jogo é armazenada de cabeça para baixo: use --flip.
Uso: tex_titulo.py entrada.png saida.png x0 y0 x1 y1 "TEXTO" [--flip] [--font arquivo.ttf]
(coordenadas na imagem como o jogo a vê, isto é, já desvirada)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

args = sys.argv[1:]
flip = '--flip' in args
font = r'C:\Windows\Fonts\bahnschrift.ttf'
if '--font' in args:
    font = args[args.index('--font') + 1]
args = [a for a in args if not a.startswith('--') and a != font]
src, dst, x0, y0, x1, y1, txt = args[0], args[1], *map(int, args[2:6]), args[6]
im = Image.open(src).convert('RGBA')
if flip: im = ImageOps.flip(im)
box = im.crop((x0, y0, x1, y1))
# cor dominante dos pixels opacos
px = [p for p in box.getdata() if p[3] > 200]
col = max(set(px), key=px.count) if px else (255, 255, 255, 255)
# apaga
im.paste((0, 0, 0, 0), (x0, y0, x1, y1))
W, H = x1 - x0, y1 - y0
size = H * 2
while size > 6:
    f = ImageFont.truetype(font, size)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    l, t, r, b = f.getbbox(txt)
    if r - l <= W and b - t <= H: break
    size -= 1
layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
d.text((x0 - l, y0 + (H - (b - t)) // 2 - t), txt, font=f, fill=col)
im = Image.alpha_composite(im, layer)
if flip: im = ImageOps.flip(im)
im.save(dst)
print('fonte', size, 'cor', col, 'largura', r - l, '/', W)
