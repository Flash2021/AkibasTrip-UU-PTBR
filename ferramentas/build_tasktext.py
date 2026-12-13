"""Gera o TaskChangeText traduzido (US 8966168F.bin).
Uso: build_tasktext.py [--saida DIR]   (padrão: build/patch)
- Lê traducao/tasktext/fila.json e traducao/tasktext/pt/*.tsv ('ID<TAB>PT', \\n escapado)
- Strings não traduzidas ficam em inglês.
- Formato: u32 n, (n+1) entradas de 12 bytes (offset, bytelen, flag), dados UTF-16LE contíguos;
  bytelen inclui 2 caracteres NUL finais; entrada vazia = (0,0,0); flags preservados.
- Antes de gravar, confere que reconstruir o original sem traduções dá bytes idênticos.
"""
import sys, os, json, glob, struct, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from tasktext import parse

unesc = lambda s: s.replace('\\n', '\n').replace('\\t', '\t').replace('\\\\', '\\')
VAR = re.compile(r'<[a-zA-Z_]+>')

def build(orig, strings):
    n = struct.unpack_from('<I', orig, 0)[0]
    flags = [struct.unpack_from('<III', orig, 4 + i * 12)[2] for i in range(n + 1)]
    head, data = [struct.pack('<I', n)], []
    pos = 4 + (n + 1) * 12
    for s, fl in zip(strings, flags):
        if s is None:
            head.append(struct.pack('<III', 0, 0, fl)); continue
        raw = s.encode('utf-16le') + b'\0\0\0\0'  # original: sempre 2 caracteres NUL no fim
        head.append(struct.pack('<III', pos, len(raw), fl))
        data.append(raw); pos += len(raw)
    return b''.join(head + data)

def main():
    out = os.path.join(ROOT, 'build', 'patch')
    if '--saida' in sys.argv: out = sys.argv[sys.argv.index('--saida') + 1]
    orig = open(os.path.join(ROOT, 'extraido', '8966168F.bin'), 'rb').read()
    strings = parse(orig)
    assert build(orig, strings) == orig, 'round-trip do original falhou'
    fila = {x['id']: x for x in json.load(open(os.path.join(ROOT, 'traducao', 'tasktext', 'fila.json'), encoding='utf-8'))}
    done = errs = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'traducao', 'tasktext', 'pt', '*.tsv'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            line = line.rstrip('\r\n')
            if not line or line.startswith('#'): continue
            i, _, t = line.partition('\t')
            x = fila[int(i)]; t = unesc(t)
            if sorted(VAR.findall(t)) != sorted(VAR.findall(x['en'])):
                errs += 1; print(f'ERRO {os.path.basename(f)}:{ln} variáveis'); continue
            for k in x['idx']: strings[k] = t
            done += 1
    if errs: print('abortado:', errs, 'erros'); return 1
    new = build(orig, strings)
    assert parse(new) == strings
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, '8966168F.bin'), 'wb').write(new)
    print(f'traduzidas {done}/{len(fila)}  tamanho {len(orig)} -> {len(new)} bytes')
    return 0

if __name__ == '__main__':
    sys.exit(main())
