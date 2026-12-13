"""Texturas Phyre D3D11 (RYHPT/11XD, DXT5 sem mipmap) do Akiba's Trip U&U.
Os pixels ficam no fim do arquivo; o cabeçalho vem antes e não muda.
  phyre_tex.py topng  arq.phyre saida.png        (descobre largura/altura pelo tamanho)
  phyre_tex.py frompng arq.phyre editado.png saida.phyre
"""
import sys, io, struct
from PIL import Image

def dims(b):
    # procura no cabeçalho um par (largura, altura) potência de 2 cujo DXT5 caiba exatamente no fim
    best = None
    for o in range(0, min(len(b), 8192) - 8):
        w, h = struct.unpack_from('<II', b, o)
        if 16 <= w <= 8192 and 16 <= h <= 8192 and w & (w - 1) == 0 and h & (h - 1) == 0:
            n = w * h  # DXT5 = 1 byte/pixel
            hdr = len(b) - n
            # o par certo fica logo antes de "PTexture2D"; ficar com o último encontrado antes dele
            lim = b.find(b'PTexture2D\0DXT')
            if 0 < hdr <= 8192 and (lim < 0 or o < lim) and (best is None or o > best[3]):
                best = (w, h, hdr, o)
    if not best:
        raise ValueError('dimensões não encontradas')
    return best[:3]

def dds_header(w, h):
    hdr = bytearray(128)
    struct.pack_into('<4sIIIIIII', hdr, 0, b'DDS ', 124, 0x81007, h, w, w * h, 0, 1)
    struct.pack_into('<II4s', hdr, 76, 32, 4, b'DXT5')
    struct.pack_into('<I', hdr, 108, 0x1000)
    return bytes(hdr)

def encode_dxt5(im):
    """Codifica RGBA (já na orientação armazenada) em DXT5/BC3 com etcpak.
    O codificador DXT5 do Pillow erra alguns blocos (letras com 'buracos'), por isso não é usado."""
    # quicktex (rgbcx, nível 18 = qualidade máxima); etcpak deixava serrilhado em bordas de duas cores
    import quicktex.s3tc.bc3 as bc3
    from quicktex import RawTexture
    im = im.convert('RGBA')
    raw = RawTexture.frombytes(im.tobytes(), im.width, im.height)
    return bc3.BC3Encoder(18).encode(raw).tobytes()

def encode_patch(im, orig_data):
    """Codifica só os blocos 4x4 que mudaram; os demais mantêm os bytes originais (sem perda nova).
    im: imagem na orientação armazenada. Devolve (dados, nº de blocos recodificados)."""
    import numpy as np
    im = im.convert('RGBA'); w, h = im.size
    new = np.asarray(im)
    old = np.asarray(decode_dxt5(orig_data, w, h))
    diff = (new != old).any(axis=2).reshape(h // 4, 4, w // 4, 4).any(axis=(1, 3))
    enc = encode_dxt5(im)
    out = bytearray(orig_data)
    idx = np.flatnonzero(diff.ravel())
    for i in idx:
        out[i * 16:(i + 1) * 16] = enc[i * 16:(i + 1) * 16]
    return bytes(out), len(idx), diff

def check_dxt5(im, data, only=None):
    """Devolve (nº de blocos 4x4 com erro médio > 24, pior erro médio) entre a imagem e a versão codificada."""
    import numpy as np
    im = im.convert('RGBA'); w, h = im.size
    a = np.asarray(im).astype(np.int16); b = np.asarray(decode_dxt5(data, w, h)).astype(np.int16)
    e = np.abs(a - b).mean(axis=2).reshape(h // 4, 4, w // 4, 4).mean(axis=(1, 3))
    if only is not None: e = e * only
    return int((e > 24).sum()), float(e.max())

def decode_dxt5(data, w, h):
    return Image.open(io.BytesIO(dds_header(w, h) + data)).convert('RGBA')

def topng(src, dst):
    b = open(src, 'rb').read()
    w, h, hdr = dims(b)
    Image.open(io.BytesIO(dds_header(w, h) + b[hdr:])).convert('RGBA').save(dst)
    print(f'{w}x{h} cabeçalho {hdr}')

def frompng(src, png, dst):
    b = open(src, 'rb').read()
    w, h, hdr = dims(b)
    im = Image.open(png).convert('RGBA')
    assert im.size == (w, h), (im.size, w, h)
    data, n, chg = encode_patch(im, b[hdr:])
    print('blocos recodificados', n, 'ruins/pior', check_dxt5(im, data, chg))
    open(dst, 'wb').write(b[:hdr] + data)
    print('ok', len(b[:hdr] + data) == len(b))

if __name__ == '__main__':
    {'topng': topng, 'frompng': frompng}[sys.argv[1]](*sys.argv[2:])
