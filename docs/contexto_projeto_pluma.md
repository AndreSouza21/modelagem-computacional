# Contexto do projeto: detecção e análise de pluma em vídeo (Modelagem Computacional)

> Arquivo de contexto gerado em 23/11/2026 a partir de uma longa conversa com o Claude (claude.ai). Objetivo: permitir que qualquer IA (ou o próprio Claude em outra conversa) entenda o projeto, o que já foi analisado, o que está resolvido, o que falta e qual deve ser o próximo passo, recebendo apenas este arquivo e os arquivos do projeto (`pluma.zip` e `atv-pinho.ipynb`).

---

## 0. Como usar este arquivo (instruções para a IA que o ler)

1. **Idioma e tom:** o usuário escreve em português do Brasil. Responda em português, de forma direta, sem rodeios. Ele quer entender o conceito por trás de cada decisão, não só receber código.
2. **Princípio de trabalho do usuário (dito explicitamente):** *"não quero adicionar coisas por capricho"*. Toda sugestão de mudança deve ser justificada por um requisito do PDF da professora (seção 2 deste arquivo) ou por um erro concreto encontrado. Se não houver justificativa, não proponha.
3. **Estilo de código do usuário:** ele prefere que o código siga o estilo dele (variáveis em português, poucos comentários, funções curtas e diretas), em vez de código genérico. Em um dos notebooks ele usa `while` com índice manual em vez de `for`; o notebook mais novo (`pluma.zip`) usa `for`. Ao editar um notebook, mantenha o estilo do próprio arquivo e não reescreva o que já funciona.
4. **Verifique antes de confiar.** Este arquivo marca o que foi **[VERIFICADO]** (lido nos arquivos, medido com `ffprobe`, visto nas imagens) e o que é **[INFERIDO]** ou **[NÃO VERIFICADO]**. A análise feita na conversa teve limitações (seção 11). Abra os arquivos e confirme os pontos críticos, em especial a qualidade das máscaras (seção 5.4).
5. **Não presuma o que não está aqui:** prazo de entrega, formato do relatório final, origem dos vídeos e o ambiente local de execução são desconhecidos (seção 10). Pergunte ao usuário.

---

## 1. Resumo executivo (estado atual em poucas linhas)

- O trabalho é um projeto da disciplina **Modelagem Computacional (Profa. Raquel Lobosco, UNIFESP)**: um fluxo reprodutível para **detectar, segmentar e caracterizar uma pluma (de fumaça) em vídeo**, combinando YOLO, SAM, super-resolução, análise temporal e dados ERA5 (vento), deixando explícitas as incertezas.
- O `pluma.zip` contém um notebook (`deteccao_pluma_video (1).ipynb`) que implementa **SAM 2.1 em vídeo com prompt manual no quadro 0**, extrai atributos geométricos por quadro (seção 7 do PDF) e o deslocamento aparente do centroide (seção 8). Gera CSVs, vídeos com overlay, séries temporais e metadados.
- **Ele não é suficiente** para o PDF. Faltam: metadados de captura (todos `null`), vídeo próprio documentado, divisão treino/validação/teste, **YOLO**, **máscaras de referência**, **super-resolução**, **ERA5 e comparação com vento**, tratamento de câmera móvel, e fechamento das 5 perguntas de pesquisa.
- **Problema mais grave nos resultados atuais:** em 2 dos 3 vídeos, a máscara do SAM aparentemente **não está sobre a fumaça** (cai em árvores/grama no vídeo 2 e em céu/guindaste no vídeo 3). Mesmo assim, o resumo mostra 100% de detecção e IoU entre quadros ~0,9, porque essas métricas medem estabilidade, não correção. As métricas atuais **não conseguem acusar máscara errada**.
- O `atv-pinho.ipynb` (segmentação em **imagem única**, caso Revap) é uma versão melhorada de um notebook anterior (`segmentacao_pluma.ipynb`) e tem 4 elementos úteis que o `pluma.zip` não tem (seção 7.3).
- Próximo passo recomendado: corrigir os prompts/máscaras dos vídeos 2 e 3 e criar **máscaras de referência**, depois montar o pipeline **YOLO → SAM**, e só então ERA5 e super-resolução. Detalhes na seção 9.

---

## 2. O projeto: o que o PDF da professora exige

Fonte: `modelagem_computacional-5.pdf` ("Projeto de detecção e análise de pluma", Profa. Raquel Lobosco, 5 páginas). **[VERIFICADO]** (lido integralmente).

### 2.1 Resumo e objetivo (Seções "Resumo" e 1)
Desenvolver um fluxo computacional que identifique plumas em um vídeo e acompanhe suas características observáveis no espaço e no tempo, combinando: organização e anotação de dados, **visão computacional com YOLO**, **segmentação assistida por SAM**, **super-resolução**, **análise temporal** e **integração com dados georreferenciados e meteorológicos (vento e temperatura do ar do Copernicus ERA5)**. O resultado deve ser uma caracterização visual e espaço-temporal **reprodutível**, com as **incertezas explícitas** (resolução das imagens, geolocalização, escala dos dados meteorológicos).

O projeto deve:
- detectar a região ocupada pela pluma;
- segmentar a forma e estimar atributos visuais (área aparente, largura, altura aparente, orientação, centroide);
- acompanhar mudanças de posição e forma em sequências;
- associar observações a coordenadas, horários e variáveis meteorológicas;
- comparar a evolução visual da pluma com as condições de vento;
- avaliar desempenho e limites do método em diferentes cenários.

**O projeto deve definir, com base nos dados, o que será considerado "a pluma" e quais variações visuais serão incluídas.** (Requisito explícito: decisão sobre regiões ambíguas, como fumaça clara vs. nuvem, precisa ser tomada e documentada.)

### 2.2 Perguntas de pesquisa (Seção 2)
As perguntas devem ser verificáveis com os dados do projeto. Exemplos dados pelo PDF:
1. O detector identifica a pluma em diferentes condições de iluminação, distância, contraste e fundo?
2. A segmentação representa de maneira consistente a forma visível da pluma?
3. Como a área aparente, a orientação e o centroide variam entre imagens consecutivas?
4. A direção de deslocamento observada na imagem é compatível com o vento associado à localização e ao horário?
5. A super-resolução melhora a detecção ou a segmentação em baixa resolução, sem introduzir erros relevantes?

Regra importante: as respostas devem ser avaliadas em **dados independentes**. **Quadros muito semelhantes de uma mesma sequência não devem ser separados entre treino e teste** (superestima a generalização).

### 2.3 Dados e metadados (Seção 3)
- **3.1:** "Faça um vídeo cuja origem e condições estejam documentadas." Registrar fonte, data e horário, localização, câmera, resolução, condições de captura. Incluir exemplos variados da pluma **e exemplos de estruturas visualmente semelhantes que não sejam plumas** (para avaliar confusões do modelo). **Validar o modelo com o vídeo capturado pelo próprio grupo.**
- **3.2:** registrar coordenadas da câmera ou da área observada, horário da imagem e referência temporal. Preferir **UTC**, mantendo o fuso original quando conhecido. Registrar a precisão/incerteza da localização.

### 2.4 Divisão dos dados (Seção 4)
Separar treino, validação e teste **antes** de ajustar o modelo. Sempre que possível, agrupar a divisão por **sequência, local, data**.

### 2.5 Pré-processamento e super-resolução (Seção 5)
Pré-processamento pode incluir correção de orientação, conversão de formato, redimensionamento, normalização, identificação de arquivos. **Registrar cada transformação e manter cópia dos originais.**
Super-resolução deve ser avaliada quando a pluma ocupa poucos pixels. Ela não garante recuperar detalhes reais e pode criar artefatos. Para avaliar:
- manter vinculadas a imagem original e a ampliada;
- comparar resultados com e sem SR nas **mesmas imagens**;
- avaliar detecção e segmentação em **dados de teste independentes**;
- inspecionar se bordas/detalhes artificiais alteram as previsões.

### 2.6 Treino do YOLO (Seção 6)
Treinar um detector YOLO para a classe "pluma". Registrar versão do modelo e do código, resolução de entrada, número de épocas, **sementes aleatórias**, parâmetros de aumento de dados (devem representar variações plausíveis). Após o treino, **examinar imagens com anotações e predições**.

### 2.7 Segmentação e caracterização visual (Seção 7)
As caixas do YOLO são usadas como **regiões candidatas** para o SAM. **Revisar as máscaras**, sobretudo em contorno difuso ou baixo contraste: a máscara automática é **uma proposta a revisar, não uma referência perfeita**. A partir de máscara validada, extrair: área aparente (px), largura e altura aparentes, razão largura/altura, centroide, orientação principal aproximada, proporção da imagem ocupada.
Esses atributos descrevem a **projeção** na imagem. Para metros é preciso conhecer a geometria da câmera e a relação pixel↔espaço; sem calibração, apresentar como **medidas aparentes em pixels ou proporções**.

### 2.8 Análise temporal e deslocamento aparente (Seção 8)
Associar detecções entre imagens consecutivas (distância entre centroides, sobreposição de caixas/máscaras, consistência temporal). **Registrar períodos sem detecção; não tratar intervalos longos sem observação como se a trajetória fosse conhecida.**
Deslocamento aparente: com `c_t = (u_t, v_t)` em coordenadas de imagem, `Δc_t = c_{t+1} − c_t`. É uma mudança **em pixels**, não uma velocidade física. Velocidade em m/s exige intervalo de tempo e calibração imagem↔espaço.
**Diferenciar claramente:** (i) deslocamento aparente medido na imagem; (ii) vento observado/estimado em dados meteorológicos; (iii) trajetória prevista por modelo físico (exige condições iniciais, hipóteses e validação independente; não sai direto da detecção visual nem do vento isolado).

### 2.9 Integração com ERA5 (Seção 9)
Quando pertinente, obter do ERA5: componentes do vento `u` e `v`, temperatura do ar, umidade ou precipitação. **Registrar:** produto, variáveis, unidades, nível atmosférico, resoluções espacial e temporal, período, método de extração. Converter horários para referência comum e associar cada imagem ao dado meteorológico correspondente (célula de grade mais próxima ou interpolação espacial/temporal, descrevendo o procedimento). A resolução do ERA5 é mais grosseira que a de uma câmera: o valor representa a escala de grade e pode não descrever o microambiente local.
Antes de comparar vento com deslocamento visual: conferir **convenções, sinais e unidades** das componentes; considerar a **perspectiva da câmera** e a diferença entre vento de superfície e em níveis distintos. Compatibilidade de direções é **evidência de associação possível, não prova de causalidade**.

### 2.10 Reprodutibilidade (Seção 10)
Registrar: versão dos dados, divisão treino/validação/teste, transformações, configuração do modelo, métricas, figuras, decisões tomadas. Armazenar pesos e previsões com identificadores de versão. O código deve permitir repetir preparação, inferência e análise com os mesmos parâmetros.

---

## 3. Contexto do usuário e da equipe

- André Ferreira Santos, estudante de Ciência da Computação (UNIFESP, São José dos Campos). Escreve e se comunica em português do Brasil.
- Os notebooks citam como grupo: **André Ferreira Santos**, **André Souza de Almeida**, **Letícia Abrahão Moreira** e **Lucas Alves Gazale** (os dois últimos aparecem nos notebooks da atividade de imagem única; o notebook de vídeo lista só os dois primeiros). **[VERIFICADO]** nos cabeçalhos.
- Repositório do projeto: `https://github.com/AndreFerreira20/Modelagem-Computacional`. **[NÃO VERIFICADO]** o conteúdo: o acesso falhou durante a conversa (limite de requisições do GitHub e a busca não encontrou). O que se sabe do repositório vem de uma URL dentro do notebook `segmentacao_pluma.ipynb`: `https://raw.githubusercontent.com/AndreFerreira20/Modelagem-Computacional/main/exc_19_10/imagem_pluma.png`, o que indica uma **organização em pastas por atividade** (`exc_19_10/`).
- Os notebooks foram executados no **Google Colab** (GPU). O ambiente da IA com CLI ainda é desconhecido.
- Data de referência da conversa: 23/11/2026. **Prazo de entrega: desconhecido.**

---

## 4. Inventário dos arquivos

### 4.1 Arquivos que o usuário vai enviar junto com este contexto
| Arquivo | Descrição |
|---|---|
| `pluma.zip` (~165 MB) | Contém o notebook de vídeo, 3 vídeos e o zip de resultados (detalhado abaixo). |
| `atv-pinho.ipynb` (~5,8 MB) | Notebook de segmentação em **imagem única** (Revap), versão melhorada da atividade anterior. |
| `modelagem_computacional-5.pdf` | Enunciado do projeto (resumido na seção 2). Se possível, envie-o também. |

### 4.2 Conteúdo do `pluma.zip` **[VERIFICADO]**
```
pluma.zip
├── deteccao_pluma_video (1).ipynb   (9,8 MB, contém saídas)
├── video_pluma.mp4                  (25,5 MB)
├── video_pluma2.mp4                 (104 MB)
├── video_pluma3.mp4                 (20,6 MB)
└── resultados_pluma.zip             (7,6 MB)
    ├── atributos_por_quadro.csv, series_temporais.png, video_overlay.mp4, metadados.json  (soltos na raiz; parecem de uma execução anterior)
    ├── atributos_todos.csv          (42 KB, os 3 vídeos concatenados)
    ├── resumo_videos.csv
    └── video_pluma/, video_pluma2/, video_pluma3/
        └── atributos_por_quadro.csv, series_temporais.png, video_overlay.mp4, metadados.json
```

Metadados reais dos vídeos (medidos com `ffprobe`):
| Vídeo | Resolução | FPS | Quadros | Duração | O que se vê (inspeção visual dos overlays) |
|---|---|---|---|---|---|
| `video_pluma.mp4` | 1920×1080 | 29,97 | 2390 | ~79,7 s | Pluma saindo de uma chaminé, céu nublado; câmera aparentemente fixa. |
| `video_pluma2.mp4` | 3840×2160 (4K) | 29,97 | 247 | ~8,2 s | Vista aérea (drone) de um prédio em chamas, fumaça cinza sobre o prédio, bombeiros e viaturas. |
| `video_pluma3.mp4` | 1920×1080 | 30 | 988 | ~32,9 s | Incêndio em prédio com guindaste de bombeiros (cesta), fumaça escura e chamas, fundo se desloca entre quadros. |

**A origem/fonte dos vídeos é desconhecida** (o campo `fonte` está `null` nos metadados). Não se sabe se algum foi capturado pelo grupo, o que o PDF exige (Seção 3.1).

---

## 5. Análise do `pluma.zip` (notebook de vídeo com SAM 2.1)

### 5.1 O que o notebook faz **[VERIFICADO]** (lido integralmente)
**Fluxo:** vídeo → quadros → prompt manual no quadro inicial → propagação SAM 2.1 → limpeza morfológica → tabela de atributos (CSV) → vídeo com overlay + gráficos + metadados.

**Configuração (valores da execução gravada):**
- Modelo: `facebook/sam2.1-hiera-small` (`Sam2VideoModel`, `Sam2VideoProcessor`, biblioteca `transformers`).
- `STRIDE = 5` (usa 1 a cada 5 quadros → intervalo ≈ 5/fps ≈ 0,167 s), `MAX_LADO = 960` (todos os vídeos processados em 960×540), `MAX_FRAMES = 150`, `MIN_AREA_PCT = 0.2`, `LIMPAR_MASCARAS = True`, `SEED = 0`.
- Versões gravadas nos metadados: `transformers 5.24.0`, `torch 2.14.1+cu130`, `dtype float32`.
- Instalação com `!pip install -q -U transformers accelerate` (**sem versão fixa**).

**Funções principais:** `ler_video` (amostragem e redimensionamento), `limpar` (abertura morfológica 9×9, fica só com o maior componente conexo, preenche buracos), `atributos` (ver abaixo), `analisar` (monta a tabela e calcula deslocamento), `construir_prompt`/`aplicar_prompt` (caixa e pontos em **frações da imagem**, com fallback para só caixa se caixa+pontos falhar), `propagar` (propagação para frente e, se o quadro do prompt não for o 0, para trás), `desenhar`/`salvar_video`, `processar_video`.

**Prompts usados (quadro 0, coordenadas em fração da imagem):**
- `video_pluma`: caixa (0.10, 0.05, 0.95, 0.65), 1 ponto positivo (0.50, 0.35), 1 negativo (0.10, 0.10).
- `video_pluma2`: caixa (0.05, 0.00, 0.72, 0.75), 7 positivos, 3 negativos.
- `video_pluma3`: caixa (0.28, 0.00, 1.00, 0.92), 6 positivos, 5 negativos.

**Colunas do CSV por quadro:** `video, frame, frame_video, t_s, detectado, toca_borda, area_px, area_pct, largura_px, altura_px, razao_l_a, cx, cy, orient_graus, alongamento, iou_prev, dx, dy, desloc_px, dir_graus, vel_px_s`.

**Convenções do notebook:**
- Orientação por PCA das coordenadas dos pixels da máscara, em graus **0–180°** (0° = horizontal, 90° = vertical; eixo y invertido para convenção matemática, ou seja, y para cima).
- `dir_graus` (direção do deslocamento do centroide): 0° = direita, 90° = **cima**, 0–360°. É a direção **na imagem**, não geográfica.
- `Δc` só entre quadros **consecutivos e ambos detectados**; lacunas ficam `NaN` e **não são interpoladas** (alinhado ao PDF).
- `detectado = area_pct >= MIN_AREA_PCT` (apenas um limiar de área).
- `iou_prev`: IoU entre a máscara atual e a do quadro anterior (indicador de estabilidade).
- `vel_px_s`: `desloc_px / Δt`, em pixels **da resolução processada (960 px)**, não da original.

**Saídas por vídeo:** `atributos_por_quadro.csv`, `video_overlay.mp4`, `series_temporais.png` (área, orientação, IoU entre quadros, trajetória do centroide), `metadados.json` (vídeo, fps, resoluções, stride, modelo, versões, seed, dtype, prompt, parâmetros, `captura`). Também gera `atributos_todos.csv`, `resumo_videos.csv` e `resultados_pluma.zip`.

**Pontos positivos:** o notebook já separa deslocamento aparente de velocidade física, avisa que tudo está em pixels, trata lacunas como NaN, grava versões e seed, e a seção "Limitações e próximos passos" já reconhece que falta YOLO, máscara de referência e calibração/ERA5.

### 5.2 Resultados gravados (`resumo_videos.csv`) **[VERIFICADO]**
| Vídeo | Quadros usados | % detectados | % tocando a borda | Área média (% img) | Área mín–máx | Orientação média | IoU médio entre quadros | IoU mínimo |
|---|---|---|---|---|---|---|---|---|
| `video_pluma` | 150 | 100 | 98 | 17,89 | 15,48–19,97 | 12,7° | 0,923 | 0,860 |
| `video_pluma2` | 50 | 100 | 100 | 14,40 | 12,82–18,52 | 136,0° | 0,919 | 0,704 |
| `video_pluma3` | 150 | 100 | 100 | 31,48 | 18,59–52,65 | 82,5° | 0,899 | 0,532 |

Cobertura temporal: com `STRIDE=5` e `MAX_FRAMES=150`, só os primeiros 750 quadros do vídeo original são lidos, ou seja, ~25 s. Isso cobre ~25 s de ~80 s em `video_pluma`, ~25 s de ~33 s em `video_pluma3` e o vídeo inteiro (~8 s) em `video_pluma2`.

### 5.3 Metadados de captura **[VERIFICADO]**
Em todos os `metadados.json`, o objeto `captura` está **inteiramente `null`**: `fonte, camera, local, lat, lon, incerteza_local_m, inicio_utc, fuso_original, condicoes`. Sem isso, não há como associar quadros ao ERA5 (Seções 3.2 e 9 do PDF).

### 5.4 Qualidade das máscaras: o achado mais importante **[VERIFICADO] visualmente, em amostra pequena**
Foram extraídos 3 quadros de cada `video_overlay.mp4` (índices 0, 25 e 45 da sequência processada) e vistos como imagem:
- **`video_pluma` (chaminé):** a máscara segue a pluma de forma plausível. Porém a pluma **sai do quadro pelo canto superior direito**, então área, largura e centroide estão truncados.
- **`video_pluma2` (drone):** a máscara fica na região superior esquerda, sobre **árvores e grama**, e **não sobre a fumaça cinza** que está sobre o prédio. Pelo que se viu, a máscara está errada. No quadro 45 aparece ainda um segundo pedaço sobre a região da fumaça.
- **`video_pluma3` (guindaste):** já no quadro 0 a máscara cobre uma região do **céu** e a **cesta do guindaste**, e deixa de fora a fumaça escura da parte baixa e da esquerda. Nos quadros seguintes cobre a região superior da imagem.

**Por que as métricas não acusam isso:** `detectado` apenas exige área ≥ 0,2% (qualquer blob passa) e `iou_prev` mede estabilidade entre quadros consecutivos. Uma máscara errada e estável tem IoU alto. Hoje **nenhuma métrica do notebook mede correção**. A própria seção 2 do notebook diz para conferir a máscara inicial antes de propagar; os resultados gravados indicam que essa conferência não levou a um prompt aceitável nos vídeos 2 e 3.

> **Ressalva:** a amostra visual foi de 3 quadros por vídeo, feita por uma IA. O correto é inspecionar mais quadros (e o `video_overlay.mp4` inteiro) antes de concluir. A conclusão para o vídeo 2 e o vídeo 3 é forte, mas deve ser confirmada.

### 5.5 Outros problemas observados
- **Truncamento pela borda:** 98–100% dos quadros tocam a borda → área/largura/centroide enviesados e Δc contaminado por quadros cortados.
- **Câmera móvel:** nos vídeos 2 (drone) e 3, o fundo se desloca entre os quadros. O Δc do centroide mistura movimento da pluma com movimento da câmera. Nesses casos o "deslocamento aparente" não é interpretável sem compensar a câmera.
- **Mudança de perspectiva:** o vídeo 2 é vista aérea (quase de cima); a relação imagem↔geografia é diferente da de uma câmera horizontal e exige orientação (heading) do drone.
- **Prompts sem justificativa:** os vídeos 2 e 3 usam 7+3 e 6+5 pontos sem ablação nem critério documentado.
- **`limpar` sem relatório:** abertura 9×9 e "só o maior componente" são aplicados sem registrar quanto alteram a máscara (o `atv-pinho` usa abertura 5 e reporta o IoU antes/depois). Em pluma fragmentada, pode apagar partes reais.
- **Reprodutibilidade parcial:** `pip install -U` sem versão; sem README/`requirements.txt`; sem log de experimentos; os pesos do SAM vêm de um modelo pronto (ok), mas não há YOLO para versionar.
- **Cobertura temporal parcial** (seção 5.2).

---

## 6. Os notebooks de imagem única (atividade anterior)

Esses dois notebooks vieram de uma atividade da disciplina (segmentar uma pluma em uma imagem com SAM, ≥3 configurações de prompt, mostrar original/máscara/sobreposição e avaliar o que dificultou). Pertencem ao mesmo projeto-caso: **incêndio na Refinaria Henrique Lage (Revap), São José dos Campos, 29/09/2019**.

### 6.1 `segmentacao_pluma.ipynb` (o primeiro notebook, no repositório) **[VERIFICADO]**
- Imagem: `imagem_pluma.png`, baixada da URL raw do GitHub (`exc_19_10/`). Modelo `facebook/sam2.1-hiera-small` com `Sam2Model`, `multimask_output=False`.
- **4 configurações:** (1) um ponto positivo; (2) caixa; (3) pontos positivos e negativos; (4) caixa + pontos. Coordenadas em **pixels** (menos portáveis).
- `medir()`: área (px e %), brilho dentro/anel (anel por dilatação de 40 iterações), contraste (|diferença de brilho|), saturação HSV dentro/anel; `iou()` contra a config 4.
- **Resultados citados:** config 1 = 63.505 px (5,61%); config 2 = 259.103 px (22,90%); config 3 = 155.319 px (13,73%); config 4 = 254.582 px. IoU vs config 4: 0,249 / 0,982 / 0,609. Configs 2 e 4 quase idênticas (os pontos negativos pouco mudaram).
- Texto de avaliação com números (iluminação em contraluz, contraste, saturação ~134–136 vs ~106, obstáculos), declarando que o IoU é relativo à config 4 e **não** a uma máscara manual.
- Salva `mascara_final_pluma.png`.
- **Limitações:** só 4 configurações e a comparação 2×4 não isola o efeito dos negativos; sem decisão explícita sobre a região ambígua; sem pós-processamento; sem medida de confusão com nuvem além da saturação; `pip install -U` sem versão fixa.

### 6.2 `atv-pinho.ipynb` (versão melhorada) **[VERIFICADO]**
- Imagem: `/content/plumaa.jpg` (984×738 px segundo o texto), reduzida se > 1600 px. Modelo `Sam2Model` hiera-small com `multimask_output=True` (escolhe a máscara de maior `iou_scores`). **Coordenadas em frações da imagem.**
- **6 configurações, mudando uma variável por vez:** baseline (1 ponto), só caixa, pontos +/−, caixa + pontos (Config 3, usada como referência), caixa + só positivos, e **"região clara = fumaça"** (Config 5: o ponto ambíguo (0,78; 0,50) passa de negativo para positivo). Caixa (0,12; 0,05; 1,0; 0,66), 5 pontos positivos, 5 negativos + 1 ambíguo.
- **Tabela de avaliação:** área (% imagem), score do modelo, IoU vs Config 3 e **% da máscara dentro de 3 regiões sem fumaça** (nuvem clara à direita, copas das árvores, céu), definidas à mão.
- **Pós-processamento** (`limpar`, abertura 5) com IoU antes/depois = 0,985.
- **Análise de cor em LAB:** brilho médio L* da pluma 33,5 vs anel 63,2; desvio-padrão 16,2; ΔE pluma×anel 30,8; ΔE pluma×nuvem 38,5; ΔE pluma×céu 40,7.
- **Resultados citados:** baseline 4,9% da imagem; só caixa 22,3% (score 0,959, mas 5,7% da máscara sobre a nuvem clara); pontos +/− sem caixa score 0,579 e máscara fragmentada (0,10% na nuvem); Config 3 = 18,5% (score 0,860; 0,15% na nuvem); Config 5 = 21,7%.
- Observação metodológica correta no texto: **score do modelo mede confiança, não qualidade** (Config 1 tem o maior score e mais erro que a Config 3).
- **Limitações declaradas:** sem máscara de referência, avaliação visual/indireta; a região clara é ambígua (decisão do grupo); regiões da tabela escolhidas à mão.
- Não tem atributos geométricos (largura, altura, centroide, orientação), nem sequência temporal.

---

## 7. Comparação entre os três notebooks

### 7.1 Visão geral
| Critério | `segmentacao_pluma.ipynb` | `atv-pinho.ipynb` | `pluma.zip` (vídeo) |
|---|---|---|---|
| Entrada | 1 imagem | 1 imagem | 3 vídeos |
| Prompt | Manual | Manual | Manual no quadro 0 (propaga) |
| Nº de configurações de prompt | 4 | 6 (uma variável por vez) | 1 por vídeo, sem ablação |
| Coordenadas | Pixels | Frações | Frações |
| Medidas de qualidade | Brilho/saturação, IoU vs config 4 | Score, IoU, % em regiões sem fumaça, ΔE em LAB | Só IoU entre quadros (estabilidade) |
| Atributos geométricos (§7 do PDF) | Não | Não | **Sim** |
| Análise temporal (§8) | Não | Não | **Sim** |
| Pós-processamento reportado | Não | Sim (IoU antes/depois) | Aplicado, não reportado |
| Decisão sobre região ambígua | Implícita | **Explícita (Config 5)** | Não documentada |
| Metadados/reprodutibilidade | Fraca | Fraca | Parcial (versões e seed gravadas) |
| Máscara de referência | Não | Não | Não |

### 7.2 Veredito
- **`atv-pinho` é melhor que `segmentacao_pluma`** e o supera em tudo relevante: mais configurações isolando variáveis, medidas de confusão com estruturas semelhantes, ΔE em LAB (mais adequado que saturação HSV para perguntar "o quanto pluma e nuvem se parecem"), pós-processamento reportado e decisão explícita sobre a região ambígua. **Nada do `segmentacao_pluma` precisa ser integrado.**
- **O `pluma.zip` é o que mais se aproxima do projeto** (trabalha com vídeo e tem atributos + deslocamento), mas é o mais fraco em **validação da segmentação**; é aí que o `atv-pinho` tem o que ensinar.
- Os notebooks de imagem única são etapas de apoio; não substituem o pipeline de vídeo.

### 7.3 O que o `atv-pinho` tem e o `pluma.zip` precisa (e por quê), sem capricho
1. **Fração da máscara em regiões sem fumaça** (nuvem, árvores, céu).
   - *Requisito:* §3.1 (avaliar confusões com estruturas semelhantes) e pergunta 1.
   - *Evidência de necessidade:* teria denunciado as máscaras erradas dos vídeos 2 e 3.
   - *Ressalva:* retângulos fixos só valem com **câmera estática**. Nos vídeos com câmera móvel, o substituto correto são as **máscaras de referência** (seção 9, item B).
2. **Contraste ΔE em LAB** (pluma × entorno, × nuvem/céu), por quadro.
   - *Requisito:* pergunta 1 (iluminação, contraste, fundo). O notebook de vídeo não mede nenhum dos três.
   - *Uso:* com a série por quadro, testar se as quedas de `iou_prev`/erros coincidem com baixo contraste.
3. **Decisão explícita sobre a região ambígua** (Config 5) e **ablação mínima de prompt** (só caixa × caixa + pontos) no quadro inicial.
   - *Requisito:* §1 (definir o que é pluma) e §7 (máscara é proposta a revisar).
   - *Evidência de necessidade:* os prompts dos vídeos 2 e 3 têm muitos pontos, sem justificativa, e geram máscaras erradas.
4. **IoU (ou área) antes/depois do `limpar`.**
   - *Requisito:* §5 e §10 (registrar cada transformação).
   - *Evidência de necessidade:* o `limpar` do vídeo usa abertura 9 e "maior componente" sem reportar o efeito.

**O que não vale trazer:** `multimask_output` com score (a lição "score ≠ qualidade" já fica coberta pelas máscaras de referência) e coordenadas em fração (o notebook de vídeo já usa).

---

## 8. Matriz de requisitos do PDF × status atual

| Requisito do PDF | Status | Observação |
|---|---|---|
| §1 Definir o que é "pluma" | Falta | Decisão ainda não documentada para o vídeo; o `atv-pinho` tem um modelo de como fazer. |
| §3.1 Vídeo próprio documentado | Falta/desconhecido | Origem dos 3 vídeos desconhecida; `fonte` e `camera` nulos. |
| §3.1 Exemplos negativos (estruturas semelhantes) | Falta | Nenhum vídeo/quadro negativo identificado. |
| §3.2 Coordenadas, UTC, incerteza | Falta | `captura` todo `null`. |
| §4 Divisão por sequência/local/data | Falta | Nada é treino/teste hoje. |
| §5 Registro de transformações, cópia dos originais | Parcial | Resize 960 e stride registrados nos metadados; sem política de originais. |
| §5 Super-resolução com/sem | Falta | |
| §6 YOLO (treino, registro, anotação vs predição) | Falta | O notebook lista como "próximo passo". |
| §7 SAM a partir da caixa do YOLO | Falta | Caixa é manual. |
| §7 Atributos geométricos | **Feito** | `atributos()`. |
| §7 Revisão/validação da máscara | Insuficiente | Só visual; sem máscara de referência; máscaras erradas passaram. |
| §8 Associação entre quadros, Δc, lacunas sem interpolar | **Feito** (para um objeto) | Falta tratar câmera móvel e bordas. |
| §8 Distinguir (i) aparente, (ii) vento, (iii) modelo físico | Parcial | Distinção feita em texto; (ii) ainda não existe. |
| §9 ERA5 + comparação com vento | Falta | |
| §10 Reprodutibilidade | Parcial | Seed e versões gravadas; faltam README, `requirements.txt` fixo, log de experimentos, versões de dados/pesos/previsões. |
| 5 perguntas de pesquisa respondidas com métricas | Falta | |

---

## 9. O que falta implementar (backlog priorizado)

> Ordem pensada para destravar as etapas seguintes. Cada item cita o requisito que o justifica.

### A. Corrigir o que já existe (antes de construir em cima)
1. **Reinspecionar as máscaras dos 3 vídeos** (todos os quadros do overlay, ou uma amostra grande) e confirmar o diagnóstico da seção 5.4.
2. **Refazer o prompt dos vídeos 2 e 3** com ablação mínima no quadro inicial (só caixa × caixa+pontos), decidindo e documentando o que é "pluma" (inclui fumaça clara? exclui vapor/nuvem?). *(§1, §7)*
3. Decidir o tratamento de **quadros que tocam a borda** (marcar e excluir do Δc, ou calcular atributos só nos não truncados). *(§7, §8)*
4. Aumentar a cobertura temporal (`MAX_FRAMES`/`STRIDE`) ou justificar o recorte por escrito. *(§10)*

### B. Validação da segmentação
5. **Máscaras de referência manuais** em alguns quadros por vídeo (início, meio, fim), por exemplo com CVAT/Label Studio, e cálculo de IoU/Dice contra elas, separando claramente "proposta do SAM" de "referência". *(§7, pergunta 2)*
6. Substituir `detectado` por um critério melhor (confiança do YOLO, concordância máscara×caixa, limites de área). *(§6–7)*
7. Trazer do `atv-pinho` os 4 itens da seção 7.3 (confusão com regiões sem fumaça quando a câmera for fixa, ΔE por quadro, ablação, IoU antes/depois do `limpar`).

### C. Dados e metadados
8. Preencher `INFO_CAPTURA` de cada vídeo (fonte, câmera, local, lat/lon, incerteza, início em UTC e fuso original, condições). *(§3.1, §3.2)*
9. **Gravar pelo menos um vídeo próprio**, documentado, e usá-lo na validação; incluir exemplos **negativos** (nuvem, vapor, névoa, fumaça de chaminé de vapor). *(§3.1)*
10. **Dividir por vídeo/local/data** (treino/validação/teste). Com poucos vídeos, o conjunto de teste será um vídeo inteiro (de preferência o próprio do grupo). *(§4)*

### D. Detector YOLO
11. Extrair quadros, anotar caixas (com negativos), treinar um detector de uma classe ("pluma") registrando versão do modelo/código, resolução de entrada, épocas, seeds e augmentations plausíveis; examinar anotações vs predições; métricas (mAP50, precisão, revocação) no teste. *(§6, pergunta 1)*
12. **Usar a caixa predita como prompt do SAM** no lugar de `BOX` manual e usar o detector para **re-detectar** a pluma quando a máscara se perder ou a pluma sair e voltar. *(§7)*

### E. Super-resolução
13. Aplicar SR (por exemplo Real-ESRGAN, SwinIR ou os modelos de super-resolução do OpenCV) em quadros de baixa resolução; manter original e ampliada vinculadas; comparar detecção e segmentação **com e sem SR nas mesmas imagens de teste**; inspecionar artefatos de borda. Uma forma de ter "verdade" de referência: reduzir quadros de alta resolução, ampliar com SR e comparar com o resultado na resolução original (comparando com a ampliação bicubica como linha de base). *(§5, pergunta 5)*

### F. Análise temporal
14. **Tratar a câmera móvel** (vídeos 2 e 3): registrar o fundo entre quadros (por exemplo features ORB + transformação afim/homografia com `cv2.estimateAffinePartial2D`) e subtrair o movimento da câmera do Δc, **ou** restringir a análise de deslocamento a trechos de câmera fixa e dizer isso explicitamente. *(§8)*
15. Se o detector produzir mais de uma detecção, definir o critério de associação (IoU de máscara/caixa, distância de centroides, consistência temporal) e continuar registrando períodos sem detecção. *(§8)*

### G. ERA5
16. Obter os dados (variáveis `u10`/`v10` e temperatura do ar, ou níveis superiores se pertinente), **registrando** produto, variáveis, unidades, nível, resolução espacial/temporal, período e método (célula mais próxima ou interpolação). A API do Copernicus Climate Data Store exige conta e chave; **confirmar produto e resolução na documentação do CDS** (pelo que se sabe, o ERA5 em níveis únicos é horário e de ~0,25°, e o ERA5-Land é horário e de ~0,1°; **[NÃO VERIFICADO]** nesta conversa). *(§9)*
17. Converter horários para UTC e casar cada quadro (`inicio_utc + t_s`) com o dado correspondente. **O ERA5 é horário:** para um vídeo de poucos segundos haverá, na prática, um único valor de vento. Isso deve constar como limitação. *(§9)*
18. Conferir **convenções e sinais** de u/v e dos eixos da imagem antes de comparar (seção 11, "armadilhas"). Concluir apenas em termos de **compatibilidade**, nunca de causalidade. *(§8, §9, pergunta 4)*

### H. Reprodutibilidade e fechamento
19. `requirements.txt` com as versões já gravadas nos metadados (`transformers 5.24.0`, `torch 2.14.1+cu130`, etc.), README com ordem de execução, log de experimentos (dados, divisão, transformações, configuração, métricas, figuras, decisões), pesos e previsões com identificadores. *(§10)*
20. Seção final respondendo às **5 perguntas de pesquisa** com métricas e incertezas explícitas (resolução da imagem, geolocalização, escala de grade do ERA5). *(Seção 2 do PDF)*

Estrutura de pastas sugerida para o repositório (hoje organizado por atividade, como `exc_19_10/`):
```
projeto_pluma/
├── README.md                # ordem de execução, versões, decisões
├── requirements.txt
├── dados/
│   ├── originais/           # vídeos intocados
│   ├── processados/         # quadros, super-resolução (vinculados aos originais)
│   ├── anotacoes/           # caixas YOLO e máscaras de referência
│   └── metadata.csv         # fonte, câmera, local, lat/lon, incerteza, UTC, fuso
├── notebooks/               # um por etapa (YOLO, SAM, atributos, ERA5, SR, análise)
├── modelos/                 # pesos com identificador de versão
└── resultados/              # CSVs, figuras, vídeos com overlay, previsões versionadas
```

---

## 10. O que está resolvido e o que ainda é pergunta aberta

### 10.1 Resolvido (ao menos parcialmente)
- Extração de **atributos geométricos** por quadro e **deslocamento aparente do centroide** em pixels, com lacunas tratadas como `NaN` (notebook de vídeo).
- Separação conceitual, em texto, entre deslocamento aparente e velocidade física, e aviso de que as medidas estão em pixels.
- Comparação de prompts do SAM em imagem única, com análise de iluminação, contraste e confusão com nuvem (`atv-pinho`).
- Registro parcial de reprodutibilidade (seed, versões, parâmetros) no notebook de vídeo.
- Diagnóstico de quais requisitos do PDF faltam (seção 8).

### 10.2 Não resolvido (precisa de ação)
- Qualidade das máscaras nos vídeos 2 e 3 (seção 5.4).
- Metadados de captura (todos `null`), vídeo próprio, exemplos negativos.
- Divisão treino/validação/teste, YOLO, máscaras de referência, super-resolução, ERA5, câmera móvel, truncamento na borda.
- Fechamento das 5 perguntas de pesquisa.

### 10.3 Perguntas para o usuário (a IA deve perguntar, não presumir)
1. **Prazo de entrega** e **formato** (notebook, relatório em PDF/LaTeX, apresentação?). O PDF não diz.
2. **Origem dos 3 vídeos** (próprios? internet?) e se o grupo pode gravar um vídeo novo.
3. **Ambiente de execução:** GPU local? VRAM? Ou continuar no Colab?
4. Qual **variante do YOLO** usar (ou se a professora indicou alguma).
5. Quais vídeos reservar para teste e quantos quadros anotar à mão.
6. Qual será o critério de **o que é pluma** (inclui fumaça clara perto de nuvem? e vapor?).

---

## 11. Limitações da análise feita na conversa (leia antes de confiar)

- O repositório do GitHub **não foi aberto** (rate limit do `web_fetch` e a busca não o localizou). A primeira avaliação (resposta condicional sobre "se o repositório cobre o PDF") foi feita sem ver o repositório e depois foi **superada** pelas análises dos arquivos enviados. Sabe-se do repositório só o que está nos notebooks.
- Os notebooks **não foram executados**; foram lidos (texto extraído) e, no caso dos resultados do vídeo, foram lidos os CSVs/JSONs gravados e **3 quadros de cada overlay**. Os valores numéricos citados vêm desses arquivos, não de uma reexecução.
- A leitura visual das máscaras (seção 5.4) é por amostra pequena e deve ser confirmada.
- Não se verificou a origem dos vídeos nem o conteúdo do restante do repositório.
- Informações sobre produtos ERA5 (resolução, nomes de variáveis) são conhecimento geral e devem ser confirmadas no CDS antes de entrar no relatório.

---

## 12. Conceitos e armadilhas importantes (para não errar na análise)

1. **Pixel não é metro, deslocamento não é vento, vento não é trajetória.** Mantenha as três camadas separadas em texto, figuras e conclusões (PDF §8).
2. **Estabilidade ≠ correção.** `iou_prev` alto só diz que a máscara muda pouco entre quadros; para correção é preciso máscara de referência.
3. **Divisão por quadro vaza informação.** Quadros vizinhos são quase iguais; divida por vídeo/sequência/local/data.
4. **Máscara cortada pela borda** distorce área, largura e centroide; sinalize e trate.
5. **Câmera móvel** contamina Δc; compense ou restrinja a análise.
6. **Eixos da imagem:** `v` (y) cresce **para baixo**. No notebook de vídeo, `dir_graus` já inverte o sinal de `dy` (0° = direita, 90° = cima); `orient_graus` também usa y para cima.
7. **Convenção do vento no ERA5:** `u` positivo = vento **para leste**; `v` positivo = vento **para norte**. Esses valores dão a direção **para onde** o vento sopra; a direção meteorológica usual é de **onde** ele vem (diferença de 180°). Fumaça se desloca **para** onde o vento sopra.
8. **Imagem ↔ geografia** exige o **azimute da câmera** (e, em vista aérea, o heading do drone). O "cima" da imagem **não** é o norte. A comparação é aproximada (perspectiva ignorada).
9. **ERA5 horário e em grade:** um valor por hora e por célula; vídeos de segundos recebem praticamente um valor constante; não descreve microambiente local.
10. **Super-resolução pode inventar detalhes.** A avaliação precisa ser feita nas mesmas imagens, com teste independente, inspecionando artefatos.
11. **Máscara automática é proposta.** Trate-a assim em todo o texto do relatório.

---

## 13. Trechos de código úteis (rascunhos; adaptar ao estilo do notebook)

> São esboços para a IA adaptar. Valide antes de usar.

**Contraste ΔE em LAB por quadro (ideia vinda do `atv-pinho`)**
```python
def contraste_quadro(frame_rgb, mascara, anel_px=30):
    lab = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab[..., 0] *= 100 / 255
    lab[..., 1:] -= 128
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * anel_px + 1, 2 * anel_px + 1))
    anel = cv2.dilate(mascara.astype(np.uint8), k).astype(bool) & ~mascara
    if not anel.any() or not mascara.any():
        return np.nan
    return float(np.linalg.norm(lab[mascara].mean(axis=0) - lab[anel].mean(axis=0)))
```

**Fração da máscara em região sem fumaça (câmera fixa)**
```python
def frac_em(mascara, regiao):          # regiao = (x1, y1, x2, y2) em frações
    H, W = mascara.shape
    x1, y1, x2, y2 = int(regiao[0]*W), int(regiao[1]*H), int(regiao[2]*W), int(regiao[3]*H)
    return 100 * mascara[y1:y2, x1:x2].sum() / max(mascara.sum(), 1)
```

**IoU e Dice contra máscara de referência**
```python
def iou(a, b):
    u = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / u) if u else np.nan

def dice(a, b):
    s = a.sum() + b.sum()
    return float(2 * np.logical_and(a, b).sum() / s) if s else np.nan
```

**Vento do ERA5 → direção e componentes relativas à câmera**
```python
def vento_para_azimute(u, v):
    # direção PARA onde o vento sopra, graus no sentido horário a partir do norte
    return float(np.degrees(np.arctan2(u, v)) % 360)

def azimute_meteorologico(u, v):
    # direção DE onde o vento vem
    return (vento_para_azimute(u, v) + 180) % 360

def vento_relativo_camera(u, v, az_camera_graus):
    # câmera olhando para o azimute az_camera (horário a partir do norte)
    a = np.radians(az_camera_graus)
    para_direita = u * np.cos(a) - v * np.sin(a)    # componente para a direita na imagem
    para_frente  = u * np.sin(a) + v * np.cos(a)    # componente se afastando da câmera
    return para_direita, para_frente
```
Uso sugerido: comparar o **sinal** do deslocamento horizontal do centroide (direita/esquerda) com o sinal de `para_direita`; a componente vertical da imagem mistura altura e profundidade e não é comparável diretamente. Em vista aérea (vídeo 2) a conversão é outra e exige o heading do drone.

**Compensação de câmera (esboço)**
```python
# para cada par de quadros consecutivos: detectar features no FUNDO (fora da máscara),
# estimar transformação afim e remover seu efeito do deslocamento do centroide
M, _ = cv2.estimateAffinePartial2D(pts_t, pts_t1)
```

---

## 14. Próximo passo recomendado para a IA que continuar o trabalho

1. Abrir `pluma.zip`, o notebook `deteccao_pluma_video (1).ipynb` e `resultados_pluma.zip`; **reinspecionar os overlays** dos vídeos 2 e 3 e confirmar o diagnóstico da seção 5.4.
2. Perguntar ao usuário as questões da seção 10.3 (prazo, origem dos vídeos, ambiente, definição de pluma).
3. Corrigir os prompts dos vídeos 2 e 3 com a ablação mínima e criar as máscaras de referência (itens A2, B5), porque todo o resto (YOLO, SR, ERA5) depende de máscaras confiáveis.
4. Acrescentar ao notebook de vídeo as colunas de contraste e fração em regiões sem fumaça (câmera fixa) e o relatório do `limpar` (seção 7.3).
5. Só então avançar para YOLO (D), super-resolução (E), compensação de câmera (F) e ERA5 (G), sempre justificando cada passo por um requisito do PDF.
6. Manter um log de decisões e atualizar este arquivo (ou criar `README.md` no repositório) à medida que os itens do backlog forem concluídos.

---

## 15. Cronologia resumida da conversa

1. O usuário enviou o PDF e perguntou se a atividade do repositório do GitHub supre parte do projeto. O repositório não pôde ser aberto; foi dada uma análise condicional (o que uma atividade só com SAM costuma cobrir e o que falta).
2. Enviou o `segmentacao_pluma.ipynb` (o arquivo do repositório): análise mostrou que cobre bem só a etapa de segmentação em imagem única (4 configurações de prompt), sem atributos geométricos, vídeo, YOLO, ERA5 etc.
3. Enviou o `pluma.zip` (notebook de vídeo, 3 vídeos, resultados) e o `atv-pinho.ipynb`. Resultado: o `pluma.zip` **não é suficiente** (lista de elementos faltantes na seção 9), tem máscaras provavelmente erradas nos vídeos 2 e 3 sem que as métricas acusem; o `atv-pinho` é melhor que o `segmentacao_pluma` e tem 4 elementos úteis que o `pluma.zip` não tem (seção 7.3).
4. O usuário vai continuar com uma IA de linha de comando e pediu este arquivo de contexto.
