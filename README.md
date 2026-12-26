# Akiba's Trip: Undead & Undressed — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/AkibasTrip-UU-PTBR/releases/latest)** (`AkibasTrip_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Retradução completa para português do Brasil, feita do zero a partir do **texto japonês** (o inglês serviu só de referência).

- Menus, itens, missões, mensagens e tutoriais
- Todas as cenas da história, incluindo a rota da Kati (DLC)
- Falas de rua dos NPCs e comentários dos parceiros
- Títulos de tela que eram imagens e a tela "CARREGANDO"
- Vídeo do prólogo (o texto que sobe na tela no começo do jogo)

Piadas, memes e referências otaku foram mantidos, assim como os honoríficos (-san, -chan, -kun, -sama, senpai, nii-nii...). Nomes japoneses na ordem do Japão (sobrenome primeiro).

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | Tradução: `gametext/`, `cenas/`, `tasktext/` (`pt/*.tsv`) e os lotes com o texto original; `texturas/titulos.tsv` |
| `dados/` | Textos originais extraídos (cenas, tabelas, falas pareadas JP/EN, TaskChangeText) |
| `DOCUMENTACAO_PERSONAGENS_E_ESTILO.md` | Vozes dos personagens, glossário e regras de estilo |
| `texturas/` | Texturas com texto: `original_en/` e `pt/` (PNG, para comparar) |
| `prologo_video/` | Vídeo do prólogo em português, o texto e os scripts usados para refazê-lo |
| `ferramentas/` | Scripts Python (`volume.dat`, cenas, tabelas, texturas Phyre DXT5, build) |
| `instalador/` | Script do Inno Setup, patcher em C# (`patcher/AkibaPTBR.cs`), LEIAME e imagens |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 com Pillow, numpy, scipy, opencv-python-headless e quicktex, o .NET Framework 4 (csc), Inno Setup 6 e o jogo da Steam instalado. Execute na pasta do repositório.

1. `python ferramentas/copia_originais.py "<pasta do jogo>"` — guarda o índice original do `volume.dat` em `backup/`, extrai para `extraido/` os 4.790 arquivos originais que as ferramentas leem e exporta as texturas de interface para `analise/texturas_png`, conferindo o SHA-1 de tudo. Funciona também com o jogo já traduzido (usa o índice guardado em `PTBR_Traducao`).
2. `python ferramentas/build_gametext.py`, `python ferramentas/build_tasktext.py` e `python ferramentas/build_cenas.py extraido traducao/cenas/pt build/patch` — geram os textos em `build/patch`.
3. `python ferramentas/build_texturas.py` — gera as texturas em `build/patch`.
4. Copie `prologo_video/prologo_ptbr.mp4` para `instalador/payload/`.
5. `python ferramentas/build_instalador.py "<pasta do jogo>/volume.dat"` — gera `instalador/payload/payload.bin`. Compile `instalador/patcher/AkibaPTBR.cs` (csc do .NET 4) e `instalador/AkibaTrip_PTBR.iss` no Inno Setup 6.

Seguindo esses passos, os 545 arquivos e o `payload.bin` saem iguais aos do instalador publicado.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a ACQUIRE Corp. / XSEED Games.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
