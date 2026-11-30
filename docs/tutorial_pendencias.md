# Tutorial das pendências do projeto de pluma

Este tutorial lista, em ordem, o que falta para o notebook de vídeo atender ao PDF da professora (`modelagem_computacional-5.pdf`) e explica como fazer cada parte. Cada etapa corresponde a uma branch e traz a lista de commits sugerida, no padrão de [`convencoes.md`](convencoes.md).

Base usada:

- Notebook atual: `deteccao_pluma_video (1).ipynb`, dentro do `pluma.zip` (SAM 2.1 em vídeo com prompt manual).
- Notebook de apoio: `atv-pinho.ipynb` (imagem única). Dele vêm a ablação de prompt, a fração da máscara em regiões sem fumaça, o contraste ΔE em LAB e o relatório da limpeza morfológica.
- Diagnóstico: `contexto_projeto_pluma.md`.

Como ler cada etapa:

- **Por quê:** a seção do PDF que exige a etapa.
- **Como fazer:** os passos, com trechos de código no estilo do notebook (`snake_case`, comentários sem acento). Os trechos são pontos de partida: confira no Colab antes de salvar.
- **Commits:** a sequência sugerida. A ordem e a quantidade podem mudar, desde que cada commit trate de um assunto só.
- **Pronto quando:** o critério para abrir o PR para a `develop`.

---

## Avisos antes de começar

1. **O vídeo final precisa ser gravado pelo grupo.** O §3.1 do PDF diz "Faça um vídeo cuja origem e condições estejam documentadas" e "valide o seu modelo com o video capturado por você". Um vídeo baixado da internet não cumpre esse requisito. O roteiro de gravação está na Etapa 2.
2. **O ERA5 tem atraso de cerca de 5 dias.** A página do [ERA5 no CDS](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) informa atualização diária com latência de cerca de 5 dias. Essa versão inicial (ERA5T) pode ser corrigida 2 a 3 meses depois. Gravem o vídeo pelo menos uma semana antes do prazo.
3. **Um vídeo só não serve para treino e teste.** O §2 e o §4 proíbem separar quadros parecidos da mesma sequência entre treino e teste. São necessárias várias sequências (Etapa 4).
4. **O `video_pluma.mp4` é placeholder.** Ele não tem local, horário nem azimute, então o ERA5 e a comparação com o vento só podem ser testados com valores de teste. Nele, 98% dos quadros têm a máscara tocando a borda, porque a pluma sai pelo canto superior direito. Na gravação final, enquadrem a pluma inteira.
5. **Limite de 100 MB do GitHub.** O `video_pluma2.mp4` tem 104 MB e seria recusado. Vídeos e quadros ficam no Google Drive (Etapa 1).

---

## Visão geral

| Etapa | Branch | O que resolve | PDF |
|---|---|---|---|
| 1 | `chore/estrutura-notebook` | Notebook no repositório, seções, versões fixas, Drive, registro de experimentos | §10 |
| 2 | `docs/definicao-pluma-metadados` | Definição de "pluma", tabela de metadados, roteiro de gravação | §1, §3.1, §3.2 |
| 3 | `fix/analise-temporal` | Cobertura do vídeo inteiro, quadros na borda, relatório da limpeza, câmera móvel | §5, §7, §8 |
| 4 | `feat/divisao-dados` | Divisão por sequência, exemplos negativos, extração de quadros, registro de transformações | §2, §3.1, §4, §5 |
| 5 | `feat/anotacoes` | Caixas para o YOLO, máscaras de referência, condições de cada quadro | §6, §7 |
| 6 | `feat/yolo-treino` | Treino, avaliação e inspeção do YOLO | §6, pergunta 1 |
| 7 | `feat/yolo-prompt-sam` | Caixa do YOLO como prompt do SAM, re-detecção, períodos sem detecção | §7, §8 |
| 8 | `feat/validacao-mascaras` | IoU/Dice contra a referência, ΔE, confusão com regiões sem pluma, ablação | §3.1, §7, pergunta 2 |
| 9 | `feat/super-resolucao` | Comparação com e sem super-resolução | §5, pergunta 5 |
| 10 | `feat/era5` | Download e associação do ERA5 a cada quadro | §3.2, §9 |
| 11 | `feat/comparacao-vento` | Deslocamento aparente × vento projetado na câmera | §8, §9, pergunta 4 |
| 12 | `feat/video-grupo` | Troca do placeholder pelo vídeo do grupo | §3.1 |
| 13 | `docs/respostas-perguntas` | Respostas às 5 perguntas, limitações, entrega | §2, §10 |

A Etapa 12 pode acontecer assim que o vídeo do grupo existir. As etapas 6 a 11 funcionam com o placeholder e depois só precisam ser executadas de novo.

---

## Estrutura do notebook

Tudo fica em um único notebook, dividido nas seções abaixo. A Etapa 1 cria as seções vazias, e cada etapa seguinte preenche a sua.

```
0.  Configuração: instalação, imports, seeds, caminhos, registro de experimentos
1.  Dados, metadados e definição de pluma            (§1, §3)
2.  Divisão dos dados e extração de quadros          (§4, §5)
3.  Anotações: caixas e máscaras de referência       (§6, §7)
4.  Detector YOLO: treino e avaliação                (§6)
5.  Segmentação SAM a partir das caixas do YOLO      (§7, §8)
6.  Validação das máscaras                           (§7)
7.  Atributos e análise temporal                     (§7, §8)
8.  Super-resolução                                  (§5)
9.  Dados meteorológicos do ERA5                     (§9)
10. Deslocamento aparente × vento                    (§8, §9)
11. Respostas às perguntas de pesquisa               (§2)
12. Limitações e reprodutibilidade                   (§10)
```

O código atual entra nas seções 1 (leitura do vídeo), 5 (prompt e propagação) e 7 (atributos e deslocamento).

---

## Etapa 1: estrutura do notebook e do repositório

**Branch:** `chore/estrutura-notebook`
**Por quê:** o §10 exige versões, registro de experimentos e a possibilidade de repetir as etapas com os mesmos parâmetros. Hoje a instalação usa `pip install -U` sem versão, e os resultados vão para `/content`, que é apagado ao fim da sessão.

### Como fazer

1. **Crie a `develop`** no repositório do seu colega, se ainda não existir:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b develop
   git push -u origin develop
   ```
   Depois crie a branch da etapa a partir dela, como está em `convencoes.md`.

2. **Adicione o notebook.** Extraia `deteccao_pluma_video (1).ipynb` do `pluma.zip` e renomeie para `deteccao_pluma_video.ipynb`. O espaço e o "(1)" atrapalham a URL do Colab. A pasta dentro do repositório ainda será decidida; até lá, use o mesmo caminho nas duas branches.

3. **Crie o `.gitignore`:**
   ```
   *.mp4
   *.avi
   *.mov
   *.zip
   *.nc
   runs/
   dataset_yolo/
   .ipynb_checkpoints/
   ```

4. **Crie a pasta compartilhada no Google Drive.** Um integrante cria a pasta `pluma/` e compartilha com o outro. O outro abre o compartilhamento e usa **Organizar → Adicionar atalho** para colocá-la em "Meu Drive", de modo que o caminho fique igual para os dois.
   ```
   MyDrive/pluma/
   ├── dados/
   │   ├── originais/        # videos intocados, nunca sobrescrever
   │   ├── quadros/          # quadros extraidos, ligados ao original pelo nome
   │   ├── anotacoes/        # exportacoes da ferramenta de anotacao
   │   └── era5/             # arquivos .nc baixados
   ├── modelos/              # pesos com identificador do experimento
   └── resultados/<id_exp>/  # csv, figuras, overlays
   ```

5. **Fixe as versões na célula de instalação.** Rode uma vez sem versão, veja as versões instaladas com `!pip show transformers accelerate ultralytics` e escreva as versões no comando. O `transformers 5.24.0` é o que está gravado nos `metadados.json` atuais. Não reinstale o `torch`: use o do Colab e grave a versão nos metadados, como o notebook já faz.
   ```python
   !pip install -q transformers==5.24.0 accelerate==<versao> ultralytics==<versao>
   ```

6. **Centralize os caminhos e o identificador do experimento** na célula de configuração. Esses caminhos substituem `PASTA_VIDEOS = "/content"` e `OUT_DIR = "saida"`. Depois disso, o bloco de `files.upload()` pode sair, porque os vídeos passam a vir do Drive.
   ```python
   from google.colab import drive
   drive.mount("/content/drive")

   ID_EXP = "exp01"
   PASTA_PROJETO = "/content/drive/MyDrive/pluma"
   PASTA_DADOS = f"{PASTA_PROJETO}/dados"
   PASTA_ORIGINAIS = f"{PASTA_DADOS}/originais"
   PASTA_MODELOS = f"{PASTA_PROJETO}/modelos"
   PASTA_RESULTADOS = f"{PASTA_PROJETO}/resultados/{ID_EXP}"
   for p in [PASTA_ORIGINAIS, PASTA_MODELOS, PASTA_RESULTADOS]:
       os.makedirs(p, exist_ok=True)

   VIDEOS = ["video_pluma"]   # placeholder ate o video do grupo
   ```

7. **Adicione o registro de experimentos** (§10). Cada etapa que gera métrica chama essa função.
   ```python
   def registrar_experimento(etapa, parametros, metricas, arquivos=()):
       caminho = f"{PASTA_PROJETO}/resultados/registro_experimentos.csv"
       linha = dict(id_exp=ID_EXP, data_utc=pd.Timestamp.now(tz="UTC").isoformat(), etapa=etapa,
                    parametros=json.dumps(parametros, ensure_ascii=False),
                    metricas=json.dumps(metricas, ensure_ascii=False), arquivos=";".join(arquivos))
       pd.DataFrame([linha]).to_csv(caminho, mode="a", header=not os.path.exists(caminho), index=False)
   ```
   Troque o `ID_EXP` sempre que mudar dados, divisão ou parâmetros. Assim cada linha do registro aponta para uma pasta de resultados diferente.

8. **Crie as seções vazias** (markdown com o título e a seção do PDF) e mova o código atual para as seções 1, 5 e 7.

9. **Tire os acentos dos comentários do código**, como `# nomes dos arquivos (sem extensão)`. Nas células markdown, os acentos continuam.

10. **Escreva o `README.md`:** objetivo, como abrir no Colab (GPU, atalho do Drive, Secret `CDSAPI_KEY` da Etapa 10), ordem das seções, versões e link da pasta do Drive.

11. Ative "Omitir a saída das células de código ao salvar" (veja `convencoes.md`) e salve.

### Commits
```
chore: adiciona notebook de video ao repositorio
chore: ignora videos e pesos no .gitignore
refactor: reorganiza notebook nas secoes do projeto
chore: fixa versoes das dependencias na celula de instalacao
refactor: le videos e grava resultados na pasta do drive
feat: adiciona registro de experimentos
style: remove acentos dos comentarios do codigo
docs: adiciona readme com ordem de execucao
docs: adiciona convencoes do projeto e tutorial das pendencias
```

### Pronto quando
- O notebook roda do início ao fim no Colab, lendo `video_pluma.mp4` do Drive e gerando os mesmos resultados de antes.
- O `registro_experimentos.csv` tem pelo menos uma linha.

---

## Etapa 2: definição de pluma, metadados e roteiro de gravação

**Branch:** `docs/definicao-pluma-metadados`
**Por quê:** o §1 exige que o projeto defina o que é a pluma. O §3.1 e o §3.2 exigem fonte, data, horário em UTC, fuso original, localização com incerteza, câmera, resolução e condições. Hoje o `INFO_CAPTURA` está inteiro `null`.

### Como fazer

**2.1 Definição de pluma (célula markdown na seção 1).** Escrevam a decisão e o motivo. Um modelo:

> **Pluma:** região de fumaça ou vapor visível, conectada à fonte, desde a saída até o ponto em que não se distingue mais do fundo.
> **Incluído:** partes difusas ainda conectadas à pluma principal.
> **Excluído:** nuvens, névoa, vapor de outras fontes, reflexos.
> **Região ambígua:** fumaça clara diluída perto de nuvens. Decisão: [incluir / excluir], porque [...].
> **Classe única no YOLO:** `pluma`.

Se a fonte do vídeo final soltar vapor d'água (comum em chaminés), a definição precisa incluir vapor. A mesma decisão vale para as caixas do YOLO, as máscaras de referência e os pontos do SAM. A Etapa 8 testa essa decisão com a ablação de prompt, como a Config 5 do `atv-pinho`.

**2.2 Roteiro de gravação do vídeo do grupo** (vale também como texto do §3.1 no notebook):

- Câmera em tripé ou apoiada, sem zoom e sem mexer durante a gravação. Com câmera fixa, não é preciso compensar o movimento (Etapa 3).
- Pluma inteira no quadro, com margem dos lados e em cima.
- GPS do celular ligado. Marquem também a posição da câmera no Google Maps e anotem a precisão mostrada.
- **Azimute da câmera:** usem a bússola do celular apontada na direção da gravação, longe de metal, e anotem o valor e a incerteza (por exemplo, ±10°). Sem azimute, não dá para comparar com o vento (Etapa 11).
- Anotem a hora de início e o fuso. Depois confiram com o `creation_time` do arquivo.
- Anotem a câmera, a resolução, o fps e as condições: céu, sol ou contraluz, chuva, vento percebido.
- Gravem **várias sequências** em dias, horários ou locais diferentes, com pelo menos 1 a 2 minutos cada. Isso permite a divisão por sequência da Etapa 4.
- Gravem **exemplos negativos** sem pluma: nuvens, névoa, vapor de outra origem (§3.1).
- Gravem uma sequência **de longe**, com a pluma pequena, para a super-resolução (Etapa 9).
- Passem o arquivo original pelo cabo ou pelo Drive com qualidade original. Não cortem no app de galeria. O WhatsApp comprime o vídeo e apaga os metadados.

**2.3 Tabela de metadados.** Troque o dicionário `INFO_CAPTURA` por um CSV pequeno, `metadados_videos.csv`, que vai para o Git. Colunas sugeridas:

```
video, arquivo, sha256, tipo, sequencia, fonte, licenca, camera, resolucao, fps, duracao_s,
data_local, fuso_original, inicio_utc, lat, lon, incerteza_local_m,
azimute_camera_graus, incerteza_azimute_graus, distancia_fonte_m, condicoes, split
```

- `tipo`: `positivo` (tem pluma) ou `negativo`.
- `sequencia`: identifica gravações do mesmo dia e local. É ela que define a divisão.
- `sha256`: identifica a versão do arquivo de dados (§10).
- `split`: preenchido na Etapa 4.

A parte que dá para tirar do arquivo é preenchida por código. O resto é preenchido à mão.

```python
import hashlib

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()

def metadados_arquivo(path):
    saida = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", path],
                           capture_output=True, text=True)
    info = json.loads(saida.stdout)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    tags = info["format"].get("tags", {})
    return dict(resolucao=f"{video['width']}x{video['height']}", fps=video.get("avg_frame_rate"),
                duracao_s=float(info["format"]["duration"]), creation_time=tags.get("creation_time"),
                location=tags.get("location") or tags.get("com.apple.quicktime.location.ISO6709"))
```

O `creation_time` costuma estar em UTC (termina em `Z`), mas há celulares que gravam a hora local. Confiram com a hora anotada antes de usar. O `location` vem no formato ISO 6709, como `-23.1791-045.8872/` (latitude e longitude negativas no hemisfério sul e a oeste de Greenwich). Confiram também se o quadro lido pelo OpenCV está em pé. Vídeo de celular pode ter metadado de rotação, e o §5 pede registrar a correção de orientação.

Na seção 1, leia o CSV e use a linha do vídeo no lugar de `INFO_CAPTURA[nome]` ao gravar o `metadados.json`.

**2.4 Originais.** Os vídeos ficam em `dados/originais/` e nunca são sobrescritos (§5). O `sha256` na tabela permite verificar que o arquivo não mudou.

**2.5 Placeholder.** Preencha a linha do `video_pluma` com `fonte = desconhecida (placeholder)` e deixe vazios os campos sem informação. As seções 9 e 10 devem verificar se `lat`, `lon`, `inicio_utc` e `azimute_camera_graus` existem e, se não existirem, pular com uma mensagem.

### Commits
```
docs: adiciona definicao do que e considerado pluma
docs: adiciona roteiro de gravacao do video do grupo
feat: adiciona tabela de metadados dos videos
feat: calcula hash e metadados do arquivo com ffprobe
refactor: substitui INFO_CAPTURA pela tabela de metadados
docs: preenche metadados do video placeholder
```

### Pronto quando
- A seção 1 tem a definição de pluma e o roteiro.
- O `metadados.json` de saída tem a linha da tabela no campo `captura`.

---

## Etapa 3: correções da análise temporal atual

**Branch:** `fix/analise-temporal`
**Por quê:**
- §10: com `STRIDE = 5` e `MAX_FRAMES = 150`, o notebook lê só os primeiros 750 quadros, cerca de 25 s dos 80 s do `video_pluma`.
- §7: área, largura e centroide de máscaras cortadas pela borda ficam errados.
- §5 e §10: o `limpar` usa abertura 9×9 e fica só com o maior componente, sem registrar quanto isso altera a máscara.
- §8: com câmera móvel, o Δc mistura o movimento da pluma com o da câmera.

### Como fazer

**3.1 Inspeção do overlay.** Assista ao `video_overlay.mp4` inteiro do `video_pluma` e anote em markdown os trechos em que a máscara erra. Isso vira o ponto de comparação para as etapas 7 e 8.

**3.2 Cobertura do vídeo inteiro.** Calcule o `STRIDE` pelo tamanho do vídeo:
```python
def calcular_stride(path, max_frames):
    cap = cv2.VideoCapture(path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return max(1, int(np.ceil(n / max_frames)))
```
No `video_pluma` (2390 quadros), `MAX_FRAMES = 150` dá `STRIDE = 16`, um quadro a cada 0,53 s. Com `MAX_FRAMES = 300`, o `STRIDE` cai para 8 (0,27 s), se a memória da GPU aguentar. Registre a escolha e o motivo no markdown.

**3.3 Quadros na borda.** O `iou_prev` continua sendo calculado entre quadros consecutivos detectados. O Δc só é calculado quando nenhum dos dois quadros toca a borda. Dentro de `analisar`:
```python
        consecutivo = det and prev is not None and prev["k"] == k - 1
        if consecutivo:
            r["iou_prev"] = round(iou(m, prev["m"]), 3)
        if consecutivo and not r["toca_borda"] and not prev["borda"]:
            dx, dy = r["cx"] - prev["cx"], r["cy"] - prev["cy"]
            # ... resto do calculo de desloc_px, dir_graus e vel_px_s como antes
        prev = dict(k=k, m=m, cx=r["cx"], cy=r["cy"], t=r["t_s"], borda=r["toca_borda"]) if det else None
```
No resumo, informe quantos Δc válidos sobraram. No placeholder vão sobrar poucos, e isso também é um resultado a declarar.

**3.4 Relatório da limpeza** (ideia do `atv-pinho`). Guarde a máscara bruta e meça o efeito do `limpar`:
```python
        bruta = segmentos[k]
        m = limpar(bruta) if limpar_mascaras else bruta
        r["iou_limpeza"] = round(iou(bruta, m), 3)
        r["area_removida_pct"] = round(100 * float((bruta & ~m).sum()) / max(int(bruta.sum()), 1), 2)
```
Se o `iou_limpeza` cair muito em alguns quadros, a limpeza está apagando partes reais de uma pluma fragmentada. Nesse caso, revejam a abertura 9×9 e a regra do maior componente.

**3.5 Câmera fixa ou móvel.** Estime o movimento do fundo (fora da máscara) entre quadros consecutivos:
```python
ORB = cv2.ORB_create(1500)
CASADOR = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
MIN_PARES_FUNDO = 15
LIMIAR_CAMERA_FIXA_PX = 1.0

def movimento_camera(f0, f1, m0, m1):
    g0 = cv2.cvtColor(np.array(f0), cv2.COLOR_RGB2GRAY)
    g1 = cv2.cvtColor(np.array(f1), cv2.COLOR_RGB2GRAY)
    k = np.ones((25, 25), np.uint8)
    # fundo = fora da mascara dilatada, para nao usar pontos da propria fumaca
    fundo0 = 255 * (cv2.dilate(m0.astype(np.uint8), k) == 0).astype(np.uint8)
    fundo1 = 255 * (cv2.dilate(m1.astype(np.uint8), k) == 0).astype(np.uint8)
    p0, d0 = ORB.detectAndCompute(g0, fundo0)
    p1, d1 = ORB.detectAndCompute(g1, fundo1)
    if d0 is None or d1 is None:
        return None
    pares = CASADOR.match(d0, d1)
    if len(pares) < MIN_PARES_FUNDO:
        return None
    a = np.float32([p0[p.queryIdx].pt for p in pares])
    b = np.float32([p1[p.trainIdx].pt for p in pares])
    M, _ = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC)
    return M

def deslocamento_compensado(c0, c1, M):
    # leva o centroide anterior para o referencial do quadro atual antes de subtrair
    x0, y0 = c0
    xp = M[0, 0] * x0 + M[0, 1] * y0 + M[0, 2]
    yp = M[1, 0] * x0 + M[1, 1] * y0 + M[1, 2]
    return c1[0] - xp, c1[1] - yp
```
- Grave `cam_dx = M[0, 2]` e `cam_dy = M[1, 2]` por quadro. Se a mediana de `hypot(cam_dx, cam_dy)` ficar abaixo de `LIMIAR_CAMERA_FIXA_PX`, declare a câmera fixa e use o Δc direto.
- Se a câmera se mexer, grave `dx_comp` e `dy_comp`. Quando `M` for `None` (céu liso, sem pontos), deixe `NaN` e não interpole.
- Se a compensação não for confiável, restrinja a análise aos trechos de câmera parada e diga isso no texto (§8).

### Commits
```
docs: registra inspecao do overlay do video_pluma
fix: calcula stride para cobrir o video inteiro
fix: exclui quadros na borda do calculo do deslocamento
feat: registra efeito da limpeza morfologica por quadro
feat: estima movimento da camera pelo fundo
feat: compensa movimento da camera no deslocamento do centroide
```

### Pronto quando
- O CSV por quadro tem as colunas `iou_limpeza`, `area_removida_pct`, `cam_dx`, `cam_dy`, `dx_comp` e `dy_comp`.
- O resumo mostra a cobertura em segundos, o percentual de quadros na borda, o número de Δc válidos e se a câmera é fixa.

---

## Etapa 4: divisão dos dados e extração de quadros

**Branch:** `feat/divisao-dados`
**Por quê:**
- §4: separar treino, validação e teste antes de ajustar o modelo, agrupando por sequência, local e data.
- §2: quadros parecidos da mesma sequência não podem ficar em lados diferentes.
- §3.1: incluir exemplos negativos.
- §5: registrar cada transformação.

### Como fazer

**4.1 Fontes de dados para o YOLO:**
- **Sequências do grupo:** a fonte principal, e o **teste final** precisa ser o vídeo do grupo (§3.1).
- **`video_pluma2` e `video_pluma3`:** podem servir de treino para o YOLO, porque as caixas serão anotadas à mão. Os erros de máscara do SAM nesses vídeos não importam para o treino. Eles não entram na análise temporal.
- **Datasets públicos de fumaça:** podem completar o treino. Registrem a fonte e a licença na tabela de metadados.
- **Negativos:** quadros de nuvem, névoa e vapor, sem caixa.

**4.2 Divisão por sequência.** Preencha a coluna `split` do `metadados_videos.csv` por **sequência**, nunca por quadro. Sequências do mesmo dia e local ficam no mesmo split.
- **Final:** teste = vídeo(s) do grupo; validação = outra sequência do grupo ou pública; treino = o resto.
- **Provisória, até chegar o vídeo do grupo:** treino = `video_pluma2`, `video_pluma3` e dados públicos; validação = parte dos dados públicos; teste = `video_pluma`. Marquem no notebook que essa divisão é provisória.

Escreva a divisão e o motivo em markdown e chame `registrar_experimento("divisao", ...)` **antes** de treinar.

**4.3 Extração de quadros.** Use um intervalo em segundos (por exemplo, 1 quadro por segundo) para não encher o dataset de quadros quase iguais. Salve na mesma resolução que o SAM usa (`MAX_LADO`), para que as anotações sirvam para o YOLO e para a validação das máscaras.
```python
def registrar_transformacoes(linhas):
    caminho = f"{PASTA_DADOS}/registro_transformacoes.csv"
    pd.DataFrame(linhas).to_csv(caminho, mode="a", header=not os.path.exists(caminho), index=False)

def extrair_quadros(nome, intervalo_s, pasta_saida):
    path = achar_video(nome)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    passo = max(1, round(intervalo_s * fps))
    os.makedirs(pasta_saida, exist_ok=True)
    linhas, i = [], 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if i % passo == 0:
            h, w = bgr.shape[:2]
            e = min(1.0, MAX_LADO / max(h, w))
            if e < 1:
                bgr = cv2.resize(bgr, (int(w * e), int(h * e)), interpolation=cv2.INTER_AREA)
            saida = f"{pasta_saida}/{nome}_f{i:06d}.jpg"
            cv2.imwrite(saida, bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
            linhas.append(dict(origem=path, quadro_video=i, saida=saida,
                               transformacao="resize_inter_area+jpeg95", escala=round(e, 4)))
        i += 1
    cap.release()
    registrar_transformacoes(linhas)
```
No vídeo de teste, use um `passo` múltiplo do `STRIDE`. Assim cada quadro com máscara de referência também é um quadro processado pelo SAM, e a comparação da Etapa 8 é direta, pelo número do quadro no nome do arquivo.

### Commits
```
feat: adiciona coluna de divisao por sequencia na tabela de metadados
docs: justifica divisao treino validacao teste
feat: extrai quadros por intervalo para anotacao
feat: registra transformacoes dos quadros extraidos
```

### Pronto quando
- Cada sequência tem um `split`.
- Os quadros estão no Drive com nomes `<video>_f<quadro>.jpg`.
- O `registro_transformacoes.csv` liga cada quadro ao vídeo original.

---

## Etapa 5: anotações

**Branch:** `feat/anotacoes`
**Por quê:**
- §6: o YOLO precisa de caixas anotadas.
- §7: a máscara do SAM é uma proposta e precisa de uma referência para ser avaliada. Hoje nenhuma métrica do notebook mede se a máscara está certa, e por isso as máscaras erradas dos vídeos 2 e 3 passaram com IoU entre quadros de cerca de 0,9.
- Pergunta 1: avaliar por condição de iluminação, distância, contraste e fundo.

### Como fazer

**5.1 Ferramenta.** Usem Roboflow ou CVAT, que rodam no navegador. Escolham uma e usem a mesma para tudo. Exportem as **caixas no formato YOLO** e as **máscaras de referência como polígonos no formato COCO**.

**5.2 Caixas para o YOLO.**
- Sigam a definição de pluma da Etapa 2: uma caixa por pluma, cobrindo a parte visível conectada à fonte.
- Quadros negativos ficam **sem caixa**. O Ultralytics trata imagem com `.txt` vazio ou ausente como fundo.
- Uma ordem de grandeza razoável: 150 a 300 imagens de treino, com 10% a 20% de negativos, mais todos os quadros extraídos do vídeo de teste.
- Para cada quadro, anotem também a **condição** em `condicoes_quadros.csv`, com as colunas `imagem, iluminacao, distancia, fundo`. Exemplos de valores: `sol`, `nublado`, `contraluz`; `perto`, `longe`; `ceu_limpo`, `nuvem`, `predio`. A pergunta 1 é respondida com essa tabela.

**5.3 Máscaras de referência.**
- Só nos quadros de **teste** (e, se der tempo, em alguns de validação). Façam de 10 a 15 por vídeo de teste: início, meio, fim e os quadros difíceis, com contorno difuso e baixo contraste.
- Contornem à mão, na mesma resolução dos quadros extraídos.
- No texto, chamem a máscara do SAM de "proposta" e a manual de "referência".

**5.4 Importação no notebook.** Copie o export do YOLO para `/content/dataset_yolo/` com `images/{train,val,test}` e `labels/{train,val,test}`, e crie o `.yaml`:
```python
YAML_DATASET = "/content/dataset_yolo/pluma.yaml"
with open(YAML_DATASET, "w") as f:
    f.write("path: /content/dataset_yolo\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: pluma\n")
```
Converta os polígonos COCO em máscaras:
```python
def carregar_referencias(caminho_json):
    coco = json.load(open(caminho_json))
    imagens = {im["id"]: im for im in coco["images"]}
    refs = {}
    for a in coco["annotations"]:
        im = imagens[a["image_id"]]
        m = refs.setdefault(im["file_name"], np.zeros((im["height"], im["width"]), np.uint8))
        for seg in a["segmentation"]:
            pts = np.array(seg, np.float32).reshape(-1, 2).round().astype(np.int32)
            cv2.fillPoly(m, [pts], 1)
    return {k: v.astype(bool) for k, v in refs.items()}
```
Se a ferramenta exportar em RLE em vez de polígonos, mude a opção de exportação.

Mostre uma amostra das caixas e das máscaras desenhadas sobre os quadros para conferir se a importação está certa: coordenadas, escala e nome dos arquivos.

### Commits
```
docs: descreve criterios de anotacao e condicoes dos quadros
feat: importa anotacoes de caixas no formato yolo
feat: cria arquivo de configuracao do dataset yolo
feat: converte poligonos de referencia em mascaras
feat: mostra amostra das anotacoes para conferencia
```

### Pronto quando
- O dataset YOLO tem os três splits.
- As máscaras de referência do teste carregam e aparecem alinhadas com os quadros.

---

## Etapa 6: treino e avaliação do YOLO

**Branch:** `feat/yolo-treino`
**Por quê:** o §6 pede um detector YOLO para a classe pluma, com registro da versão do modelo e do código, da resolução de entrada, das épocas, das sementes e do aumento de dados, além da inspeção de anotações e predições. A pergunta 1 é respondida com ele.

**Modelo:** os arquivos do projeto não citam nenhuma versão do YOLO, então a sugestão é o **Ultralytics YOLO26**, a versão mais recente, lançada em janeiro de 2026. A [documentação da Ultralytics](https://docs.ultralytics.com/models/yolo26) recomenda o YOLO26 para projetos novos. Comecem com `yolo26n.pt` (o menor). Se a revocação ficar baixa, testem o `yolo26s.pt`.

### Como fazer

1. **Copie o dataset do Drive para `/content`** antes de treinar. Ler imagem por imagem do Drive deixa o treino lento.

2. **Declare a configuração em constantes.** Os aumentos de dados precisam representar variações plausíveis (§6):
   ```python
   from ultralytics import YOLO
   import ultralytics

   MODELO_YOLO = "yolo26n.pt"
   IMGSZ = 640
   EPOCAS = 100
   PACIENCIA = 20
   CONF_MIN_YOLO = 0.25
   AUMENTOS = dict(
       fliplr=0.5,     # pluma para a esquerda ou direita e plausivel
       flipud=0.0,     # pluma de cabeca para baixo nao e plausivel
       degrees=0.0,    # camera nivelada
       hsv_h=0.01,     # cor da fumaca muda pouco de matiz
       hsv_s=0.4,
       hsv_v=0.4,      # variacao de iluminacao
       scale=0.4,      # variacao de distancia
       translate=0.1,
       mosaic=1.0,
   )
   ```

3. **Treine:**
   ```python
   modelo_yolo = YOLO(MODELO_YOLO)
   modelo_yolo.train(data=YAML_DATASET, epochs=EPOCAS, imgsz=IMGSZ, patience=PACIENCIA, seed=SEED,
                     deterministic=True, project="/content/runs", name=ID_EXP, **AUMENTOS)
   peso = f"{PASTA_MODELOS}/yolo_pluma_{ID_EXP}.pt"
   shutil.copy(f"/content/runs/{ID_EXP}/weights/best.pt", peso)
   ```
   O Ultralytics pode criar a pasta com um caminho um pouco diferente. Confira onde o `best.pt` foi salvo antes de copiar.

4. **Avalie no teste**, que não foi usado no treino nem na escolha de parâmetros:
   ```python
   modelo_yolo = YOLO(peso)
   r = modelo_yolo.val(data=YAML_DATASET, split="test", imgsz=IMGSZ)
   metricas_yolo = dict(map50=float(r.box.map50), map50_95=float(r.box.map),
                        precisao=float(r.box.mp), revocacao=float(r.box.mr))
   ```

5. **Avalie por condição (pergunta 1) e nos negativos (§3.1).** Para cada imagem de teste, compare a caixa anotada com a melhor caixa predita:
   ```python
   def ler_rotulos_yolo(caminho, W, H):
       if not os.path.exists(caminho):
           return []
       caixas = []
       for linha in open(caminho).read().splitlines():
           if linha.strip():
               _, xc, yc, w, h = map(float, linha.split())
               caixas.append(((xc - w / 2) * W, (yc - h / 2) * H, (xc + w / 2) * W, (yc + h / 2) * H))
       return caixas

   def iou_caixas(a, b):
       ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
       iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
       inter = ix * iy
       uniao = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
       return inter / uniao if uniao > 0 else 0.0

   def caixas_yolo(img):
       r = modelo_yolo.predict(img, imgsz=IMGSZ, conf=CONF_MIN_YOLO, verbose=False)[0]
       return r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()
   ```
   Monte uma tabela por imagem com as colunas `tem_pluma`, `detectou` (IoU ≥ 0,5 com a anotação), `iou_melhor` e `conf`. Junte com `condicoes_quadros.csv` e agrupe por condição: a revocação por iluminação, distância e fundo responde à pergunta 1. Nos negativos, a métrica é a taxa de falsos positivos.

6. **Inspecione anotação e predição lado a lado** (§6): uma grade de quadros de teste com a caixa anotada em verde e a predita em vermelho, incluindo erros e negativos.

7. **Registre:** `ultralytics.__version__`, `MODELO_YOLO`, `IMGSZ`, `EPOCAS`, `SEED`, `AUMENTOS`, o `ID_EXP`, o caminho do peso e as métricas, com `registrar_experimento("yolo", ...)`.

### Commits
```
perf: copia o dataset do drive para o disco local antes do treino
feat: adiciona treino do yolo para a classe pluma
feat: salva pesos do yolo com identificador do experimento
feat: avalia yolo no conjunto de teste
feat: calcula acertos do yolo por condicao de captura
feat: mede falsos positivos nos exemplos negativos
feat: mostra anotacoes e predicoes lado a lado
```

### Pronto quando
- O peso está salvo em `modelos/` com o identificador do experimento.
- O registro tem a configuração completa e as métricas de teste.
- A figura de anotação × predição está no notebook.

---

## Etapa 7: caixa do YOLO como prompt do SAM

**Branch:** `feat/yolo-prompt-sam`
**Por quê:** o §7 diz que as caixas do YOLO servem de regiões candidatas para o SAM. Hoje a caixa é manual. O critério `detectado` atual (área ≥ 0,2%) aceita qualquer mancha. O §8 pede associar detecções entre quadros e registrar os períodos sem detecção.

### Como fazer

1. **Rode o YOLO em todos os quadros processados** e guarde as colunas `conf_yolo` e a caixa por quadro.

2. **Monte o prompt a partir do YOLO.** No primeiro quadro com detecção, converta a caixa para frações da imagem. O `construir_prompt` atual já trabalha com frações:
   ```python
   caixas, confs = caixas_yolo(DADOS[nome]["frames"][k0])
   x1, y1, x2, y2 = caixas[int(np.argmax(confs))]
   W, H = DADOS[nome]["W"], DADOS[nome]["H"]
   PROMPTS[nome] = dict(frame=k0, box=(x1 / W, y1 / H, x2 / W, y2 / H), pos=[], neg=[])
   ```
   O `propagar` atual já propaga para trás quando `frame > 0`. Mantenha o prompt manual antigo guardado em `PROMPTS_MANUAIS`, para a ablação da Etapa 8.

3. **Novo critério de detecção.** Um quadro conta como detectado quando o YOLO vê a pluma **e** a máscara concorda com a caixa:
   ```python
   IOU_CAIXA_MIN = 0.3

   def caixa_da_mascara(m):
       ys, xs = np.nonzero(m)
       return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else None
   ```
   `detectado = conf_yolo >= CONF_MIN_YOLO and iou_caixas(caixa_da_mascara(m), caixa_yolo) >= IOU_CAIXA_MIN and area_pct >= MIN_AREA_PCT`. Quando a máscara estiver vazia ou o YOLO não tiver caixa, o quadro é `detectado = False` direto, sem chamar `iou_caixas`. Grave `iou_mascara_caixa` no CSV. O valor de `IOU_CAIXA_MIN` é um ponto de partida; ajustem na validação, nunca no teste.

4. **Associação com mais de uma caixa** (§8). Se o YOLO devolver várias caixas, escolha a de maior IoU com a caixa da máscara do quadro anterior. Sem quadro anterior, escolha a de maior confiança. Escreva esse critério em markdown.

5. **Re-detecção.** Quando a máscara se perde por `N_PERDA` quadros seguidos e o YOLO ainda vê a pluma, comece um novo trecho naquele quadro com a caixa do YOLO como prompt. O jeito mais simples com as funções atuais:
   - faça `nova_sessao` aceitar uma lista de quadros (`frames=None` usa todos);
   - rode a propagação de novo a partir do quadro de re-detecção, com a caixa nova;
   - junte os trechos no dicionário `segmentos` e grave uma coluna `trecho`.

6. **Períodos sem detecção** (§8). Gere a tabela de lacunas e não interpole:
   ```python
   def lacunas(df):
       sem = ~df.detectado
       grupos = (sem != sem.shift()).cumsum()
       return df[sem].groupby(grupos[sem]).agg(inicio_s=("t_s", "min"), fim_s=("t_s", "max"),
                                               quadros=("frame", "count"))
   ```

### Commits
```
feat: adiciona deteccao do yolo em cada quadro processado
feat: usa caixa do yolo como prompt do sam
feat: define deteccao pela confianca do yolo e concordancia com a mascara
feat: escolhe a deteccao pela sobreposicao com o quadro anterior
feat: re-detecta a pluma com o yolo quando a mascara se perde
feat: adiciona tabela de periodos sem deteccao
```

### Pronto quando
- O notebook roda sem caixa manual.
- O CSV tem `conf_yolo`, `iou_mascara_caixa` e `trecho`.
- A tabela de lacunas aparece no resumo.

---

## Etapa 8: validação das máscaras

**Branch:** `feat/validacao-mascaras`
**Por quê:**
- §7: revisar as máscaras, principalmente nas regiões de contorno difuso ou baixo contraste.
- §3.1: avaliar confusões com estruturas parecidas.
- Pergunta 2: a segmentação representa a forma visível de maneira consistente?

### Como fazer

1. **IoU e Dice contra a referência.** Para cada quadro de teste com referência, compare a proposta do SAM (mesmo `frame_video`) com a máscara manual:
   ```python
   def dice(a, b):
       s = a.sum() + b.sum()
       return float(2 * np.logical_and(a, b).sum() / s) if s else np.nan
   ```
   Mostre a tabela por quadro com média e mínimo. Coloque-a ao lado do `iou_prev`: o `iou_prev` mede estabilidade, e o IoU contra a referência mede correção. A pergunta 2 precisa dos dois.

2. **Contraste ΔE em LAB por quadro** (do `atv-pinho`; pergunta 1):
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
   Grave a coluna `delta_e_anel` e veja se o IoU contra a referência cai quando o contraste é baixo.

3. **Fração da máscara em regiões sem pluma** (do `atv-pinho`). Isso só vale com **câmera fixa**, conforme a Etapa 3. Defina retângulos em frações da imagem para as regiões que nunca são pluma no vídeo (nuvem, árvore, prédio):
   ```python
   REGIOES_SEM_PLUMA = {"video_pluma": {"ceu_esq": (0.00, 0.00, 0.08, 0.30)}}   # ajustar olhando a grade

   def frac_em(mascara, regiao):
       H, W = mascara.shape
       x1, y1, x2, y2 = int(regiao[0] * W), int(regiao[1] * H), int(regiao[2] * W), int(regiao[3] * H)
       return 100 * mascara[y1:y2, x1:x2].sum() / max(mascara.sum(), 1)
   ```
   Grave uma coluna `pct_em_<regiao>` por região. Com câmera móvel, use só o IoU contra a referência.

4. **Ablação de prompt** no quadro de referência, mudando uma coisa por vez, como no `atv-pinho`:
   - caixa manual antiga;
   - só a caixa do YOLO;
   - caixa do YOLO + pontos positivos e negativos;
   - caixa do YOLO + ponto da região ambígua como **positivo** (testa a decisão da Etapa 2).

   Tabela: `area_pct`, IoU contra a referência, fração em regiões sem pluma. Lembrem que o score do modelo mede confiança, não qualidade.

5. **Decisão sobre a região ambígua.** Com a ablação, confirmem ou mudem a decisão da Etapa 2 e escrevam o motivo.

6. **Figura de revisão:** quadro com o contorno da proposta e o contorno da referência em cores diferentes, para cada quadro de teste com referência.

7. Registre as métricas com `registrar_experimento("validacao_mascaras", ...)`.

### Commits
```
feat: calcula iou e dice contra as mascaras de referencia
feat: adiciona contraste delta e em lab por quadro
feat: mede fracao da mascara em regioes sem pluma
feat: adiciona ablacao de prompt no quadro de referencia
docs: registra decisao sobre a regiao ambigua
feat: mostra contornos da proposta e da referencia
```

### Pronto quando
- Existe uma tabela de IoU e Dice contra a referência no teste.
- A ablação está feita e a decisão sobre a região ambígua está escrita.

---

## Etapa 9: super-resolução

**Branch:** `feat/super-resolucao`
**Por quê:** o §5 e a pergunta 5 pedem avaliar a super-resolução comparando com e sem ela nas mesmas imagens, em dados de teste independentes, mantendo original e ampliada vinculadas e inspecionando artefatos.

**Modelo:** Swin2SR ×4 (`caidas/swin2SR-classical-sr-x4-64`), que já roda com a biblioteca `transformers` usada para o SAM. A linha de base é a ampliação bicúbica.

### Como fazer

**Protocolo.** O que dá uma referência confiável é a degradação controlada:
1. Pegue os quadros de teste com máscara de referência (960×540).
2. Reduza ×4 (240×135): essa é a versão "baixa resolução".
3. Amplie de volta ×4 com bicúbica e com Swin2SR.
4. Rode YOLO e SAM no quadro original, no bicúbico e no Swin2SR.
5. Compare com a anotação e a máscara de referência, que estão na resolução original.

```python
from transformers import AutoImageProcessor, Swin2SRForImageSuperResolution

SR_ID = "caidas/swin2SR-classical-sr-x4-64"
FATOR_SR = 4
proc_sr = AutoImageProcessor.from_pretrained(SR_ID)
modelo_sr = Swin2SRForImageSuperResolution.from_pretrained(SR_ID).to(device).eval()

def reduzir(img, fator=FATOR_SR):
    w, h = img.size
    return img.resize((w // fator, h // fator), Image.Resampling.BOX)

def ampliar_bicubica(img, fator=FATOR_SR):
    w, h = img.size
    return img.resize((w * fator, h * fator), Image.Resampling.BICUBIC)

def ampliar_sr(img):
    w, h = img.size
    with torch.inference_mode():
        saida = modelo_sr(**proc_sr(img, return_tensors="pt").to(device))
    arr = saida.reconstruction.squeeze().float().clamp(0, 1).cpu().numpy()
    arr = (np.moveaxis(arr, 0, -1) * 255).round().astype(np.uint8)
    return Image.fromarray(arr[: FATOR_SR * h, : FATOR_SR * w])   # remove o padding do processador
```

Para o SAM em um quadro isolado, use uma sessão de vídeo com um quadro só (`nova_sessao` com `frames=[img]`), com o mesmo prompt vindo do YOLO.

**Vínculo (§5).** Salve `<quadro>_baixa.png`, `<quadro>_bicubica.png` e `<quadro>_swin2sr.png` e registre cada um em `registro_transformacoes.csv`, com a origem e os parâmetros.

**Métricas.** Uma tabela com uma linha por quadro e versão (`original`, `bicubica`, `swin2sr`) e as colunas `yolo_detectou`, `iou_caixa`, `conf_yolo`, `iou_ref`, `dice_ref`. Mostre a média por versão. A pergunta 5 é respondida comparando `swin2sr` com `bicubica`, usando a `original` como teto.

**Artefatos.** Mostre recortes da borda da pluma lado a lado (original, bicúbica, Swin2SR) e a diferença absoluta entre Swin2SR e bicúbica. Verifiquem se o contorno da máscara muda justamente onde a super-resolução criou textura.

**Caso real.** Se o grupo gravar uma sequência de longe, aplique a super-resolução também nela. Sem referência em alta resolução, esse caso só dá inspeção visual e a confiança do YOLO. Declarem isso.

Se faltar memória da GPU, processe em blocos (recortes com sobreposição).

### Commits
```
feat: adiciona reducao e ampliacao bicubica dos quadros de teste
feat: adiciona super-resolucao com swin2sr
feat: registra vinculo entre quadro original e ampliado
feat: compara yolo e sam com e sem super-resolucao
feat: mostra recortes para inspecao de artefatos
```

### Pronto quando
- A tabela original × bicúbica × Swin2SR está calculada no teste.
- A figura de artefatos está no notebook.
- As versões ampliadas estão ligadas aos originais no registro.

---

## Etapa 10: ERA5

**Branch:** `feat/era5`
**Por quê:** o §9 pede obter vento e temperatura do ERA5, registrar produto, variáveis, unidades, nível, resoluções, período e método de extração, e associar cada imagem ao dado correspondente no espaço e no tempo.

### Como fazer

1. **Conta e chave.** Criem uma conta no [Climate Data Store](https://cds.climate.copernicus.eu), abram a página do dataset *ERA5 hourly data on single levels*, aceitem a licença na aba de download e copiem o token pessoal. No Colab, guardem o token em um Secret chamado `CDSAPI_KEY` e liguem o "Acesso ao notebook" desse Secret.

2. **Credencial a partir do Secret** (nunca no código):
   ```python
   !pip install -q cdsapi==<versao> xarray netCDF4
   from google.colab import userdata
   with open(os.path.expanduser("~/.cdsapirc"), "w") as f:
       f.write(f"url: https://cds.climate.copernicus.eu/api\nkey: {userdata.get('CDSAPI_KEY')}\n")
   ```

3. **Download.** Uma área pequena em volta da câmera e as horas que cobrem o vídeo, com uma hora de folga de cada lado. O vento a 100 m entra porque a pluma de chaminé sobe acima de 10 m, e o §9 pede considerar a diferença entre níveis:
   ```python
   import cdsapi

   def baixar_era5(lat, lon, inicio_utc, fim_utc, caminho):
       horas = pd.date_range(inicio_utc.floor("h") - pd.Timedelta(hours=1),
                             fim_utc.ceil("h") + pd.Timedelta(hours=1), freq="h")
       pedido = {
           "product_type": ["reanalysis"],
           "variable": ["10m_u_component_of_wind", "10m_v_component_of_wind",
                        "100m_u_component_of_wind", "100m_v_component_of_wind", "2m_temperature"],
           "year": sorted({f"{h.year}" for h in horas}),
           "month": sorted({f"{h.month:02d}" for h in horas}),
           "day": sorted({f"{h.day:02d}" for h in horas}),
           "time": sorted({f"{h.hour:02d}:00" for h in horas}),
           "area": [lat + 0.5, lon - 0.5, lat - 0.5, lon + 0.5],   # norte, oeste, sul, leste
           "data_format": "netcdf",
           "download_format": "unarchived",
       }
       cdsapi.Client().retrieve("reanalysis-era5-single-levels", pedido).download(caminho)
   ```
   Salve o `.nc` em `dados/era5/`.

4. **Abertura e nomes.** Abra com `xarray.open_dataset` e imprima o `ds` para conferir os nomes. Normalmente as variáveis são `u10`, `v10`, `u100`, `v100` e `t2m`, e o tempo fica em `valid_time` nos arquivos do CDS novo. Os ventos estão em m/s e a temperatura em K (converta para °C).

5. **Associação a cada quadro** (§9). Converta os tempos dos quadros para UTC e interpole no tempo, usando a célula de grade mais próxima no espaço:
   ```python
   # inicio_utc precisa ter fuso no texto, como "2026-12-01T17:05:00Z"
   t0 = pd.Timestamp(meta["inicio_utc"]).tz_convert("UTC").tz_localize(None)
   tempos = t0 + pd.to_timedelta(df.t_s, unit="s")
   ponto = ds.sel(latitude=meta["lat"], longitude=meta["lon"], method="nearest")
   era5_quadros = ponto.interp(valid_time=tempos.values)
   ```
   Grave a distância entre a câmera e o centro da célula usada (fórmula de haversine): ela entra na incerteza. Se preferirem interpolação espacial bilinear (`ds.interp(latitude=..., longitude=...)`), descrevam essa escolha.

6. **Registro do §9** em markdown e no `metadados.json`: produto `reanalysis-era5-single-levels`; variáveis e unidades; níveis 10 m e 100 m acima da superfície e 2 m para a temperatura; grade de 0,25° e resolução horária; período baixado; método de extração (célula mais próxima + interpolação temporal linear); versão ERA5T, se o dado tiver menos de 2 a 3 meses.

7. **Limitação a declarar:** o ERA5 é horário e em grade de 0,25° (cerca de 28 km × 26 km na latitude de São José dos Campos). Para um vídeo de poucos minutos, o vento é praticamente um valor só, que representa a escala da grade e não o microambiente local.

8. **Antes do vídeo do grupo:** para testar o código, use coordenadas e horário de teste, marcados como teste, e não use esse resultado nas respostas.

### Commits
```
chore: adiciona cdsapi e xarray na celula de instalacao
feat: configura credencial do cds pelos secrets do colab
feat: baixa vento e temperatura do era5 para o local e horario do video
feat: associa cada quadro ao era5 por interpolacao temporal
docs: registra produto variaveis e resolucao do era5
```

### Pronto quando
- O CSV por quadro tem `u10`, `v10`, `u100`, `v100` e `t2m_c`.
- O registro do §9 está completo.
- A seção pula com uma mensagem quando faltam `lat`, `lon` ou `inicio_utc`.

---

## Etapa 11: deslocamento aparente × vento

**Branch:** `feat/comparacao-vento`
**Por quê:** o §8 e o §9 pedem conferir convenções, sinais e unidades, considerar a perspectiva da câmera e a diferença entre níveis, e tratar uma compatibilidade como associação possível, não como causa. A pergunta 4 é respondida aqui.

### Como fazer

1. **Convenções**, escritas em markdown:
   - **Imagem:** `x` cresce para a direita e `y` cresce para baixo. No notebook, `dir_graus` usa 0° = direita e 90° = cima.
   - **ERA5:** `u` positivo = vento para leste; `v` positivo = vento para norte. O vetor `(u, v)` aponta **para onde** o vento sopra. A direção meteorológica usual é **de onde** ele vem, 180° de diferença.
   - O "cima" da imagem **não** é o norte. A ligação entre imagem e geografia vem do azimute da câmera.

2. **Projeção do vento na câmera:**
   ```python
   def vento_relativo_camera(u, v, az_camera_graus):
       # camera olhando para o azimute az_camera (horario a partir do norte)
       a = np.radians(az_camera_graus)
       para_direita = u * np.cos(a) - v * np.sin(a)   # componente para a direita na imagem
       para_frente = u * np.sin(a) + v * np.cos(a)    # componente se afastando da camera
       return para_direita, para_frente
   ```

3. **Comparação.** Só a componente horizontal da imagem é comparável. A vertical mistura subida da pluma e profundidade.
   - Use `dx` (ou `dx_comp`, com câmera móvel) dos quadros válidos com `|dx|` acima de um limiar de ruído (`LIMIAR_DX_PX`, tirado da variação do centroide em trechos sem vento aparente ou do `cam_dx` da câmera fixa).
   - Calcule a **fração de quadros** em que o sinal de `dx` concorda com o sinal de `para_direita`, e a **mediana de `dx`** no vídeo. Como o ERA5 dá praticamente um valor por vídeo, a comparação principal é a mediana do vídeo contra esse valor.
   - Faça a conta para 10 m e para 100 m.

4. **Sensibilidade ao azimute.** Recalcule `para_direita` com `az ± incerteza_azimute_graus`. Se o sinal mudar dentro da incerteza, o resultado é **inconclusivo**. Se `para_direita` for pequeno perto de `para_frente` (vento quase na linha de visada), a componente horizontal na imagem não diz muito; declarem isso.

5. **Figura:** o quadro com a seta do deslocamento mediano da pluma e a seta do vento projetado (`para_direita`), com legenda dizendo o que cada seta é.

6. **Texto em três camadas** (§8): (i) deslocamento aparente, em pixels, medido na imagem; (ii) vento do ERA5 em escala de grade; (iii) trajetória por modelo físico, que **não** foi feita e exigiria condições iniciais, hipóteses e validação independente. A conclusão usa a palavra "compatível" ou "incompatível", nunca "causado por".

### Commits
```
feat: projeta o vento do era5 no referencial da camera
feat: compara sentido do deslocamento com o vento projetado
feat: testa sensibilidade ao erro do azimute da camera
feat: adiciona figura do deslocamento e do vento projetado
docs: separa deslocamento aparente vento e trajetoria no texto
```

### Pronto quando
- A tabela de concordância para 10 m e 100 m está pronta, com o teste de sensibilidade.
- O texto separa as três camadas.

---

## Etapa 12: vídeo do grupo

**Branch:** `feat/video-grupo`
**Por quê:** o §3.1 exige validar o modelo com o vídeo capturado pelo grupo.

### Como fazer
1. Copie os originais para `dados/originais/` sem editar.
2. Preencha as linhas na tabela de metadados (Etapa 2), com o `sha256`.
3. Atualize a divisão: o vídeo do grupo vira o **teste**. Se outras sequências do grupo forem para o treino, treine o YOLO de novo com um `ID_EXP` novo.
4. Extraia os quadros, anote as caixas e as condições, e faça as máscaras de referência do teste (etapas 4 e 5).
5. Troque `VIDEOS = ["video_pluma"]` pelo vídeo do grupo.
6. Rode o notebook inteiro: SAM, validação, super-resolução, ERA5 e comparação com o vento, agora com dados reais.

### Commits
```
docs: preenche metadados de captura do video do grupo
feat: adiciona video do grupo como conjunto de teste
feat: adiciona anotacoes e mascaras de referencia do video do grupo
chore: troca o video placeholder pelo video do grupo
```

### Pronto quando
- Todas as seções rodam com o vídeo do grupo.
- O registro de experimentos tem um `ID_EXP` novo para essa execução.

---

## Etapa 13: respostas, limitações e entrega

**Branch:** `docs/respostas-perguntas`
**Por quê:** a seção 2 do PDF pede perguntas verificáveis, respondidas em dados independentes. O resumo do PDF pede incertezas explícitas. O §10 pede que tudo possa ser repetido.

### Como fazer

1. **Seção 11 do notebook: respostas.** Uma tabela e um parágrafo por pergunta, sempre com o número e a incerteza:

   | Pergunta | Onde no notebook | Métrica | Incerteza a declarar |
   |---|---|---|---|
   | 1. Detecção em condições diferentes | Seções 4 e 6 | Revocação e precisão por condição, falsos positivos nos negativos, acerto × ΔE | Poucas sequências; condições desbalanceadas |
   | 2. Segmentação consistente | Seção 6 | IoU e Dice contra a referência; `iou_prev` | Referência manual também erra em contorno difuso |
   | 3. Variação de área, orientação e centroide | Seção 7 | Séries temporais, lacunas, Δc válidos | Medidas em pixels; borda; câmera |
   | 4. Deslocamento compatível com o vento | Seção 10 | Concordância de sinal em 10 m e 100 m, sensibilidade ao azimute | Grade de 0,25°, resolução horária, perspectiva, ERA5T |
   | 5. Efeito da super-resolução | Seção 8 | IoU, Dice e revocação: Swin2SR × bicúbica × original | Degradação sintética não é igual a baixa resolução real |

2. **Seção 12: limitações e reprodutibilidade.**
   - Limitações: resolução da imagem, incerteza da localização e do azimute, escala de grade do ERA5, medidas em pixels sem calibração, quantidade de sequências.
   - Lista de verificação do §10: versões fixas, `SEED`, divisão registrada, `registro_transformacoes.csv`, `registro_experimentos.csv`, pesos e previsões com `ID_EXP`, link do Drive no README.

3. **Atualize o README** com as versões finais, o `ID_EXP` da entrega e o link dos dados.

4. **Entrega.**
   - Na `develop`, desmarque "Omitir a saída das células de código".
   - Rode **Ambiente de execução → Reiniciar sessão e executar tudo**.
   - Salve no GitHub com as saídas.
   - Abra o PR da `develop` para a `main`.

### Commits
```
docs: adiciona respostas das perguntas de pesquisa
docs: adiciona limitacoes e incertezas do metodo
docs: atualiza readme com versoes e link dos dados
chore: salva notebook executado com saidas para entrega
```

### Pronto quando
- O notebook na `main` roda do início ao fim no Colab, com as saídas salvas.
- Cada item da lista abaixo está atendido.

---

## Lista final contra o PDF

- [ ] §1 Definição do que é pluma e das variações incluídas
- [ ] §2 Cinco perguntas respondidas em dados independentes
- [ ] §3.1 Vídeo do grupo documentado, exemplos negativos, validação no vídeo do grupo
- [ ] §3.2 Coordenadas, UTC, fuso original, incerteza da localização
- [ ] §4 Divisão por sequência feita antes do treino
- [ ] §5 Transformações registradas, originais preservados, super-resolução com e sem
- [ ] §6 YOLO treinado com versão, resolução, épocas, seed e aumentos registrados; anotação × predição inspecionadas
- [ ] §7 SAM a partir da caixa do YOLO; máscaras revisadas contra a referência; atributos em pixels e proporções
- [ ] §8 Associação entre quadros, lacunas sem interpolação, Δc em pixels, três camadas separadas
- [ ] §9 ERA5 com registro completo, associação no espaço e no tempo, convenções conferidas, compatibilidade sem causalidade
- [ ] §10 Registro de experimentos, pesos e previsões versionados, notebook repetível
