"""Gera TODAS as texturas traduzidas em build/patch, na ordem certa (cada etapa parte da anterior):
  1) tex_jobs.py   (titulos.tsv: letreiros, menus, minigames, rótulos)
  2) tex_setup.py  (criação de personagem: letras vazadas no alfa)  — usa o 0B08A053 do passo 1
  3) tex_extra.py  (Ataque/Defesa em arco, NOVO! do mapa)            — usa 8D202375/FFC821D8 do passo 1
  4) tex_aviso.py  (tela de aviso)
  5) tex_mundi.py  (nomes de rua do mapa-múndi)
  6) OPÇÕES        (titulo redesenhado: traducao/texturas/E6570D13_option_pt.png)
Uso: python build_texturas.py   (prévias vão para comparar_texturas/_build)"""
import os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'ferramentas'); SRC = os.path.join(R, 'analise', 'texturas_png'); OUT = os.path.join(R, 'build', 'patch')
PRV = os.path.join(R, 'comparar_texturas', '_build')
os.makedirs(OUT, exist_ok=True); os.makedirs(PRV, exist_ok=True)
def run(*a):
    print('>>', os.path.basename(a[0]), flush=True)
    subprocess.run([sys.executable, '-I', '-W', 'ignore', *a], check=True)
run(os.path.join(F, 'tex_jobs.py'), os.path.join(R, 'traducao', 'texturas', 'titulos.tsv'), SRC, OUT)
run(os.path.join(F, 'tex_setup.py'), SRC, OUT, os.path.join(PRV, 'setup.png'))
run(os.path.join(F, 'tex_extra.py'), SRC, OUT, PRV)
run(os.path.join(F, 'tex_aviso.py'), SRC, OUT, os.path.join(PRV, 'aviso.jpg'))
run(os.path.join(F, 'tex_mundi.py'), SRC, OUT, PRV)
run(os.path.join(F, 'tex_retoques.py'), SRC, OUT, PRV)
run(os.path.join(F, 'phyre_tex.py'), 'frompng', os.path.join(R, 'traducao', 'texturas', 'E6570D13_original.phyre'),
    os.path.join(R, 'traducao', 'texturas', 'E6570D13_option_pt.png'), os.path.join(OUT, 'E6570D13.bin'))
print('ok')