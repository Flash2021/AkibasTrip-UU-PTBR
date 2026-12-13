# Akiba's Trip: Undead & Undressed — Guia de Localização PT-BR
### Vozes dos personagens, glossário e regras de estilo
*Versão 1 — 05/12/2026. Base: texto japonês do jogo (versão Steam atual, build 11961331, com a DLC "Kati's Route"). O inglês (XSEED) serve só como referência.*

---

## 1. Filosofia da tradução

1. **O original é o japonês.** O inglês da XSEED é uma localização livre: troca piadas, cria trocadilhos novos ("Brotato", "Brotagonist") e às vezes muda o sentido. Quando JP e EN divergirem, **vale o JP**.
2. **Público: fãs de anime.** Mantemos o que o fã brasileiro já conhece: honoríficos, "senpai", "otaku", referências a memes japoneses e a animes. Uma referência que o inglês "achatou" deve ser recuperada.
3. **Natural antes de literal.** A frase tem que soar como gente falando português, não como tradução. Nada de "eu sou mais de uma pessoa de cachorro".
4. **Cada personagem tem uma voz.** Dá para saber quem fala só pelo texto. As fichas da seção 3 são a referência obrigatória.
5. **Piada boa se adapta, não se explica.** Se um trocadilho japonês não funciona em PT, criamos um equivalente com o mesmo espírito, sem notas de rodapé.

---

## 2. Regras técnicas (não quebrar o jogo)

| Elemento | O que é | Regra |
|---|---|---|
| `<player>` | Nome do protagonista (padrão: Nanashi) | **Nunca traduzir nem remover.** Evitar flexão de gênero colada ao nome. |
| `<sister>` | Nome da irmã (padrão: Nana) | Mesma regra. |
| `<n>`, `<h>:<m>:<s>`, `<string>`, `<voice>`, `<skin>` | Variáveis numéricas e de texto | Manter exatamente. |
| `~cffd700ff[Texto]~cffffffff` | Cor (amarelo) de destaque | Manter os códigos; traduzir só o texto entre eles. |
| `\n` / `<lf>` | Quebra de linha | Na caixa de diálogo cabem **~60 caracteres por linha, 3 linhas**. Quebrar manualmente. |
| `①`–`⑳`, `□△○✕` | Ícones de botão e bônus | Manter. |
| Acentos | A fonte suporta á à â ã é ê í ó ô õ ú ç (confirmado em jogo) | Usar normalmente. |

**Tamanho:** o PT costuma ser 20–30% mais longo que o JP/EN. Em **menus**, priorizar a forma curta ("Configurações" → "Config." só se não couber). Em **diálogo**, reescrever a frase antes de cortar sentido.

**Reorganizar em vez de encurtar (autorizado pelo usuário):** uma linha pode passar do tamanho da linha em inglês se as quebras forem redistribuídas para caber na mesma caixa (até ~68 caracteres visíveis por linha, sem passar do número de linhas do JP/EN). **Sincronia com o áudio:** só se reorganiza dentro da MESMA tela/registro. Nunca mover parte de uma fala para outro registro de cena: cada registro tem a própria voz (voice ID) e a fala deve corresponder ao que está sendo dito naquele áudio.

---

## 3. Fichas dos personagens

> O "ID" é o número do falante nos arquivos de cena. Ele serve para eu atribuir as falas automaticamente. A coluna *Pronomes JP* mostra como o personagem fala no original.

### 3.1 Nanashi — o protagonista (`<player>`)
- **IDs:** 2 (pensamentos, entre parênteses) e escolhas de diálogo.
- **JP:** usa **俺 (ore)**, fala casual de rapaz otaku, auto-irônico; nas escolhas às vezes é exageradamente cômico ("俺ほどの男になるとレア度が匂いでわかる").
- **PT-BR:** jovem otaku brasileiro, casual e meio bobo, mas de bom coração. Usa "cara", "tipo", "véi" com moderação. Pensamentos entre parênteses em tom de monólogo interno.
- **Exemplo:** （起きたら夢だった……っていうのを期待してたんだけどな……）
  → *(Eu meio que esperava acordar e descobrir que era tudo um sonho... Mas né.)*

### 3.2 Shizuku Tokikaze 刻風 雫 — heroína principal
- **IDs:** 3 (principal), 15 (prólogo, antes de se apresentar).
- **JP:** 私, chama o protagonista de **「<player>君」**, fala calma, gentil e um pouco formal; usa わ/わよ suave ("正直、みんなあきらめていたのかも知れないわ"). Séria nos assuntos dos Yagami, protetora com a irmã.
- **PT-BR:** educada, serena, frases completas, quase nenhuma gíria. Trata o protagonista como **"<player>-kun"** (manter o honorífico: o público entende e passa a intimidade dela). Tom de "princesa vampira" que vive há muito tempo, mas doce.
- **Exemplo:** ……霖、貴女のせいではないわ…… → *...Rin, não foi culpa sua.*

### 3.3 Rin Tokikaze 刻風 霖 — irmã de Shizuku, idol "Rin"
- **IDs:** 4 (principal), 27 (fase "misteriosa", antes de se revelar).
- **JP:** dupla personalidade de fala:
  - Com a irmã e no modo "mocinha", usa **ですの / ですわ** (ojou-sama) e chama Shizuku de **「ねえさま」**.
  - Como idol ou irritada, usa **あたし**, é mandona e tsundere ("ねえさまの下僕！ぼさっとしてないで…").
  - Chama o protagonista de **下僕** ("capacho") e de "眷属 da ねえさま" ("vassalo da Nee-sama").
- **PT-BR:** "Nee-sama" para Shizuku (manter). Fala de patricinha mandona, com toque teatral de idol; mistura frases chiques com xingamentos (contraste cômico). Ex.: *"Ei, capacho da Nee-sama! Pare de ficar aí parado e me leve até a Rua Central!"* / *"Um capacho dando palpite no MEU plano? Está cem mil anos-luz atrasado!"* No ID 27 (misteriosa): seca, cortante, frases curtas.
- **Bordão de idol:** energia de palco, fala com "os fãs".

### 3.4 Tohko Sagisaka 鷺坂 登子 (Tohko)
- **ID:** 5.
- **JP:** あたし, fala direta e esquentada; chama o protagonista de **「コイツ」** ("esse aí"); expressões como 「アッタマきちゃう！」. Tsundere clássica, líder prática do grupo.
- **PT-BR:** menina brava e enérgica, gíria leve ("que saco!", "tô possessa!", "me poupe!"). Chama o protagonista de "esse mané", "esse idiota". Esconde o carinho com grosseria.
- **Exemplo:** アッタマきちゃう！ → *Que raiva!*

### 3.5 Kati Räikkönen カティ・ライコネン — a maid finlandesa (estrela da DLC)
- **IDs:** 6 (principal), 109 (cenas de cosplay / Striprism).
- **JP:** japonês de estrangeira, escrito com **katakana fora do lugar** (デス, マス, ですネ, ヨ, カー), chama o protagonista de **「センパイ」** e usa サン/チャン grudados nos nomes (霖チャン, 霞会サン, シャチョサン). Otaku fervorosa, fala de animes (Striprism) e cosplay com entusiasmo infantil, às vezes troca palavras (malapropismos).
- **PT-BR — "sotaque" da Kati:**
  - Chama o protagonista de **"Senpai!"** (sempre).
  - Usa **"-san" e "-chan"** nos nomes: "Rin-chan", "Kasugai-san", "Shacho-san".
  - Gramática *quase* certa, com escorregões fofos: trocar artigo e gênero de vez em quando ("o cosplay é muito fofa!"), ordem de palavras levemente estranha, alongamentos ("Muuuito!", "Nééé?").
  - Termina frases com **"ne?"** e **"desu!"** em momentos de empolgação, imitando o katakana do JP ("Vamos assistir Striprism SDX juntos, desu!").
  - **Não exagerar:** no máximo 1–2 marcas por fala, para não cansar e manter a legibilidade.
  - **Na DLC, possuída pela Maahinen:** perde o tom fofo, frases quebradas, repetitivas, sinistras ("Odeio... os humanos... odeio...").
- **Exemplo:** 魔骸者っぽい人をみかけたら、すぐに連絡！　……ですネ。
  → *Se a gente ver alguém com cara de Magaimono, avisa na hora! ...Né, desu?*

### 3.6 Shion Kasugai 霞会 志遠 — ex-CEO do Grupo Kasugai, cientista
- **ID:** 7.
- **JP:** 私, fala de mulher adulta, sofisticada e irônica (わよ, かしら, ねぇ); chama o protagonista de **「<player>君」** e Shizuku de **「雫ちゃん」**. Provocadora, adora ciência ("研究対象としては、非常に興味深い"), zomba da geração do protagonista ("ゆとり世代").
- **PT-BR:** "mulher de negócios sarcástica". Vocabulário culto com ironia. Trata os mais novos com condescendência carinhosa: "<player>-kun", "Shizuku-chan".
- **Referência a manter:** ゆとり世代 ("geração yutori", a geração "mimada" do Japão) → adaptar para *"geração mimimi"* ou *"essa geração de hoje em dia"*.

### 3.7 Nana — a irmã mais nova (`<sister>`)
- **ID:** 8.
- **JP:** chama o protagonista de **「にぃに」** (nii-nii, forma fofa e mimada de "irmão"). Fala monótona e deadpan; às vezes **narra a si mesma em 3ª pessoa** ("妹はモグラに戻ります" = "A irmã volta para a MOGRA") e fala como se fosse uma "personagem de irmã caçula" ("妹キャラが二人…"). Costureira genial e mercenária com o dinheiro do irmão.
- **PT-BR:** **"Nii-nii"** (manter; o inglês trocou por trocadilhos "Brotato", que não fazem sentido para nós). Fala neutra, sem emoção, com frases de "relatório". Mantém a 3ª pessoa: *"A irmãzinha vai voltar pra MOGRA agora."*
- **Exemplo:** にぃにが死にかけたと聞いて。 → *Ouvi dizer que o Nii-nii quase morreu.*

### 3.8 Master (Pops) マスター — dono da MOGRA, líder dos vigilantes
- **ID:** 11.
- **JP:** usa **わし** (jeito de homem mais velho), fala bonachona de tiozão do bairro, às vezes áspera (ねぇ, ゾ).
- **PT-BR:** "tiozão gente boa de bar": "rapaz", "meu filho", "cê", "tá". O inglês deu a ele um sotaque caipira americano, mas aqui usamos só o **coloquial de tio paulistano ou carioca**, sem caricatura regional.
- **Nome:** **"Master"** (é como os otakus chamam o dono de café ou bar no Japão). O "Pops" do EN não existe no JP.

### 3.9 Kaito 戒斗
- **ID:** 12.
- **JP:** ぜ, だろ, gíria de internet e memes do 2channel (「〜な件について」, 「オブラートに包め」). Otaku "zoeiro" da turma.
- **PT-BR:** gírias de fórum e internet BR ("mano", "kkk" não; "na moral", "sério isso?", "cara..."). Recriar os memes com equivalentes ("Sobre o fato de ela estar visivelmente desviando o olhar..." soa como post de fórum).

### 3.10 Yuto 悠斗
- **ID:** 13.
- **JP:** 僕, fala analítica, educada, o "cérebro" do grupo.
- **PT-BR:** rapaz racional, frases organizadas, vocabulário um pouco mais formal. Sem gírias.

### 3.11 Zenya Amo 天羽 禅夜 — antagonista do jogo base (aliado na DLC)
- **ID:** 10.
- **JP:** 俺 / 私 conforme a cena, tom grandioso de vilão. Na DLC revela o lado otaku orgulhoso: 「俺はっ！　俺は、オタクだっ！」. Chama o protagonista de **「我が好敵手」** (meu rival).
- **PT-BR:** vilão teatral de anime. Na DLC, "rival que virou aliado", meio shonen ("Meu eterno rival!").

### 3.12 Soga Kagutsuki 輝月 宗牙 — vilão da DLC (Yagami)
- **ID:** 9 (e provavelmente 98 nas cenas finais).
- **JP:** fala arcaica e fria (〜だろう, 〜がいい, お前/君), manipulador. Para Shizuku e Rin era um "irmão mais velho".
- **PT-BR:** vilão elegante, calmo, levemente arcaico ("Aceite seu destino", "Que assim seja"). Nunca grita, exceto em combate.

### 3.13 Koma Sakaguchi 坂口 興馬 — diretor da Daishihon
- **ID:** 14.
- **JP:** educado e corporativo, mas medroso; gagueja quando ameaçado (「は、はひっ……も……ももも、申し訳ありません」).
- **PT-BR:** executivo puxa-saco e covarde. "C-c-claro, senhor!", "Mil perdões!".

### 3.14 Personagens secundários e NPCs
| ID | Quem (provável) | Voz PT-BR |
|---|---|---|
| 22 | Cientista da organização (prólogo) | Frio, cordial e sinistro ("Parabéns, você passou no teste de compatibilidade...") |
| 28 | Chefe Magaimono (boss) | Vilão arrogante e explosivo ("Seus vermes!") |
| 30 | Gerente da Arena (fala de オネエ, "okama") | Afetado e teatral, alongando vogais ("Que lindooo, querido!"). Respeitoso, **sem tom pejorativo**. |
| 98 | Yagami nas cenas finais (provavelmente Soga, a confirmar) | Fala entrecortada, de despedida |
| 105 | Executivo da Daishihon (DLC) | Cientista ganancioso e covarde |
| 1 | Narrador (minigame Striprism e lendas) | Narração épica de anime mágico |
| 114–116 | Striprism (Pinkrism, Bluerism, Yellowrism — nomes do JP ピンク/ブルー/イエローリズム; o EN trocou para Ambrism/Sapphrism) | Falas de transformação de *magical girl* |

---

## 4. Glossário (decisões de terminologia)

> Todas as decisões abaixo foram aprovadas em 05/12/2026.

| JP | EN (XSEED) | PT-BR | Motivo |
|---|---|---|---|
| 魔骸者（まがいもの） | Synthister | ✅ **Magaimono** (sing./pl. invariável: "um Magaimono", "os Magaimono") | Leitura oficial do jogo; trocadilho com 紛い物 ("imitação, falsificado"). Combina com "Yagami". |
| ヤガミ / 夜咬 | Nighteater | ✅ **Yagami** | Nome do clã no original |
| 眷属 (kenzoku) | familiar | ✅ **Vassalo / vassala** | Vínculo de sangue e lealdade a uma linhagem nobre; combina com o tom cerimonial de Shizuku ("Em nome de Shizuku Tokikaze, eu ordeno...") |
| 下僕 (geboku) | minion | ✅ **Capacho** | Xingamento da Rin; contraste cômico com a fala de ojou-sama ("Capacho é sempre capacho mesmo!") |
| 自警団 / アキバ自警団 | Akiba Freedom Fighters | ✅ **Guardiões de Akiba** (provisório; "guardião/guardiã" para membros) | Escolha do usuário |
| ぽつり。 | Pitter | ✅ **Potsuri.** (com ponto) | Paródia do Twitter (つぶやく = "murmurar"). Verbo: **potsurar** ("Vou potsurar isso!"); post: **um potsuri**; feed: **a TL do Potsuri.**; viralizar: **bombar no Potsuri.** O "plip" do EN vira "potsurar". |
| マスター | Pops | ✅ **Master** | Cultura de café japonês |
| モグラ | MOGRA | ✅ **MOGRA** | Nome do bar (existe de verdade em Akiba) |
| アキバ / 秋葉原 | Akiba / Akihabara | ✅ **Akiba / Akihabara** | Igual |
| センパイ | (removido) | ✅ **Senpai** | Fala da Kati |
| にぃに | Brotato, Brody... | ✅ **Nii-nii** | Fala da Nana |
| ねえさま | sister | ✅ **Nee-sama** | Fala da Rin |
| 〜君 / 〜ちゃん / 〜さん | (removidos) | ✅ **-kun / -chan / -san** | Manter quando o JP usa |
| 〜様 / 〜殿 / 〜先輩 / 〜たん / 〜っち etc. | (removidos) | ✅ **-sama / -dono / -senpai / -tan / -cchi** | **Regra geral (pedido do usuário): manter TODO sufixo honorífico exatamente onde o JP usa** — falas, e-mails, diário e textos de sistema. Não inventar sufixo onde o JP não tem. Formas de tratamento também ficam: にぃに → "Nii-nii", お兄ちゃん → "Onii-chan", 姉さま → "Nee-sama", ご主人様 → "Goshujin-sama", 社長さん → "Shachou-san". |
| ストリップ / 脱衣 | strip | ✅ **Strip / despir** | "Strip" é marca do jogo (Strip Skills, Force Strip) |
| ストリプリズム | Striprism | ✅ **Striprism** | Anime fictício do jogo |
| マーヒネン | Maahinen | ✅ **Maahinen** | Folclore finlandês, nome próprio |
| アーク | Ark | ✅ **Arca** | |
| 大師本製薬 | Daishihon Pharmaceuticals | ✅ **Farmacêutica Daishihon** | |
| 魔街 / 魔街計画 | Dark Utopia | ✅ **Cidade Demoníaca / Plano Cidade Demoníaca** | Plano do Soga |
| フォースオブウィル | Force of Will | ✅ **Force of Will** | Nome do aparelho, mantido |
| 禅夜バースト | Zenya Burst | ✅ **Zenya Burst** | |
| カゲヤシ | Mr. Tiddles (senha) | ✅ **Kageyashi** | Senha da missão da Magi; o EN trocou a piada |
| 霞会さん (diário do protagonista) | Ms. Kasugai | ✅ **Kasugai-san** | Vira "Shion" no diário da rota dela |
| 霞会 | Kasugai | ✅ **Kasugai** | |

### 4.1 Lugares e termos de interface (fixados durante a tradução)

| JP | EN | PT-BR |
|---|---|---|
| 裏通り | Side Streets / Back Street | **Rua dos Fundos** |
| 中央通り | Main Street | **Avenida Central** (北東 = Nordeste, etc.) |
| 電気街改札口 | Electric Town Exit | **Saída Cidade Elétrica** |
| クローゼット | closet | **Guarda-roupa** |
| 合成 | Fuse | **Fundir** |
| 好感度 | affection level | **Afinidade** |
| 妹 (em textos de sistema) | little sister | **sua irmã / irmãzinha** |
| ネギ | leek | **alho-poró** (piada da Miku mantida) |
| 依頼主 | client | **cliente** |
| 食べた/使ったエリアにいる間、〜 | When eaten/used... within the area | **"Na área onde comer/usar/ler, …"** + efeito: 力がわく = *fica mais forte*; 打たれ強くなる = *fica mais resistente*; 運が良くなる = *fica mais sortudo*; 物覚えが良くなる = *aprende mais rápido*; 何かが良くなる = *alguma coisa melhora*. Intensidade: ちょっとだけ = *um pouquinho*, 微妙に = *levemente*, かなり = *bem*, 恐ろしいほど = *absurdamente*; 気がする = *"Ou é o que parece."* |
| スマート本 / 薄い本 | indie comic | **Doujinshi** (薄い本, "livro fino", é a gíria otaku para doujinshi, quase sempre +18; em PT-BR o fandom diz "doujin/doujinshi"). うすくない薄い本 = "Doujinshi Tijolão" (piada de ser grosso; "tijolão" = livro grossíssimo) |
| (上) / (下) em nomes de roupa | (Upper) / (Bottom) | **(Superior) / (Inferior)** — peça de cima/de baixo de um conjunto (ex.: "Roupa da Touka (Superior)") |

---

## 5. Referências japonesas a preservar (o inglês tirou)

| JP | O que é | Como fazer em PT-BR |
|---|---|---|
| 「〜な件について」 | Meme do 2channel ("sobre o fato de que...") | Imitar título de post: *"Sobre a parte em que ela claramente desviou o olhar"* |
| ゆとり世代 | Geração "relaxada" japonesa | *"geração mimimi"* / *"essa juventude de hoje"* |
| 千年に一度の奇跡 | Exagero típico ("milagre de uma vez a cada mil anos") | *"um milagre de mil em mil anos"* |
| 痛T (ita-shirt) | Camiseta otaku "constrangedora" | *"camiseta ita"* ou *"camiseta otaku vergonhosa"* |
| オブラートに包め | "Embrulha em papel de arroz" (fala com tato) | *"dourar a pílula"* |
| 中二 / 厨二 | Síndrome da 8ª série | ✅ **"chuunibyou"** (fã conhece) |
| 妹キャラ | Arquétipo "personagem irmãzinha" | *"personagem de irmãzinha"* |
| ご主人様 | "Mestre" (fala de maid) | *"Goshujin-sama"* em contexto de maid café |
| Lojas reais (ソフマップ, ラムタラ, COMIC ZIN...) | Lojas de Akihabara | **Não traduzir a marca** (grafia do logotipo: sofmap, animate, TSUKUMO). Traduzir só o sufixo: 本店 = *Loja Principal*; 本館 = *Prédio Principal*; 新館 = *Prédio Novo*; ○館 = *Prédio ○*; N号店/N號店 = *Loja Nº N*; 中央通店 = *Loja Avenida Central*. ヤマダ電機 = YAMADA DENKI (o EN errou "YAMATA"). ラジオ会館 = *Rádio Kaikan* / 〜周辺 = *Área da Rádio Kaikan*. ホンキホーテ (paródia da Don Quijote) = *Hon Quixote* |
| マイコー笠原 (ルー語) | Fala misturando inglês no japonês, estilo Lou Oshiba | Manter o inglês macarrônico: *falling down, no paper, shock, looking, sit down*; シューベン(公衆便所) = *BanPub (banheiro público)*; ＮＥ = *NÉ* |

---

## 6. Ordem de trabalho
1. **gametext** (interface, itens, missões): ~6.500 textos únicos.
2. **Cenas da história** (jogo base): ~6.600 falas.
3. **DLC Kati's Route**: ~1.000+ falas (sem tradução anterior).
4. **Falas de campo e batalha** (TaskChangeText): ~6.900 textos.
5. **Texturas** com texto em imagem ("OPTIONS", "Your Avatar", "Current Outfit"...).
6. Instalador.
