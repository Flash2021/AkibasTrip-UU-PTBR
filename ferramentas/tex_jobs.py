"""Troca textos em atlas de UI usando uma lista de trabalhos (traducao/texturas/titulos.tsv).
Colunas: hash  x0 y0 x1 y1  original  traducao  fonte  peso  espacamento  [opções]
 - x0..y1: caixa aproximada do texto original (imagem desvirada, como em analise/texturas_png)
 - o texto é apagado pela cor (pixels próximos da cor do texto dentro da caixa)
 - o novo texto usa a altura medida do original, mesma cor, alinhado à esquerda/base
 - opções: maxw=N (largura máxima), cor=RRGGBB, tol=N, ital=0.2 (inclinação), center, borda=RRGGBB:N
Uso: tex_jobs.py titulos.tsv analise/texturas_png build/patch [previa_dir]
"""
import sys, os, glob, math, collections
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from phyre_tex import dims

FD = os.path.join(os.path.dirname(__file__), 'fontes')
def font(name, size, weight):
    p = os.path.join(FD, name)
    if not os.path.exists(p): p = os.path.join(r'C:\Windows\Fonts', name)
    f = ImageFont.truetype(p, size)
    if weight and weight != '0':
        try: f.set_variation_by_axes([int(v) for v in str(weight).split(',')])
        except Exception: pass
    return f

def dist(a, b): return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))

def do_job(im, j, log):
    x0, y0, x1, y1 = j['box']
    reg = im.crop((x0, y0, x1, y1))
    px = reg.load()
    if j.get('cor'):
        c = j['cor']; col = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    else:
        cnt = collections.Counter(px[x, y][:3] for x in range(reg.width) for y in range(reg.height) if px[x, y][3] > 230)
        col = cnt.most_common(1)[0][0]
    tol = int(j.get('tol', 60))
    alfa = j.get('limpa') == 'alfa'   # apaga tudo que não é transparente na caixa (texto em degradê/multicor)
    if 'grad' in j:
        # perfil vertical de cor do original (média por linha dos pixels opacos), para o degradê
        prof = []
        for y in range(reg.height):
            # só o preenchimento claro/saturado (sem o contorno escuro)
            row = [px[x, y][:3] for x in range(reg.width) if px[x, y][3] > 220 and max(px[x, y][:3]) > int(j.get('gradmin', 150))]
            if len(row) > 3: prof.append(tuple(sum(c[i] for c in row) // len(row) for i in range(3)))
        k0 = int(len(prof) * 0.08); k1 = max(k0 + 1, int(len(prof) * 0.92))
        j['_prof'] = prof[k0:k1] or prof
    corfa = j.get('chave') == 'cor+alfa'
    # apaga=RRGGBB[/tol],... (tolerância própria opcional por cor)
    extra = [(tuple(int(c[i:i+2], 16) for i in (0, 2, 4)), int(c.split('/')[1]) if '/' in c else tol)
             for c in j.get('apaga', '').split(',') if c]
    def hit(p):
        if alfa: return p[3] > 0
        return p[3] > 0 and (dist(p, col) <= tol or any(dist(p, e) <= t for e, t in extra))
    mask = [(x, y) for x in range(reg.width) for y in range(reg.height) if hit(px[x, y])]
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask if px[p][3] > 100]
    bx0, bx1 = min(xs), max(xs) + 1
    by0, by1 = min(ys), max(ys) + 1
    glyphs = None
    if 'glifos' in j:
        # recorta as letras originais (colunas separadas) antes de apagar
        cols = [any(px[x, y][3] > 60 and hit(px[x, y]) for y in range(reg.height)) for x in range(reg.width)]
        segs, s = [], None
        for x, c in enumerate(cols + [False]):
            if c and s is None: s = x
            if not c and s is not None: segs.append((s, x)); s = None
        letters = [ch for ch in j['orig'] if ch != ' ']
        assert len(segs) == len(letters), (j['orig'], len(segs))
        src = reg.copy(); sp = src.load()
        if not corfa:
            for x in range(src.width):
                for y in range(src.height):
                    if not hit(sp[x, y]): sp[x, y] = (0, 0, 0, 0)
        gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        gap = sorted(gaps)[len(gaps) // 2]
        glyphs = {}
        m = 6 if corfa else 0
        for i, (ch, (a, b)) in enumerate(zip(letters, segs)):
            ml = (segs[i][0] - segs[i - 1][1]) // 2 if (corfa and i > 0) else m
            mr = (segs[i + 1][0] - segs[i][1] + 1) // 2 if (corfa and i < len(segs) - 1) else m
            if ch not in glyphs:
                glyphs[ch] = (src.crop((a - ml, by0 - 4 - m, b + mr, by1 + 4 + m)), ml, b - a)
        if corfa:
            # o contorno faz parte da área a apagar
            mask = [(x, y) for x in range(reg.width) for y in range(reg.height) if px[x, y][3] > 0]
    if j.get('limpa') == 'inpaint':
        # texto sobre fundo opaco (balão): reconstrói o fundo em vez de deixar transparente
        import numpy as np, cv2
        A = np.array(reg)
        mk = np.zeros(A.shape[:2], np.uint8)
        for (x, y) in mask: mk[y, x] = 255
        mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=int(j.get('dil', 2)))
        A[..., :3] = cv2.inpaint(np.ascontiguousarray(A[..., :3]), mk, 5, cv2.INPAINT_TELEA)
        reg = Image.fromarray(A); px = reg.load()
    elif j.get('limpa') == 'ret':
        pad = int(j.get('pad', 8))
        ImageDraw.Draw(reg).rectangle((max(0, bx0 - pad), max(0, by0 - pad), min(reg.width, bx1 + pad), min(reg.height, by1 + pad)), fill=(0, 0, 0, 0))
    else:
        for p in mask: px[p] = (0, 0, 0, 0)
    im.paste(reg, (x0, y0))
    if j.get('cobre'):
        # cobre a área do texto antigo (bbox + margem) com uma cor sólida: RRGGBB:margem
        cc, mg = (j['cobre'].split(':') + ['3'])[:2]; mg = int(mg)
        ImageDraw.Draw(im).rectangle((x0 + bx0 - mg, y0 + by0 - mg, x0 + bx1 + mg - 1, y0 + by1 + mg - 1),
                                     fill=tuple(int(cc[i:i+2], 16) for i in (0, 2, 4)) + (255,))
    if j.get('pinta'):
        # retângulos absolutos pintados de uma cor: x0,y0,x1,y1,RRGGBB[;...]
        for r_ in j['pinta'].split(';'):
            p_ = r_.split(','); cc = p_[4]
            ImageDraw.Draw(im).rectangle(tuple(map(int, p_[:4])), fill=tuple(int(cc[i:i+2], 16) for i in (0, 2, 4)) + (255,))
    if j.get('retabs'):
        # retângulo absoluto no atlas (pode passar da caixa, p/ brilho que vaza)
        a0, a1, a2, a3 = map(int, j['retabs'].split(','))
        ImageDraw.Draw(im).rectangle((a0, a1, a2, a3), fill=(0, 0, 0, 0))
    if glyphs is not None:
        x = x0 + bx0
        m = 6 if corfa else 0
        for ch in j['new']:
            g, ml, w = glyphs[ch]
            im.alpha_composite(g, (x - ml, y0 + by0 - 4 - m)); x += w + gap
        log.append(f"{j['hash']} '{j['orig']}'->'{j['new']}' glifos originais, largura {x - gap - x0 - bx0}")
        return
    # tamanho: altura do original renderizado = altura medida
    orig, new = j['orig'], j['new']
    target_h = int(j.get('altura', by1 - by0))
    trk = float(j['trk'])
    sw = int(j.get('traco', 0))
    sx = float(j.get('sx', 1))
    def render(size, trk):
        f = font(j['font'], size, j['w'])
        # mede com espaçamento
        xs_ = []; x = 0
        for ch in new:
            xs_.append(x); x += f.getlength(ch) + trk + (float(j.get('espaco', 0)) if ch == ' ' else 0)
        return f, xs_, x - trk + 2 * sw
    size = 10
    while True:
        f = font(j['font'], size + 1, j['w'])
        l, t, r, b = f.getbbox(orig, stroke_width=sw)
        if b - t > target_h: break
        size += 1
    f = font(j['font'], size, j['w'])
    ot, ob = f.getbbox(orig, stroke_width=sw)[1], f.getbbox(orig, stroke_width=sw)[3]
    maxw = int(j.get('maxw', (bx1 - bx0) * 1.25))
    while True:
        f, pos, wid = render(size, trk)
        if wid * sx <= maxw or size < 8: break
        if trk > 0: trk = max(0, trk - 0.5)
        elif 'minsx' in j and sx > float(j['minsx']): sx = max(float(j['minsx']), sx - 0.01)
        else: size -= 1
    layer = Image.new('RGBA', (int(wid) + 60, (by1 - by0) * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    oy = (by1 - by0)  # margem para acentos
    lft = f.getbbox(new[0])[0]
    if j.get('sombra'):
        sc, dx, dy = j['sombra'].split(':')
        scol = tuple(int(sc[i:i+2], 16) for i in (0, 2, 4)) + (255,)
        for ch, x in zip(new, pos):
            d.text((10 + x - lft + int(dx), oy - ot + int(dy)), ch, font=f, fill=scol, stroke_width=sw, stroke_fill=scol)
    if j.get('borda2'):
        # contorno externo (ex.: azul por fora do contorno branco)
        bc, bw = j['borda2'].split(':')
        b2 = tuple(int(bc[i:i+2], 16) for i in (0, 2, 4)) + (255,)
        for ch, x in zip(new, pos):
            d.text((10 + x - lft, oy - ot), ch, font=f, fill=b2, stroke_width=sw + int(bw), stroke_fill=b2)
    if j.get('borda') and sw:
        bc, bw = j['borda'].split(':')
        bcol = tuple(int(bc[i:i+2], 16) for i in (0, 2, 4)) + (int(j.get('bordaalfa', 255)),)
        for ch, x in zip(new, pos):
            d.text((10 + x - lft, oy - ot), ch, font=f, fill=bcol, stroke_width=sw + int(bw), stroke_fill=bcol)
    for ch, x in zip(new, pos):
        if sw:
            d.text((10 + x - lft, oy - ot), ch, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=col + (255,))
        elif j.get('borda'):
            bc, bw = j['borda'].split(':')
            d.text((10 + x - lft, oy - ot), ch, font=f, fill=col + (255,), stroke_width=int(bw), stroke_fill=tuple(int(bc[i:i+2], 16) for i in (0, 2, 4)) + (255,))
        else:
            d.text((10 + x - lft, oy - ot), ch, font=f, fill=col + (255,))
    if j.get('_prof') or j.get('cores'):
        # recolore o preenchimento (pixels da cor principal): degradê vertical ou uma cor por letra
        # máscara de cobertura só do preenchimento; a cor nova é colada através dela (bordas misturam certo)
        import numpy as np
        M = Image.new('L', layer.size, 0); dm = ImageDraw.Draw(M)
        for ch, x in zip(new, pos):
            dm.text((10 + x - lft, oy - ot), ch, font=f, fill=255, stroke_width=sw, stroke_fill=255)
        Ma = np.asarray(M)
        G = np.zeros((layer.height, layer.width, 4), np.uint8); G[..., 3] = 255
        rows = np.nonzero((Ma > 128).any(axis=1))[0]
        if j.get('_prof') and len(rows):
            prof = j['_prof']; r0, r1 = rows.min(), rows.max()
            for y in range(layer.height):
                t = min(1, max(0, (y - r0) / max(1, r1 - r0)))
                G[y, :, :3] = prof[min(len(prof) - 1, int(t * (len(prof) - 1)))]
        if j.get('cores'):
            pal = [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in j['cores'].split(',')]
            k = 0
            for ch, x in zip(new, pos):
                if ch == ' ': continue
                xa = max(0, int(10 + x - lft) - sw - 1)
                G[:, xa:, :3] = pal[k % len(pal)]; k += 1
        layer.paste(Image.fromarray(G), mask=M)
    if sx != 1:
        layer = layer.resize((int(layer.width * sx), layer.height), Image.LANCZOS)
        wid = wid * sx
    if j.get('ital'):
        k = float(j['ital'])
        layer = layer.transform(layer.size, Image.AFFINE, (1, k, -k * layer.height * 0.66, 0, 1, 0), Image.BICUBIC)
    if j.get('brilho'):
        from PIL import ImageFilter
        gc, gr = j['brilho'].split(':')
        gcol = tuple(int(gc[i:i+2], 16) for i in (0, 2, 4))
        a = layer.split()[3].filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(int(gr)))
        a = a.point(lambda v: min(255, int(v * 2.2)))
        glow = Image.new('RGBA', layer.size, gcol + (0,)); glow.putalpha(a)
        layer = Image.alpha_composite(glow, layer)
    if j.get('fundo'):
        # pinta um retângulo da cor do fundo atrás do texto novo (para cobrir tracejados etc.)
        if j['fundo'] == 'auto':
            cnt2 = collections.Counter(px[x, y][:3] for x in range(reg.width) for y in range(reg.height)
                                       if px[x, y][3] > 230 and dist(px[x, y], col) > tol)
            fcol = cnt2.most_common(1)[0][0]
        else:
            fcol = tuple(int(j['fundo'][i:i+2], 16) for i in (0, 2, 4))
        pad = int(j.get('fpad', 6))
        cx = x0 + (bx0 + bx1) / 2
        half = max(bx1 - bx0, wid) / 2 + pad
        ImageDraw.Draw(im).rectangle((int(cx - half), y0 + by0 - 2, int(cx + half), y0 + by1 + 2), fill=fcol + (255,))
    if j.get('borrao'):
        from PIL import ImageFilter
        layer = layer.filter(ImageFilter.GaussianBlur(int(j['borrao'])))
    if j.get('opac'):
        k = float(j['opac'])
        layer.putalpha(layer.split()[3].point(lambda v: int(v * k)))
    if j.get('rot'):
        # inclinação do original em graus (positivo = anti-horário)
        layer = layer.rotate(float(j['rot']), expand=True, resample=Image.BICUBIC)
    if 'encaixa' in j:
        # garante que o texto inteiro (acentos inclusos) fique dentro da caixa original do jogo
        lb = layer.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
        layer = layer.crop(lb)
        H = y1 - y0 - 2; W = maxw   # a caixa informada é o limite visível
        s = min(1.0, H / layer.height, W / layer.width)
        if s < 1: layer = layer.resize((int(layer.width * s), int(layer.height * s)), Image.LANCZOS)
        if 'preenche' in j:
            tw = min(W, int(j.get('largalvo', bx1 - bx0)))
            if layer.width < tw: layer = layer.resize((tw, layer.height), Image.LANCZOS)
        ex = int(j['xpos']) if 'xpos' in j else x0 + bx0 if 'center' not in j else int(x0 + (bx0 + bx1) / 2 - layer.width / 2)
        im.alpha_composite(layer, (ex, y0 + 1 + (H - layer.height) // 2))
        log.append(f"{j['hash']} '{orig}'->'{new}' encaixado {layer.size} em {(bx1 - bx0, H)} escala {s:.2f}")
        return
    ax = x0 + bx0 - int(10 * sx)
    if 'center' in j: ax = int(x0 + (bx0 + bx1) / 2 - wid / 2 - 10 * sx)
    im.alpha_composite(layer, (ax, y0 + by0 - oy))
    log.append(f"{j['hash']} '{orig}'->'{new}' tam {size} esp {trk} larg {int(wid)}/{maxw} cor {col} caixa {(x0+bx0, y0+by0, x0+bx1, y0+by1)}")

def main(tsv, src, out, prev=None):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    jobs = collections.defaultdict(list)
    for l in open(tsv, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l.startswith('#'): continue
        p = l.split('\t')
        j = dict(hash=p[0], box=tuple(map(int, p[1:5])), orig=p[5], new=p[6], font=p[7], w=p[8], trk=p[9])
        for o in p[10:]:
            k, _, v = o.partition('='); j[k] = v
        jobs[p[0]].append(j)
    log = []
    for h, js in jobs.items():
        png = glob.glob(os.path.join(src, h + '_*.png'))[0]
        im = Image.open(png).convert('RGBA')
        for j in js: do_job(im, j, log)
        if prev:
            os.makedirs(prev, exist_ok=True)
            for n, j in enumerate(js):
                x0, y0, x1, y1 = j['box']
                a = Image.open(png).convert('RGBA').crop((x0 - 20, y0 - 20, x1 + 60, y1 + 20))
                b = im.crop((x0 - 20, y0 - 20, x1 + 60, y1 + 20))
                sh = Image.new('RGBA', (a.width, a.height * 2 + 4), (60, 60, 90, 255))
                sh.alpha_composite(a, (0, 0)); sh.alpha_composite(b, (0, a.height + 4))
                s = min(3, 900 / sh.width)
                sh.resize((int(sh.width * s), int(sh.height * s))).convert('RGB').save(os.path.join(prev, f"{h}_{n}_{j['orig'][:12].replace(' ', '_').replace('!', '')}.png"))
        # grava phyre
        ph = os.path.join(src, h + '.phyre')
        b = open(ph, 'rb').read()
        w, hh, hdr = dims(b)
        import io
        from phyre_tex import encode_patch, check_dxt5
        st = ImageOps.flip(im); data, nblk, chg = encode_patch(st, b[hdr:])
        nbad, worst = check_dxt5(st, data, chg)
        log.append(f'{h} compressão: {nblk} blocos recodificados, ruins {nbad}, pior erro {worst:.1f}')
        open(os.path.join(out, h + '.bin'), 'wb').write(b[:hdr] + data)
    print('\n'.join(log))

if __name__ == '__main__':
    main(*sys.argv[1:])
