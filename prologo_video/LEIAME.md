# Vídeo do prólogo

O texto do prólogo (`lang_us/movie/mov_110_prologue_win32.mp4`, 52 s) faz parte da imagem do vídeo, então o vídeo foi refeito.

- `prologo_ptbr.mp4`: o vídeo pronto, em português.
- `pt.txt`: texto em português, traduzido do japonês.
- `letra.py`: monta o alfabeto com as letras do próprio vídeo (os acentos são desenhados).
- `an.py`, `f1.py`, `f4.py`, `f6.py`, `f7.py`, `f8.py`, `vin.py`, `cam.py`, `f9.py`, `g1.py`: reconstroem o fundo sem texto, juntando as versões do vídeo em cada idioma que vêm no jogo.
- `monta.py`, `roda.py`: colocam o texto em português com a mesma rolagem e geram o vídeo (áudio original).
- `resto.py`: teste que acompanha a rolagem e mostra sobras de letra.

São scripts de trabalho: usam arquivos intermediários gerados a partir do jogo, que não estão aqui. O vídeo pronto também vai dentro do instalador, que guarda o original e o devolve ao desinstalar.
