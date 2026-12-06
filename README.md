# Detecção e análise de pluma em vídeo

Projeto da disciplina Modelagem Computacional (Profa. Raquel Lobosco, UNIFESP).

**Grupo:** André Ferreira Santos (176013), André Souza de Almeida (176024)

O notebook `deteccao_pluma_video.ipynb` detecta, segmenta e caracteriza a pluma de fumaça do incêndio em uma indústria química em Jandira/Itapevi (SP), em 27/11/2026, e compara o deslocamento aparente da fumaça com o vento do ERA5. O fluxo é: vídeo → recorte da área útil → YOLO (caixa candidata) → SAM 2.1 (máscara propagada no vídeo) → atributos por quadro e análise temporal → validação das máscaras → super-resolução → ERA5 → comparação com o vento → respostas às perguntas de pesquisa.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `deteccao_pluma_video.ipynb` | notebook único da entrega |
| `anotar_referencias.py` | ferramenta local para desenhar as máscaras de referência (seção 6 do notebook) |
| `requirements.txt` | versões usadas na execução local |
| `docs/convencoes.md` | padrão de commits, branches e código |
| `docs/contexto_projeto_pluma.md`, `docs/tutorial_pendencias.md` | contexto e plano das etapas |
| `atividade-19-10-deteccao-pluma-img/` | atividade anterior (segmentação em imagem única) |

## Dados

Os vídeos, os quadros extraídos, os pesos do YOLO e o arquivo do ERA5 ficam fora do Git, porque passam do limite de 100 MB do GitHub. A pasta de dados tem esta estrutura:

```
modelagem/
├── Incendio_Pluma.mp4          # video principal (CNN Brasil, 27/11/2026)
├── descricao.txt               # descricao do evento, horario e coordenadas
├── video_pluma.mp4, test1.mp4, test2.mp4, test3.mp4   # Pixabay (teste, treino, validacao, negativo)
├── era5/era5_incendio_20261127.grib
├── modelos/yolo_pluma_exp01.pt, yolo_pluma_exp02.pt
├── dataset_yolo_chamine/       # quadros de chamine anotados a mao (treino do exp02)
├── dataset/                    # quadros extraidos, anotacoes, registros
└── resultados/                 # saidas do notebook
```

No Colab, a pasta fica em `MyDrive/modelagem`. Na execução local, fica em `dados_locais/modelagem` (ignorada pelo Git).

## Como executar

**Google Colab:** ative a GPU, abra o notebook e rode *Ambiente de execução → Executar tudo*. A primeira célula instala as versões fixas. O Drive é montado e os dados são lidos de `MyDrive/modelagem`. O arquivo do ERA5 já vem na pasta; se ele faltar, o notebook baixa do CDS usando o Secret `CDSAPI_KEY`.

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
   - 1d. Treino, avaliação e escolha do peso do YOLO (§6)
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
