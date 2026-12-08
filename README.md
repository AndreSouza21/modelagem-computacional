**VÍDEO DE APRESENTAÇÃO: https://youtu.be/XFRYe9O5cZ8**


# Detecção e análise de pluma em vídeo

Projeto da disciplina Modelagem Computacional (Profa. Raquel Lobosco, UNIFESP).

**Grupo:** André Ferreira Santos (176013), André Souza de Almeida (176024)

> **Antes de rodar**, leia a seção [Dados](#dados): os arquivos do vídeo, do ERA5 e do peso do YOLO precisam ser copiados para a pasta que o notebook lê.

O notebook `deteccao_pluma_video.ipynb` detecta, segmenta e caracteriza a pluma de fumaça do incêndio em uma indústria química em Jandira/Itapevi (SP), em 27/11/2026, e compara o deslocamento aparente da fumaça com o vento do ERA5. O fluxo é: vídeo → recorte da área útil → YOLO (caixa candidata) → SAM 2.1 (máscara propagada no vídeo) → atributos por quadro e análise temporal → validação das máscaras → super-resolução → ERA5 → comparação com o vento → respostas às perguntas de pesquisa.

## Sobre o vídeo

O vídeo principal é `Incendio_Pluma.mp4`. Os campos abaixo também estão no notebook, em `INFO_CAPTURA` (célula 4).

| Campo | Valor |
|---|---|
| Fonte | [CNN Brasil, reportagem de 27/11/2026](https://www.cnnbrasil.com.br/nacional/sudeste/sp/video-incendio-de-grandes-proporcoes-atinge-industria-quimica-na-grande-sp/) (vídeo de celular reeditado no VEED) |
| Câmera | celular na vertical, na mão, modelo desconhecido |
| Local | Via de Acesso João de Góes (SPA-032/280), limite Jandira/Itapevi, SP |
| Coordenadas | lat −23.51899, lon −46.91287 (posição da indústria, não da câmera; incerteza ~1 km) |
| Horário | 27/11/2026, entre 14:00 e 15:00 UTC (fuso original UTC−3, América/São Paulo) — aproximado |
| Azimute da câmera | desconhecido (estimado indiretamente na seção 9) |
| Condições | céu nublado uniforme, luz difusa, fumaça escura de alto contraste |

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `deteccao_pluma_video.ipynb` | notebook único da entrega |
| `anotar_referencias.py` | ferramenta local para desenhar as máscaras de referência (seção 6 do notebook) |
| `requirements.txt` | versões usadas na execução local |
| `docs/convencoes.md` | padrão de commits, branches e código |
| `docs/contexto_projeto_pluma.md`, `docs/tutorial_pendencias.md` | contexto e plano das etapas |
| `docs/dados_drive/` | dados prontos para copiar para a pasta do Drive (vídeo principal, ERA5, peso do YOLO) — ver seção Dados |
| `atividade-19-10-deteccao-pluma-img/` | atividade anterior (segmentação em imagem única) |

## Dados

Os arquivos de dados leves já estão versionados neste repositório, em `docs/dados_drive/`. Antes de rodar, copie-os para a pasta de dados que o notebook lê. Os vídeos grandes de teste não vêm no repositório (passam do limite de 100 MB do GitHub) e são opcionais.

No Colab, a pasta de dados é `MyDrive/modelagem`. Na execução local, é `dados_locais/modelagem` (ignorada pelo Git).

### O que já vem no repositório (em `docs/dados_drive/`)

| No repositório | Copiar para (dentro de `modelagem/`) |
|---|---|
| `docs/dados_drive/Incendio_Pluma.mp4` | raiz: `modelagem/Incendio_Pluma.mp4` |
| `docs/dados_drive/era5/era5_incendio_20261127.grib` | `modelagem/era5/era5_incendio_20261127.grib` |
| `docs/dados_drive/modelos/yolo_pluma_exp02.pt` | `modelagem/modelos/yolo_pluma_exp02.pt` |

Copie mantendo as subpastas. Se a pasta `era5/` ou `modelos/` ainda não existir dentro de `modelagem/`, **crie-as** (os nomes têm de ser exatamente esses). O jeito mais simples é copiar a árvore inteira de `docs/dados_drive/` para dentro de `modelagem/`, de uma vez.

Depois da cópia, a pasta de dados fica assim:

```
modelagem/
├── Incendio_Pluma.mp4                 # vem de docs/dados_drive/ (obrigatorio)
├── era5/
│   └── era5_incendio_20261127.grib    # vem de docs/dados_drive/era5/ (obrigatorio no local)
├── modelos/
│   └── yolo_pluma_exp02.pt            # vem de docs/dados_drive/modelos/ (senao, treina do zero)
├── video_pluma.mp4, test1.mp4, test2.mp4, test3.mp4   # opcionais (Pixabay), nao vem no repo
├── dataset/                           # CRIADA pelo notebook (quadros, anotacoes, registros)
└── resultados/                        # CRIADA pelo notebook (saidas)
```

### O que você não precisa colocar

- **`dataset/` e `resultados/`**: criadas automaticamente pelo notebook na primeira execução. Não crie à mão.
- **Vídeos secundários** (`video_pluma`, `test1`, `test2`, `test3`): opcionais. Só o `Incendio_Pluma.mp4` é obrigatório; o notebook roda a análise completa só com ele. Se um secundário faltar, o notebook avisa e segue sem quebrar. Para usá-los, baixe do [Pixabay](https://pixabay.com/) (ex.: `video_pluma` = [chaminé 200191](https://pixabay.com/videos/industrial-chimney-white-smoke-200191/), Pixabay Content License) e renomeie para `video_pluma.mp4`, `test1.mp4`, `test2.mp4`, `test3.mp4` na raiz de `modelagem/`.
- **`descricao.txt`**: não é usado. O horário e as coordenadas do evento estão no próprio notebook (`INFO_CAPTURA`, célula 4).
- **Máscaras de referência** (`dataset/anotacoes/referencias_Incendio_Pluma.json`): opcionais; geradas por `anotar_referencias.py` (veja "Como executar"). Sem elas, as seções 6 e 7 calculam só as medidas que não dependem da referência.

## Como executar

**Google Colab:** copie o conteúdo de `docs/dados_drive/` para `MyDrive/modelagem/` (mantendo as subpastas `era5/` e `modelos/`). Ative a GPU, abra o notebook e rode *Ambiente de execução → Executar tudo*. A primeira célula instala as versões fixas. O Drive é montado e os dados são lidos de `MyDrive/modelagem`. Se o arquivo do ERA5 faltar, o notebook baixa do CDS usando o Secret `CDSAPI_KEY`.

**Local (Linux com GPU NVIDIA):**

```bash
uv venv .venv --python 3.12
uv pip install -p .venv/bin/python torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu130
uv pip install -p .venv/bin/python -r requirements.txt
.venv/bin/jupyter nbconvert --to notebook --execute deteccao_pluma_video.ipynb --output-dir dados_locais/temp
```

**Máscaras de referência:** depois de rodar o notebook uma vez (para extrair os quadros), rode `.venv/bin/python anotar_referencias.py` e contorne a pluma em 10 quadros. A janela explica os controles: clique esquerdo adiciona um vértice, clique direito desfaz, `n` começa outro polígono, `s` salva e `q` sai. Depois rode o notebook de novo; a seção 6 passa a calcular IoU e Dice contra a referência.

## Ordem das seções

1. Vídeo principal, metadados e definição de pluma (§1, §3)
   - 1b. Divisão dos dados (§2, §4, §5)
   - 1c. Anotações e dataset YOLO (§6)
   - 1d. Treino e avaliação do YOLO (§6)
2. Prompt no quadro inicial pela caixa do YOLO (§7)
3. Propagação do SAM 2.1 pelo vídeo (§7)
4. Atributos por quadro, detecção e análise temporal (§7, §8)
5. Resultados: gráficos, overlay e arquivos
6. Validação das máscaras e ablação de prompt (§3.1, §7)
7. Super-resolução (§5)
8. ERA5 (§9)
9. Deslocamento aparente × vento (§8, §9)
10. Respostas às perguntas de pesquisa (§2)
11. Limitações e reprodutibilidade (§10)

## Versões

Python 3.12, torch 2.14.1+cu130, transformers 5.24.0 (SAM 2.1 `facebook/sam2.1-hiera-small` e Swin2SR `caidas/swin2SR-classical-sr-x4-64`), ultralytics 8.4.223 (YOLO26n), xarray 2026.12.0 + cfgrib 0.9.15.1. `SEED = 0`. O peso usado é `yolo_pluma_exp02.pt`.
