"""Retoques finais nas texturas (rodar DEPOIS de tex_jobs/tex_setup/tex_extra; lê e regrava build/patch):
  - DD70B4FB 'Style' branco com brilho -> 'Estilo' redesenhado; brilho copiado do original (perfil por distância)
  - DD70B4FB 'Style' laranja: tira a ponta do 'y' que sobrou embaixo
  - 1A7E4C99 'EDITOR VISUAL': brilho refeito com o perfil do original (estava forte demais)
  - 8D202375 'Bônus de EXP': devolve o anel do círculo cortado; tira sobras do quadro verde antigo
  - 8D202375 / 4B5DFAEB 'RESULTADO DA ANÁLISE': tira pontinhos amarelos que sobraram de 'EQUIPMENT'
  - FFC821D8 'Aqui': tira o risco do contorno de 'Here'
Regra geral das sobras: só apaga pixel que continua IGUAL ao original (não toca no texto novo).
Coordenadas na orientação do jogo (como analise/texturas_png).
Uso: tex_retoques.py analise/texturas_png build/patch pasta_previa"""
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims, decode_dxt5, encode_patch, check_dxt5

FD = os.path.join(os.path.dirname(__file__), 'fontes')

def carrega(src, out, h):
    orig = open(os.path.join(src, h + '.phyre'), 'rb').read()
    w, hh, hdr = dims(orig)
    cur = os.path.join(out, h + '.bin')
    base = open(cur, 'rb').read() if os.path.exists(cur) else orig
    O = np.array(ImageOps.flip(decode_dxt5(orig[hdr:], w, hh)))
    A = np.array(ImageOps.flip(decode_dxt5(base[hdr:], w, hh)))
    return orig, hdr, base, O, A

def grava(out, h, orig, hdr, base, A):
    st = ImageOps.flip(Image.fromarray(A))
    data, n, chg = encode_patch(st, base[hdr:])
    print(h, 'blocos recodificados', n, 'ruins/pior', check_dxt5(st, data, chg))
    open(os.path.join(out, h + '.bin'), 'wb').write(orig[:hdr] + data)

def igual(O, A, tol=10):
    return np.abs(O.astype(int) - A.astype(int)).max(-1) <= tol

def sobra(O, A, box, cond, area_max=None):
    """apaga (transparente) pixels na caixa que não mudaram e satisfazem cond(O); com area_max, só componentes pequenos"""
    x0, y0, x1, y1 = box
    o, a = O[y0:y1, x0:x1], A[y0:y1, x0:x1]
    m = igual(o, a) & (o[..., 3] > 0) & cond(o.astype(int))
    if area_max:
        # pedaço solto = componente da cor no estado ATUAL que é pequeno e está todo igual ao original
        # (as letras novas sempre têm pixels que mudaram, então nunca entram)
        cur = (a[..., 3] > 0) & cond(a.astype(int))
        n, lab, st, _ = cv2.connectedComponentsWithStats(cur.astype(np.uint8), connectivity=8)
        mudou = np.bincount(lab[cur & ~igual(o, a)].ravel(), minlength=n)
        ok = np.zeros(n, bool); ok[1:] = (st[1:, cv2.CC_STAT_AREA] <= area_max) & (mudou[1:] == 0)
        m = ok[lab] & cur
    a[m] = 0
    return int(m.sum())

def perfil(rgba, core, maxd=18):
    """alfa e cor médios do brilho do original em função da distância até a letra"""
    d = cv2.distanceTransform((~core).astype(np.uint8), cv2.DIST_L2, 5)
    al, rgb = np.zeros(maxd + 1), np.zeros((maxd + 1, 3))
    for k in range(1, maxd + 1):
        s = (~core) & (d > k - 0.5) & (d <= k + 0.5)
        if s.sum() == 0: continue
        w = rgba[s, 3].astype(float)
        al[k] = w.mean()
        rgb[k] = (rgba[s, :3] * w[:, None]).sum(0) / max(w.sum(), 1)
    al[0] = 255; rgb[0] = rgb[1]
    return al, rgb

def aplica_brilho(H, W, core, cobertura, cor_letra, al, rgb):
    """camada: brilho pelo perfil + letras (cobertura 0..1) por cima"""
    d = cv2.distanceTransform((~core).astype(np.uint8), cv2.DIST_L2, 5)
    di = np.clip(d, 0, len(al) - 1)
    k0 = np.floor(di).astype(int); k1 = np.minimum(k0 + 1, len(al) - 1); t = di - k0
    ga = al[k0] * (1 - t) + al[k1] * t
    gc = rgb[k0] * (1 - t)[..., None] + rgb[k1] * t[..., None]
    ga[d > len(al) - 1.5] = 0
    out = np.zeros((H, W, 4), float)
    # letras sobre o brilho (alpha composite)
    ca = cobertura; ba = ga / 255
    oa = ca + ba * (1 - ca)
    oc = (np.array(cor_letra)[None, None] * ca[..., None] + gc * (ba * (1 - ca))[..., None]) / np.maximum(oa, 1e-6)[..., None]
    out[..., :3] = oc; out[..., 3] = oa * 255
    return np.clip(out, 0, 255).astype(np.uint8)

def estilo_branco(O, A):
    x0, y0, x1, y1 = 911, 0, 1100, 96     # à esquerda de 911 fica o colchete branco
    o = O[y0:y1, x0:x1]
    core = (o[..., 3] >= 250) & (o[..., :3].min(-1) >= 245)
    core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    ys, xs = np.nonzero(core)
    lx = xs.min()
    # 'S' = primeiras colunas: dá altura (topo e base)
    sc = core[:, lx:lx + 18]
    sy = np.nonzero(sc.any(1))[0]; top, base = sy.min(), sy.max()
    al, rgb = perfil(o, core)
    print(f'  Style original: x {x0 + lx}, topo {top}, base {base}, brilho alfa d1..8 {np.round(al[1:9]).astype(int).tolist()}')
    alvo = base - top + 1
    f = None; size = 20
    while True:
        g = ImageFont.truetype(r'C:\Windows\Fonts\verdanab.ttf', size + 1)
        b = g.getbbox('E')
        if b[3] - b[1] > alvo - 1: break
        size += 1
    f = ImageFont.truetype(r'C:\Windows\Fonts\verdanab.ttf', size)
    txt = 'Estilo'
    l, t, r, b = f.getbbox(txt)
    lay = Image.new('L', (r - l + 4, b - t + 4), 0)
    ImageDraw.Draw(lay).text((2 - l, 2 - f.getbbox('E')[1]), txt, font=f, fill=255)
    lay = lay.crop(lay.getbbox())
    maxw = (1092 - x0) - lx
    sx = 1.0
    if lay.width > maxw:
        sx = maxw / lay.width
        lay = lay.resize((maxw, lay.height), Image.LANCZOS)
    cov = np.zeros((y1 - y0, x1 - x0))
    L = np.asarray(lay) / 255.0
    cov[top:top + L.shape[0], lx:lx + L.shape[1]] = L[:y1 - y0 - top]
    camada = aplica_brilho(y1 - y0, x1 - x0, cov > 0.5, cov, (255, 255, 255), al, rgb)
    A[y0:y1, x0:x1] = camada
    print(f'  Estilo: verdanab {size}, largura {lay.width} (escala x {sx:.2f})')

def editor_visual(O, A):
    x0, y0, x1, y1 = 905, 150, 1500, 245
    o, a = O[y0:y1, x0:x1], A[y0:y1, x0:x1].astype(float)
    core_o = (o[..., 3] >= 200) & (o[..., :3].max(-1) <= 60)
    al, rgb = perfil(o, core_o)
    print(f'  VISUAL EDITOR original: brilho alfa d1..8 {np.round(al[1:9]).astype(int).tolist()}')
    lum = a[..., :3].mean(-1)
    cov = np.clip(1 - lum / 255, 0, 1) * (a[..., 3] / 255)
    # letras novas só dentro da caixa do texto (fora dela: barra vertical à direita e faixa escura em cima)
    dentro = np.zeros(cov.shape, bool); dentro[160 - y0:240 - y0, 920 - x0:1486 - x0] = True
    cov = cov * dentro
    core = cov > 0.5
    # só mexe perto das letras novas
    perto = (cv2.distanceTransform((~core).astype(np.uint8), cv2.DIST_L2, 5) <= len(al)) & dentro
    camada = aplica_brilho(y1 - y0, x1 - x0, core, cov, (0, 0, 0), al, rgb)
    reg = A[y0:y1, x0:x1]
    reg[perto] = camada[perto]

def brilho_claro(O, A, box, nome):
    """texto branco sobre a tarja preta opaca: põe o brilho do original (perfil por distância) em volta das letras novas"""
    x0, y0, x1, y1 = box
    o, a = O[y0:y1, x0:x1], A[y0:y1, x0:x1].astype(float)
    core_o = (o[..., 3] >= 200) & (o[..., :3].min(-1) >= 235)
    # o brilho do original é claridade sobre o preto: mede a luminância (não o alfa) por distância
    lum_o = o[..., :3].mean(-1)[..., None].repeat(3, -1)
    o2 = np.concatenate([np.full(o.shape[:2] + (3,), 255.0), lum_o[..., :1]], -1)
    al, rgb = perfil(o2, core_o, maxd=8)
    lum = a[..., :3].mean(-1)
    cov = np.clip((lum - 30) / 210, 0, 1) * (a[..., 3] / 255)
    core = cov > 0.6
    camada = aplica_brilho(y1 - y0, x1 - x0, core, cov, (255, 255, 255), al, rgb).astype(float)
    ca = camada[..., 3:] / 255
    # só sobre a tarja preta (não aumenta a tarja nem pinta fora dela)
    tarja = (a[..., 3] > 240)[..., None]
    a[..., :3] = np.where(tarja, camada[..., :3] * ca + a[..., :3] * (1 - ca), a[..., :3])
    A[y0:y1, x0:x1] = np.clip(a, 0, 255).astype(np.uint8)
    print(f'  {nome}: brilho do original alfa d1..5 {np.round(al[1:6]).astype(int).tolist()}')

def analisando(O, A, busca, nome):
    """'ANALYZING' (letra itálica quadrada, branca, com brilho cinza sobre tarja preta) -> 'ANALISANDO' no mesmo estilo:
    Quantico Bold Italic na altura/largura do original + brilho medido do original (claridade por distância)."""
    x0, y0, x1, y1 = busca
    o = O[y0:y1, x0:x1].astype(float)
    core_o = (o[..., 3] >= 200) & (o[..., :3].min(-1) >= 235)
    # só as letras (o pontinho '.' depois do texto fica de fora e não é mexido)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core_o.astype(np.uint8), connectivity=8)
    letras = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 12])
    ys, xs = np.nonzero(letras)
    top, bot, lx, rx = ys.min(), ys.max(), xs.min(), xs.max()
    lum_o = o[..., :3].mean(-1)
    o2 = np.concatenate([np.full(o.shape[:2] + (3,), 255.0), lum_o[..., None]], -1)
    al, rgb = perfil(o2, core_o, maxd=10)
    # limpa a área do texto (fica só a tarja preta)
    a = A[y0:y1, x0:x1].astype(float)
    m = np.zeros(core_o.shape, bool); m[max(0, top - 8):bot + 9, max(0, lx - 8):rx + 4] = True
    m &= a[..., 3] > 240
    a[m, :3] = 0
    # texto novo
    alvo_h, alvo_w = bot - top + 1, rx - lx + 1
    size = 8
    while True:
        f = ImageFont.truetype(os.path.join(FD, 'Quantico-BoldItalic.ttf'), size + 1)
        b = f.getbbox('ANALISANDO')
        if b[3] - b[1] > alvo_h: break
        size += 1
    f = ImageFont.truetype(os.path.join(FD, 'Quantico-BoldItalic.ttf'), size)
    l, t, r, b = f.getbbox('ANALISANDO')
    lay = Image.new('L', (r - l + 40, b - t + 8), 0)
    # espaçamento entre letras parecido com o original (letras separadas)
    d = ImageDraw.Draw(lay); x = 4
    for ch in 'ANALISANDO':
        d.text((x - l, 4 - t), ch, font=f, fill=255); x += f.getlength(ch) + 4
    lay = lay.crop(lay.getbbox())
    lay = lay.resize((alvo_w, alvo_h), Image.LANCZOS)
    cov = np.zeros(core_o.shape); cov[top:top + alvo_h, lx:lx + alvo_w] = np.asarray(lay) / 255.0
    cov = np.clip((cov - 0.3) / 0.7, 0, 1)   # traço mais fino, como o do original (2 px)
    camada = aplica_brilho(y1 - y0, x1 - x0, cov > 0.5, cov, (255, 255, 255), al, rgb).astype(float)
    ca = camada[..., 3:] / 255
    tarja = (a[..., 3] > 240)[..., None]
    a[..., :3] = np.where(tarja, camada[..., :3] * ca + a[..., :3] * (1 - ca), a[..., :3])
    A[y0:y1, x0:x1] = np.clip(a, 0, 255).astype(np.uint8)
    print(f'  {nome}: Quantico {size}, caixa {alvo_w}x{alvo_h}, brilho d1..5 {np.round(al[1:6]).astype(int).tolist()}')

def main(src, out, prev):
    os.makedirs(prev, exist_ok=True)
    h = 'DD70B4FB'; orig, hdr, base, O, A = carrega(src, out, h)
    estilo_branco(O, A)
    laranja = lambda o: (o[..., 0] > 150) & (o[..., 2] < 90)
    print('  laranja: sobra do y', sobra(O, A, (1390, 64, 1560, 90), laranja))
    grava(out, h, orig, hdr, base, A)

    h = '1A7E4C99'; orig, hdr, base, O, A = carrega(src, out, h)
    editor_visual(O, A)
    grava(out, h, orig, hdr, base, A)

    h = '8D202375'; orig, hdr, base, O, A = carrega(src, out, h)
    # anel do círculo: onde o original era cinza/branco (não texto) e foi apagado, põe o original por baixo do atual
    x0, y0, x1, y1 = 1470, 3395, 1514, 3470
    o, a = O[y0:y1, x0:x1].astype(float), A[y0:y1, x0:x1].astype(float)
    cinza = (o[..., :3].max(-1) - o[..., :3].min(-1) < 25) & (o[..., 3] > 0) & ~igual(O[y0:y1, x0:x1], A[y0:y1, x0:x1])
    aa, ba = a[..., 3:] / 255, o[..., 3:] / 255
    oa = aa + ba * (1 - aa)
    oc = (a[..., :3] * aa + o[..., :3] * ba * (1 - aa)) / np.maximum(oa, 1e-6)
    novo = np.concatenate([oc, oa * 255], -1)
    reg = A[y0:y1, x0:x1]; reg[cinza] = np.clip(novo[cinza], 0, 255).astype(np.uint8)
    print('  anel do círculo devolvido:', int(cinza.sum()), 'px')
    verde_esc = lambda o: (o[..., 1] >= o[..., 0]) & (o[..., 1] > o[..., 2]) & (o[..., :3].max(-1) < 120)
    print('  sobra do quadro verde:', sobra(O, A, (1505, 3459, 1760, 3472), verde_esc))
    amarelo = lambda o: (o[..., 0] > 120) & (o[..., 1] > 120) & (o[..., 2] < 110)
    print('  pontinhos amarelos:', sobra(O, A, (1400, 3458, 1645, 3490), amarelo, area_max=20))
    analisando(O, A, (1050, 3486, 1218, 3518), 'ANALISANDO (8D202375)')
    grava(out, h, orig, hdr, base, A)

    h = 'F478D301'; orig, hdr, base, O, A = carrega(src, out, h)
    # MISSÃO CUMPRIDA: os retângulos que apagaram o texto antigo cortaram as folhas dos lados.
    # Onde ficou transparente e o original era folha (não a cor do texto nem da sombra amarela), volta o original.
    x0, y0, x1, y1 = 1095, 295, 1530, 420
    o, a = O[y0:y1, x0:x1].astype(int), A[y0:y1, x0:x1]
    # texto: verde-azulado SEM vermelho (degradê de 0,154,140 a 0,120,110) ou a sombra amarela; folhas têm R >= 20
    texto = ((o[..., 0] < 14) & (o[..., 1] > 60)) | ((o[..., 0] > 150) & (o[..., 1] > 150) & (o[..., 2] < 120))
    texto = cv2.dilate(texto.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    folha = (o[..., 3] > 0) & ~texto & (a[..., 3] < 20)
    a[folha] = O[y0:y1, x0:x1][folha]
    print('  folhas devolvidas:', int(folha.sum()), 'px')
    grava(out, h, orig, hdr, base, A)

    h = '4B5DFAEB'; orig, hdr, base, O, A = carrega(src, out, h)
    print('  pontinhos amarelos (câmera):', sobra(O, A, (766, 358, 1015, 386), amarelo, area_max=20))
    analisando(O, A, (778, 383, 952, 416), 'ANALISANDO (4B5DFAEB)')
    grava(out, h, orig, hdr, base, A)

    h = 'FFC821D8'; orig, hdr, base, O, A = carrega(src, out, h)
    escuro_fraco = lambda o: (o[..., :3].max(-1) < 80) & (o[..., 3] < 140)
    escuro = lambda o: o[..., :3].max(-1) < 80
    n1 = sobra(O, A, (1806, 240, 1884, 244), escuro_fraco)
    n2 = sobra(O, A, (1806, 240, 1830, 244), escuro)        # à esquerda das pernas do bonequinho
    print('  risco do Here:', n1 + n2)
    # NOVO!: contorno antigo que descia abaixo da faixa refeita (linhas 160-167), dentro e fora do disco
    cx, cy, R = 1973.6, 146.4, 38.7
    ys, xs = np.mgrid[159:168, 1925:2022]
    o, a = O[159:168, 1925:2022].astype(int), A[159:168, 1925:2022]
    disco = np.hypot(xs - cx, ys - cy) <= R - 0.5
    contorno = igual(O[159:168, 1925:2022], a) & (o[..., :3].max(-1) - o[..., :3].min(-1) < 30) & (o[..., :3].mean(-1) < 200) & (o[..., 3] > 0)
    a[contorno & disco] = [231, 231, 231, 255]
    a[contorno & ~disco] = 0
    print('  NOVO! contorno abaixo da faixa:', int(contorno.sum()))
    grava(out, h, orig, hdr, base, A)

if __name__ == '__main__':
    main(*sys.argv[1:4])
