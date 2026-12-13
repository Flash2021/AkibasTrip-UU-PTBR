"""Gera o arquivo de teste (gametext US com 7 textos em PT-BR acentuado)."""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from formats import read_gametext, write_gametext

b = open(os.path.join(ROOT, 'extraido', '6565F7CC.bin'), 'rb').read()
x, s, offs = read_gametext(b)
chg = {
    10015: 'Opções',
    10521: 'Sim',
    10520: 'Deseja sair do jogo?\nTeste: áàâãéêíóôõúç ÁÀÂÃÉÊÍÓÔÕÚÇ',
    7430: 'Sair do Jogo',
    1054: 'Configurações da câmera. (ç ã õ ê)',
    1055: 'Configurações de áudio.',
    1056: 'Configurações de vídeo.',
}
for k, v in chg.items():
    print(k, repr(s[k]), '->', repr(v)); s[k] = v
os.makedirs(os.path.join(ROOT, 'teste_patch'), exist_ok=True)
open(os.path.join(ROOT, 'teste_patch', '6565F7CC.bin'), 'wb').write(write_gametext(x, s, offs))
