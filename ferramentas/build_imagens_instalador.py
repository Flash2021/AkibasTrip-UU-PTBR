r"""Gera as imagens do instalador em instalador\imagens\ a partir da arte da Steam (cache da biblioteca, app 333980):
 - wizard.bmp: painel lateral (boas-vindas/final), proporção 164x314
 - wizard_pequena.bmp: logo no canto das demais telas
 - creditos.bmp: faixa de créditos azul-marinho + dourado (mesma do Cavern of Dreams)"""
import os, shutil
from PIL import Image, ImageFilter, ImageDraw
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(P, 'instalador', 'imagens'); os.makedirs(D, exist_ok=True)
C = r'C:\Program Files (x86)\Steam\appcache\librarycache\333980'
for n in ('library_600x900.jpg', 'logo.png'):          # guarda cópia no projeto
    if os.path.exists(os.path.join(C, n)): shutil.copyfile(os.path.join(C, n), os.path.join(D, n))
cap = Image.open(os.path.join(D, 'library_600x900.jpg')).convert('RGB')
W, H = 410, 785
fundo = cap.resize((round(cap.width * H / cap.height), H), Image.LANCZOS)
x = (fundo.width - W) // 2
fundo = fundo.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(16))
fundo = Image.blend(fundo, Image.new('RGB', fundo.size, (8, 14, 40)), 0.25)
c = cap.resize((W, round(cap.height * W / cap.width)), Image.LANCZOS)
m = Image.new('L', c.size, 255); d = ImageDraw.Draw(m)
for i in range(60): d.line((0, i, c.width, i), fill=round(255 * i / 60))   # funde a borda de cima
fundo.paste(c, (0, H - c.height), m)
fundo.save(os.path.join(D, 'wizard.bmp'))
logo = Image.open(os.path.join(D, 'logo.png')).convert('RGBA')
lado = 260
peq = Image.new('RGBA', (lado, lado), (255, 255, 255, 255))
lg = logo.resize((lado - 10, round(logo.height * (lado - 10) / logo.width)), Image.LANCZOS)
peq.alpha_composite(lg, (5, (lado - lg.height) // 2))
peq.convert('RGB').resize((138, 138), Image.LANCZOS).save(os.path.join(D, 'wizard_pequena.bmp'))
# creditos.bmp: faixa de créditos padrão (gerada por ferramentas/build_creditos.py do projeto Cavern of Dreams PT-BR); já está em instalador/imagens
print('ok')
