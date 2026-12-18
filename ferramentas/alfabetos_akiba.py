"""Monta os alfabetos com as letras ORIGINAIS das texturas do Akiba (fidelidade de fonte).
Letras que não existem no original são montadas a partir de pedaços de letras parecidas da mesma fonte.
Saída: ferramentas/alfabetos/<nome>/ (PNG por letra + alfabeto.json) e uma folha de conferência.
Uso: python alfabetos_akiba.py [pasta_previa]"""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import alfabeto as A
from alfabeto import H0, TOPO, BAIXO

SRC = os.path.join(R, 'analise', 'texturas_png')
def img(h): return np.asarray(Image.open(glob.glob(os.path.join(SRC, h + '_*.png'))[0]).convert('RGBA'))
def amostra(h, box, texto, chave, **kw):
    x0, y0, x1, y1 = box
    return A.extrai(img(h)[y0:y1, x0:x1], texto, chave, **kw)

def runs(col):
    d = np.diff(np.r_[0, (col > 0.5).astype(np.int8), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def poligono(shape, pts, ss=4):
    """polígono antisserrilhado (coords na grade do alfabeto)"""
    h, w = shape
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255.0

def til_reto(g, alt=0.13, esp=0.32, folga=0.07, larg=0.62, trc=None):
    """til anguloso (a fonte não tem curvas): zigue-zague de 3 segmentos, pontas retas"""
    h, w = g.shape; t = (trc or 67) * esp
    W = w * larg; x0 = (w - W) / 2; yb = TOPO - folga * H0; ya = yb - alt * H0 - t
    # linha média do zigue-zague: (0,baixo) -> (1/3,cima) -> (2/3,baixo) -> (1,cima)
    P = [(x0, yb - t), (x0 + W / 3, ya), (x0 + 2 * W / 3, yb - t), (x0 + W, ya)]
    out = np.zeros_like(g)
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        out = np.maximum(out, poligono(g.shape, [(ax, ay), (bx, by), (bx, by + t), (ax, ay + t)]))
    return out

def monta_letreiro(prev=None):
    alf = A.Alfabeto('akiba_letreiro')
    vermelho = 'expr=(np.clip((r-120)/60,0,1)*(g<110)*a/255)'
    # 1ª amostra define a grossura de referência: MISSION/FAILURE vermelhos (mais nítidos)
    alf.adiciona(amostra('8D202375', (1200, 2552, 1700, 2620), 'MISSION', vermelho), '8D202375 MISSION')
    alf.adiciona(amostra('8D202375', (1200, 2622, 1700, 2700), 'FAILURE', vermelho), '8D202375 FAILURE')
    alf.adiciona(amostra('8D202375', (0, 3862, 1190, 3962), 'MISSION START!', 'claro=170', cortes=[265]), '8D202375 MISSION START!')
    alf.adiciona(amostra('6C09795C', (28, 206, 412, 268), 'SUCCESS', 'cor=334F08/45'), '6C09795C SUCCESS')
    alf.adiciona(amostra('6C09795C', (1557, 0, 1765, 52), 'TOD', 'cor=31D944/60'), '6C09795C TODO')
    trc = int(round(alf.trc))
    # --- P: o R sem a perna (corta abaixo da barra do meio, à direita da haste)
    Rr = alf.g['R']; w = Rr.shape[1]
    col = Rr[:, trc + 6]; rr = runs(col)                 # logo à direita da haste: barra de cima, barra do meio
    meio_fim = rr[1][1]
    alf.g['P'] = A.apara(A.apaga(Rr, x0=trc + 2, y0=meio_fim + 1)); alf.fontes['P'] = 'R sem perna'
    # --- H: hastes do N + barra do meio do E
    N = alf.g['N']; E = alf.g['E']; w = N.shape[1]
    rr = runs(E[:, int(E.shape[1] * 0.5)]); by0, by1 = rr[1]
    H = A.apaga(N, x0=trc, x1=w - trc)
    H[by0:by1, trc - 2:w - trc + 2] = np.maximum(H[by0:by1, trc - 2:w - trc + 2], 1.0)
    alf.g['H'] = H; alf.fontes['H'] = 'hastes do N + barra do E'
    # --- X: diagonal do N (mesma grossura) cruzada com o espelho dela
    inner = N[TOPO:TOPO + H0, trc + 4:w - trc - 4]
    ys, xs = np.where(inner > 0.5)
    b, a = np.polyfit(ys, xs, 1)                          # x = a + b*y (centro da diagonal)
    esp = np.median([max(e - s for s, e in runs(inner[y])) for y in range(int(H0 * .25), int(H0 * .75)) if runs(inner[y])])
    Wx = int(w * 0.95); t = max(esp, 0.8 * trc); print("X: diagonal do N", esp, "traço", trc)
    d1 = poligono(N.shape, [(0, TOPO), (t, TOPO), (Wx, TOPO + H0), (Wx - t, TOPO + H0)])
    d1 = d1[:, :Wx]; X = np.maximum(d1, A.espelha(d1))
    alf.g['X'] = X; alf.fontes['X'] = 'diagonal do N espelhada'
    # --- V: as mesmas diagonais do X, juntando embaixo no meio
    Wv = int(w * 0.95); tv = t * 1.15
    alf.g['V'] = np.maximum(poligono((N.shape[0], Wv), [(0, TOPO), (tv, TOPO), (Wv / 2 + tv / 2, TOPO + H0), (Wv / 2 - tv / 2, TOPO + H0)]),
                            poligono((N.shape[0], Wv), [(Wv, TOPO), (Wv - tv, TOPO), (Wv / 2 - tv / 2, TOPO + H0), (Wv / 2 + tv / 2, TOPO + H0)]))
    alf.fontes['V'] = 'diagonais do N'
    # --- Ã
    Ag = alf.g['A']; alf.g['Ã'] = np.maximum(Ag, til_reto(Ag, trc=trc)); alf.fontes['Ã'] = 'A + til reto'
    alf.espaco = 0.35 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_letreiro'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_letreiro.png'))
    return alf

def limpa_v(v):
    """entre as duas pernas do V não fica nada (resto da barra do A)"""
    v = v.copy()
    for y in range(v.shape[0]):
        r_ = runs(v[y])
        if len(r_) >= 2: v[y, r_[0][1]:r_[-1][0]] = 0
    return v

def faixa_x(g):
    """colunas com tinta na linha do meio da maiúscula: [(x0,x1),...]"""
    return runs(g[TOPO + H0 // 2])

def acento_agudo(g, alt=0.2, larg=0.35, folga=0.08, esp=None, cx=0.5, redondo=False):
    h, w = g.shape; t = esp or 20
    yb = TOPO - folga * H0; ya = yb - alt * H0; x = w * cx
    pts = [(x - t * 0.6, yb), (x + t * 0.4, yb), (x + larg * H0 * 0.5 + t * 0.5, ya), (x + larg * H0 * 0.5 - t * 0.5 - t * 0.6, ya)]
    a = poligono(g.shape, pts)
    if redondo:
        from scipy import ndimage
        a = ndimage.gaussian_filter(a, 3); a = np.clip((a - 0.5) * 3 + 0.5, 0, 1)
    return a

def monta_strip(prev=None):
    """minigame Striprism: fonte arredondada (A em forma de Λ)"""
    alf = A.Alfabeto('akiba_striprism')
    ch = 'expr=(a>200)*(np.maximum(np.maximum(r,g),b)>200)'
    alf.adiciona(amostra('A857846F', (1515, 1202, 2140, 1270), 'STAGE CLEAR!', ch), 'A857846F STAGE CLEAR!')
    alf.adiciona(amostra('A857846F', (0, 1845, 690, 1930), 'ALL CLEAR!', ch), 'A857846F ALL CLEAR!')
    alf.adiciona(amostra('A857846F', (1040, 859, 1210, 926), 'GO!', ch), 'A857846F GO!')
    alf.adiciona(amostra('A857846F', (3355, 722, 3818, 791), 'RANKINGS', ch), 'A857846F RANKINGS')
    alf.adiciona(amostra('A857846F', (2840, 1903, 3545, 1990), 'Are you ready?', ch, maiuscula=0), 'A857846F Are you ready?')
    trc = int(round(alf.trc))
    E = alf.g['E']; rr = runs(E[:, trc + 6])          # barras do E: cima, meio, baixo
    alf.g['F'] = A.apara(A.apaga(E, x0=trc + 1, y0=rr[1][1] + 2)); alf.fontes['F'] = 'E sem barra de baixo'
    O = alf.g['O']; w = O.shape[1]; c = w // 2
    # D: haste do E + metade direita do O
    Dg = np.zeros((O.shape[0], w), np.float32); Dg[:, c:] = O[:, c:]
    Dg[TOPO:TOPO + H0, :c] = 0
    Dg[:, :trc] = np.maximum(Dg[:, :trc], E[:, :trc])
    # liga a haste às curvas com as barras de cima/baixo (grossura da curva do O no topo)
    tb = runs(O[:, c])[0]; bb = runs(O[:, c])[-1]
    Dg[tb[0]:tb[1], :c] = 1; Dg[bb[0]:bb[1], :c] = 1
    alf.g['D'] = Dg; alf.fontes['D'] = 'haste do E + metade do O'
    # U: metade de baixo do O, laterais retas até o topo
    U = O.copy(); meio = TOPO + H0 // 2
    U[TOPO - 5:meio] = O[meio][None, :]
    alf.g['U'] = U; alf.fontes['U'] = 'O com laterais retas'
    # V: Λ do A virado, sem a barra
    Ag = alf.g['A']; inv = np.zeros_like(Ag); inv[TOPO:TOPO + H0] = Ag[TOPO:TOPO + H0][::-1]
    from scipy import ndimage
    furo = ndimage.binary_fill_holes(inv > 0.5) & ~(inv > 0.5)
    lab, n = ndimage.label(inv > 0.5)
    # tira a barra: linhas onde a tinta é contínua de uma perna a outra no terço de cima
    for y in range(TOPO, TOPO + H0 // 2):
        r_ = runs(inv[y])
        if len(r_) == 1 and r_[0][1] - r_[0][0] > 0.6 * inv.shape[1] and y > TOPO + H0 * 0.12: inv[y, r_[0][0] + trc:r_[0][1] - trc] = 0
    alf.g['V'] = limpa_v(inv); alf.fontes['V'] = 'A de cabeça para baixo sem barra'
    I = alf.g['I']; alf.g['Í'] = np.maximum(np.pad(I, ((0, 0), (8, 8))), acento_agudo(np.pad(I, ((0, 0), (8, 8))), esp=trc * 0.8, redondo=True))
    alf.fontes['Í'] = 'I + agudo'
    # minúsculas: p = d girado, n = u girado (em torno da faixa da altura-x), t = haste do d + barra
    o = alf.g['o']; xs = np.where((o > 0.5).any(1))[0]; xh0 = int(xs.min()); base = TOPO + H0
    def gira(g):
        out = np.zeros_like(g); sub = g[::-1, ::-1]
        # y -> xh0 + base - y
        for y in range(g.shape[0]):
            y2 = xh0 + base - 1 - y
            if 0 <= y2 < g.shape[0]: out[y2] = g[y, ::-1]
        return out
    alf.g['p'] = A.apara(gira(alf.g['d'])); alf.fontes['p'] = 'd girado'
    alf.g['n'] = A.apara(gira(alf.g['u'])); alf.fontes['n'] = 'u girado'
    d = alf.g['d']; hs = runs(d[TOPO + 10])[-1]          # haste do d (acima da altura-x)
    tw = hs[1] - hs[0]; T = np.zeros((d.shape[0], int(tw * 2.5)), np.float32)
    T[TOPO + int(H0 * 0.15):base, int(tw * 0.6):int(tw * 1.6)] = 1
    T[xh0:xh0 + int(tw * 0.75), :] = 1
    T = ndimage.gaussian_filter(T, 2.5); T = np.clip((T - 0.5) * 3 + 0.5, 0, 1)
    alf.g['t'] = T; alf.fontes['t'] = 'haste do d + barra'
    alf.espaco = 0.45 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_striprism'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_striprism.png'))
    return alf

def monta_quad(prev=None):
    """minigame de ação (C72C9E13): fonte quadrada inclinada de STAGE CLEAR! / START!"""
    alf = A.Alfabeto('akiba_quadrada')
    alf.adiciona(amostra('C72C9E13', (2572, 7, 3585, 129), 'STAGE CLEAR!', 'expr=(a>200)*(g>150)'), 'C72C9E13 STAGE CLEAR!')
    alf.adiciona(amostra('C72C9E13', (3064, 907, 3573, 1029), 'START!', 'expr=(a>200)*(r>150)*(g<150)'), 'C72C9E13 START!')
    trc = int(round(alf.trc))
    E = alf.g['E']; rr = runs(E[:, E.shape[1] // 2])     # barra do meio desta fonte não encosta na haste
    alf.g['F'] = A.apara(A.apaga(E, x0=trc + 1, y0=rr[1][1] + 2)); alf.fontes['F'] = 'E sem barra de baixo'
    C = alf.g['C']; w = C.shape[1]
    O = C.copy(); O[:, w - trc - 2:] = np.maximum(O[:, w - trc - 2:], C[:, :trc + 2][:, ::-1])
    O[TOPO:TOPO + H0, w - trc - 2:] = np.maximum(O[TOPO:TOPO + H0, w - trc - 2:], C[TOPO:TOPO + H0, :trc + 2][:, ::-1])
    alf.g['O'] = O; alf.fontes['O'] = 'C fechado com a haste espelhada'
    tb = runs(O[:, w // 2])[0]
    U = O.copy(); U[:tb[1] + 2, trc:w - trc] = 0; alf.g['U'] = U; alf.fontes['U'] = 'O sem a barra de cima'
    Dg = O.copy(); k = int(H0 * 0.22)
    Dg = Dg * (1 - poligono(O.shape, [(w - k, TOPO - 2), (w + 2, TOPO - 2), (w + 2, TOPO + k)]))
    Dg = Dg * (1 - poligono(O.shape, [(w - k, TOPO + H0 + 2), (w + 2, TOPO + H0 + 2), (w + 2, TOPO + H0 - k)]))
    # recoloca o traço diagonal do canto (mesma grossura)
    Dg = np.maximum(Dg, poligono(O.shape, [(w - k - trc * 0.4, TOPO), (w - k + trc * 0.6, TOPO), (w, TOPO + k - trc * 0.6 + trc * 0.4), (w, TOPO + k + trc * 0.4), (w - trc, TOPO + k + trc * 0.4)]) * 0)
    alf.g['D'] = Dg; alf.fontes['D'] = 'O com cantos chanfrados'
    R_ = alf.g['R']; perna = R_[TOPO + H0 // 2 + 10:TOPO + H0, trc + 4:]
    ys, xs = np.where(perna > 0.5); esp = np.median([max(e - s for s, e in runs(perna[y])) for y in range(5, perna.shape[0] - 5) if runs(perna[y])])
    t = esp; Wn = w
    N = np.zeros((O.shape[0], Wn), np.float32)
    N[TOPO:TOPO + H0, :trc] = O[TOPO:TOPO + H0, :trc]; N[TOPO:TOPO + H0, Wn - trc:] = O[TOPO:TOPO + H0, w - trc:]
    N = np.maximum(N, poligono(N.shape, [(0, TOPO), (t, TOPO), (Wn, TOPO + H0), (Wn - t, TOPO + H0)]))
    alf.g['N'] = N; alf.fontes['N'] = 'hastes do O + diagonal do R'
    Ag = alf.g['A']; inv = np.zeros_like(Ag); inv[TOPO:TOPO + H0] = Ag[TOPO:TOPO + H0][::-1]
    for y in range(TOPO, TOPO + H0 // 2):
        r_ = runs(inv[y])
        if len(r_) == 1 and r_[0][1] - r_[0][0] > 0.55 * inv.shape[1] and y > TOPO + H0 * 0.1: inv[y, r_[0][0] + trc:r_[0][1] - trc] = 0
    alf.g['V'] = limpa_v(inv); alf.fontes['V'] = 'A de cabeça para baixo sem barra'
    L = alf.g['L']; I = A.apara(A.apaga(L, x0=trc + 1)); I = np.pad(I, ((0, 0), (10, 10)))
    alf.g['I'] = I; alf.fontes['I'] = 'haste do L'
    alf.g['Í'] = np.maximum(I, acento_agudo(I, esp=trc * 0.9, cx=0.45)); alf.fontes['Í'] = 'I + agudo reto'
    alf.espaco = 0.35 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_quadrada'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_quadrada.png'))
    return alf

def gira_faixa(g, y0, y1, horiz=True, vert=True):
    """gira 180° (ou espelha) em torno da faixa [y0, y1) — p.ex. altura-x até a linha de base"""
    out = np.zeros_like(g)
    for y in range(g.shape[0]):
        y2 = (y0 + y1 - 1 - y) if vert else y
        if 0 <= y2 < g.shape[0]: out[y2] = g[y, ::-1] if horiz else g[y]
    return out

def monta_editor(prev=None):
    """EDITOR VISUAL (1A7E4C99): todas as letras existem no VISUAL EDITOR original"""
    alf = A.Alfabeto('akiba_editor')
    alf.adiciona(amostra('1A7E4C99', (925, 160, 1490, 232), 'VISUAL EDITOR', 'expr=(a>200)*(np.maximum(np.maximum(r,g),b)<90)'), '1A7E4C99 VISUAL EDITOR')
    alf.espaco = 0.42 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_editor'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_editor.png'))
    return alf

def monta_press(prev=None):
    """"Press Any button" da tela inicial (03E6BF9A): fonte larga e quadrada"""
    alf = A.Alfabeto('akiba_press')
    alf.adiciona(amostra('03E6BF9A', (45, 56, 515, 77), 'Press Any button', 'claro=150', maiuscula=0), '03E6BF9A Press Any button')
    trc = int(round(alf.trc)); base = TOPO + H0
    o = alf.g['o']; xh0 = int(np.where((o > 0.5).any(1))[0].min())
    alf.g['p'] = A.apara(gira_faixa(alf.g['b'], xh0, base, horiz=False)); alf.fontes['p'] = 'b de cabeça para baixo'
    alf.g['q'] = A.espelha(alf.g['p']); alf.fontes['q'] = 'p espelhado'
    b = alf.g['b']; hs = runs(b[TOPO + 4])[0]
    alf.g['l'] = A.apara(A.corta(b, x1=hs[1] + 1, y1=base)); alf.fontes['l'] = 'haste do b'
    alf.g['a'] = A.apara(gira_faixa(alf.g['e'], xh0, base)); alf.fontes['a'] = 'e girado 180°'
    a = alf.g['a']; w = a.shape[1]; t = trc * 0.32
    alto = xh0 - int(H0 * 0.16); topo = alto - int(H0 * 0.2)
    til = np.zeros_like(a)
    # til em degraus (a fonte é quadrada): sobe da esquerda, barra alta, desce, barra baixa, sobe
    for (x0, y0, x1, y1) in [(0.12, topo + t, 0.12 + 0.11, alto), (0.12, topo, 0.50, topo + t), (0.42, topo, 0.50, alto),
                             (0.42, alto - t, 0.88, alto), (0.77, topo, 0.88, alto - t)]:
        til[int(y0):int(y1), int(w * x0):int(w * x1)] = 1
    alf.g['ã'] = np.maximum(a, til); alf.fontes['ã'] = 'a + til quadrado'
    alf.espaco = 0.75 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_press'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_press.png'))
    return alf

def monta_load(prev=None):
    """LOADING... (8D202375): fonte larga quadrada; C, R e E montadas com O, L, D e A"""
    alf = A.Alfabeto('akiba_loading')
    alf.adiciona(amostra('8D202375', (272, 2766, 462, 2806), 'LOADING...', 'claro=150'), '8D202375 LOADING...')
    trc = int(round(alf.trc)); base = TOPO + H0
    O = alf.g['O']; w = O.shape[1]
    tb = runs(O[:, w // 2]); top_bar, bot_bar = tb[0], tb[-1]
    C = O.copy(); C[TOPO + int(H0 * 0.3):TOPO + int(H0 * 0.7), w - trc - 3:] = 0
    alf.g['C'] = C; alf.fontes['C'] = 'O aberto à direita'
    L = alf.g['L']; lw = L.shape[1]; bar = L[bot_bar[0]:bot_bar[1]]
    E = L.copy(); E[top_bar[0]:top_bar[1], :] = np.maximum(E[top_bar[0]:top_bar[1], :], bar[:top_bar[1] - top_bar[0]])
    my = TOPO + H0 // 2 - (bot_bar[1] - bot_bar[0]) // 2
    E[my:my + bot_bar[1] - bot_bar[0], :int(lw * 0.85)] = np.maximum(E[my:my + bot_bar[1] - bot_bar[0], :int(lw * 0.85)], bar[:, :int(lw * 0.85)])
    alf.g['E'] = E; alf.fontes['E'] = 'L + barras do L'
    # R: caixa de cima (O até o meio, fechada com a barra de baixo) + perna diagonal do A
    R_ = np.zeros_like(O); mid = TOPO + int(H0 * 0.55)
    R_[:mid] = O[:mid]; R_[mid - (bot_bar[1] - bot_bar[0]):mid] = np.maximum(R_[mid - (bot_bar[1] - bot_bar[0]):mid], O[bot_bar[0]:bot_bar[1]])
    R_[mid:base, :trc + 2] = O[mid:base, :trc + 2]
    R_[mid:base] = 0; R_[mid:base, :trc + 2] = O[mid:base, :trc + 2]
    tl = trc * 1.15
    R_ = np.maximum(R_, poligono(O.shape, [(w * 0.42, mid - 2), (w * 0.42 + tl, mid - 2), (w, base), (w - tl, base)]))
    alf.g['R'] = R_; alf.fontes['R'] = 'O (metade) + perna na grossura do traço'
    alf.espaco = 0.5 * H0
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_loading'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_loading.png'))
    return alf

def monta_side(prev=None):
    """'SideMissions' (0F1C0AC2): fonte humanista de pontas em cunha, com minúsculas.
    Só existem S i d e M s o n; E x t r a õ são montadas com pedaços delas."""
    from scipy import ndimage
    alf = A.Alfabeto('akiba_side')
    c = img('0F1C0AC2')[100:170, 815:1215]
    m = A.cobertura(c, 'cor=C80039/70'); m[:13] = 0           # tira o risco vermelho de cima
    col = (m > 0.3).any(0); segs, s0 = [], None
    for x, v in enumerate(list(col) + [False]):
        if v and s0 is None: s0 = x
        if not v and s0 is not None: segs.append([s0, x]); s0 = None
    txt = 'SideMissions'; assert len(segs) == len(txt), segs
    ytop, ybase = 15, 49
    letras = [(ch, m[:, a:b].copy()) for ch, (a, b) in zip(txt, segs)]
    gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1) if i != 3]
    alf.adiciona(dict(letras=letras, k=0.0, ytop=ytop, ybase=ybase, cap=ybase - ytop,
                      traco=A.traco(np.hstack([g for _, g in letras])), gaps=gaps, texto=txt), '0F1C0AC2 SideMissions')
    sc = H0 / (ybase - ytop); base = TOPO + H0; xt = TOPO + int(round((25 - ytop) * sc)); xh = base - xt
    alf.espaco = max(0.0, (segs[4][0] - segs[3][1]) * sc - alf.gap)
    G = alf.g; Hc = TOPO + H0 + BAIXO
    ri = runs(G['i'][base - int(H0 * 0.25)]); trc = float(max(b - a for a, b in ri))   # haste do i
    # grossura do traço horizontal (fino): barra do meio do e
    e = G['e']; rr = runs(e[:, e.shape[1] // 2]); hb = float(np.median([b - a for a, b in rr]))
    # haste do d (a corrida mais à direita no meio da ascendente)
    d = G['d']; r_ = runs(d[TOPO + int((xt - TOPO) * 0.5)]); c0, c1 = r_[-1]
    # a: o d sem a ascendente
    a = d.copy(); a[:xt] = 0; G['a'] = A.apara(a); alf.fontes['a'] = 'd sem a ascendente'
    # t: haste do d (mais baixa, ponta em cunha) + travessão na altura-x
    tt = xt - int((xt - TOPO) * 0.55); L = int(xh * 0.28); R = int(xh * 0.24)
    t = np.zeros((Hc, (c1 - c0) + L + R + 4), np.float32); ox = L + 2
    t[tt:base + 8, ox:ox + (c1 - c0)] = d[tt:base + 8, c0:c1]
    for x in range(c1 - c0):                                   # corte inclinado no topo
        t[tt:tt + int((1 - x / max(1, c1 - c0)) * (c1 - c0) * 0.8), ox + x] = 0
    hb = hb * 0.72
    t = np.maximum(t, poligono(t.shape, [(2, xt), (t.shape[1] - 2, xt), (t.shape[1] - 2, xt + hb), (2, xt + hb * 1.2)]))
    G['t'] = A.apara(t); alf.fontes['t'] = 'haste do d + travessão'
    # r: n sem a perna da direita
    n = G['n']; rn = runs(n[base - int(xh * 0.2)]); r = n.copy()
    sw_ = rn[-1][1] - rn[-1][0]; xe = rn[-1][0] + int(sw_ * 0.35)
    r[:, xe:] = 0; r[xt + int(xh * 0.30):, rn[-1][0] - 1:] = 0
    r = np.minimum(r, 1 - poligono(r.shape, [(xe - sw_ * 1.2, xt + xh * 0.45), (xe + 2, xt + xh * 0.12), (xe + 2, xt + xh * 0.6)]))
    lab, k = ndimage.label(r > 0.2)
    if k > 1:
        ar = ndimage.sum(np.ones_like(r), lab, range(1, k + 1)); r[(lab > 0) & (lab != 1 + int(np.argmax(ar)))] = 0
    G['r'] = A.apara(r); alf.fontes['r'] = 'n sem a perna'
    # x: diagonal grossa (\) e fina (/), na altura-x
    w = xh * 0.82; x_ = np.zeros((Hc, int(w) + 4), np.float32); tg = trc * 0.9; tf = trc * 0.45
    x_ = np.maximum(x_, poligono(x_.shape, [(2, xt), (2 + tg, xt), (2 + w, base), (2 + w - tg, base)]))
    x_ = np.maximum(x_, poligono(x_.shape, [(2 + w - tf, xt), (2 + w, xt), (2 + tf, base), (2, base)]))
    G['x'] = x_; alf.fontes['x'] = 'diagonais no traço da fonte'
    # E: haste do d (altura da maiúscula) + 3 barras finas com a ponta alargada
    sw = int(trc); W = int(H0 * 0.55); E = np.zeros((Hc, W + 4), np.float32); hb2 = trc * 0.55
    E[TOPO:base, 2:2 + sw] = 1.0
    E = np.maximum(E, poligono(E.shape, [(2, TOPO), (2 + W * 0.92, TOPO), (2 + W * 0.92, TOPO + hb2 * 2.2), (2 + W * 0.92 - hb2 * 0.8, TOPO + hb2), (2, TOPO + hb2)]))
    E = np.maximum(E, poligono(E.shape, [(2, TOPO + H0 * 0.47), (2 + W * 0.78, TOPO + H0 * 0.47), (2 + W * 0.78, TOPO + H0 * 0.47 + hb2), (2, TOPO + H0 * 0.47 + hb2)]))
    E = np.maximum(E, poligono(E.shape, [(2, base - hb2), (2 + W - hb2 * 0.8, base - hb2), (2 + W, base - hb2 * 2.4), (2 + W, base), (2, base)]))
    G['E'] = A.afia(np.clip(E, 0, 1)); alf.fontes['E'] = 'haste do d + barras do e'
    # õ: til fino sobre o o, na altura das minúsculas
    o = G['o']; ac = A.acento(np.zeros_like(o), 'til', trc, esp=0.36, alt=0.09, larg=0.5, folga=0.05)
    dy = xt - TOPO; ac2 = np.zeros_like(ac); ac2[dy:] = ac[:-dy]
    G['õ'] = np.maximum(o, ac2); alf.fontes['õ'] = 'o + til'
    alf.salva(os.path.join(F, 'alfabetos', 'akiba_side'))
    if prev: alf.folha(os.path.join(prev, 'alfabeto_akiba_side.png'))
    return alf

if __name__ == '__main__':
    prev = sys.argv[1] if len(sys.argv) > 1 else None
    fs = (monta_letreiro, monta_strip, monta_quad, monta_editor, monta_press, monta_load, monta_side)
    so = sys.argv[2:]   # nomes das funções a refazer (padrão: todas)
    for f in fs:
        if so and f.__name__ not in so: continue
        a = f(prev)
        print(a.nome, ''.join(sorted(a.g)).encode('ascii', 'replace').decode(), 'k=%.3f gap=%.1f' % (a.k, a.gap))
