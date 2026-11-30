# Convenções do Projeto (Commits, Branches e Código)

Este documento define o fluxo de trabalho do Git, o padrão de nomes das *branches*, o formato das mensagens de *commit* e as regras de escrita do código do **projeto de detecção e análise de pluma** (Modelagem Computacional, Profa. Raquel Lobosco).

**Integrantes:** André Ferreira Santos e André Souza de Almeida.

A entrega é **um único notebook** no GitHub, executado no **Google Colab**. Por isso, algumas regras abaixo tratam de como versionar um notebook editado no Colab.

---

## Padrão de Mensagens de Commit (Uma Linha)

Formato obrigatório (baseado no Conventional Commits):
`<tipo>: <descrição curta no imperativo>`

* Descrição em português, em letras minúsculas e sem acento ou cedilha.
* Use o verbo na forma "adiciona", "corrige", "ajusta", e não "adicionado" ou "add".
* Um commit deve tratar de um assunto só. No Colab, cada "Salvar uma cópia no GitHub" gera um commit; salve ao terminar cada assunto, e não no fim do dia com tudo junto.

Commits antigos do histórico que não seguem esse formato (como `Add files via upload`) são anteriores à definição do padrão e não precisam ser alterados.

---

## Tipos de Commits

* **`feat:`** Adição de uma nova funcionalidade ou etapa do fluxo
  * `feat: adiciona treino do yolo para a classe pluma`
  * `feat: usa caixa do yolo como prompt do sam`
  * `feat: adiciona comparacao com e sem super-resolucao`

* **`fix:`** Correção de um bug, erro de cálculo ou resultado errado
  * `fix: corrige prompt que pegava o ceu no quadro inicial`
  * `fix: corrige sinal da componente v na comparacao com o vento`
  * `fix: exclui quadros na borda do calculo do deslocamento`

* **`refactor:`** Mudança no código que não altera o resultado (refatoração)
  * `refactor: separa leitura do video em funcao propria`
  * `refactor: junta parametros de ajuste na celula de configuracao`

* **`docs:`** Alterações na documentação e nas células markdown do notebook (README, metadados, decisões, respostas)
  * `docs: preenche metadados de captura do video do grupo`
  * `docs: adiciona definicao do que e considerado pluma`
  * `docs: adiciona respostas das perguntas de pesquisa`

* **`style:`** Formatação, nomes, comentários ou ajustes visuais de figuras sem mudar a lógica
  * `style: remove acentos dos comentarios do codigo`
  * `style: ajusta cores do overlay da mascara`

* **`perf:`** Melhoria no desempenho ou no uso de memória
  * `perf: processa super-resolucao em blocos para caber na gpu`
  * `perf: copia o dataset do drive para o disco local antes do treino`

* **`chore:`** Tarefas de manutenção, configuração ou dependências sem alterar a análise
  * `chore: fixa versoes do transformers e do ultralytics`
  * `chore: ignora videos e pesos no .gitignore`

---

## Fluxo de Trabalho e Padrão de Branches

### Estrutura das Branches

* **`main`**: Branch principal com o notebook estável e pronto para entrega.
* **`develop`**: Branch de desenvolvimento integrado. É criada a partir da `main` e serve como base para a criação e junção de todas as tarefas.
* **Branches de tarefas (`<tipo>/<titulo>`)**: Criadas a partir da `develop` para desenvolver uma etapa, corrigir um erro ou refatorar. O `<tipo>` usa os mesmos tipos dos commits e o `<titulo>` fica em kebab-case, sem acento.
  * Exemplos: `feat/yolo-treino`, `feat/era5`, `fix/deslocamento-borda`, `docs/metadados-video`.

### Fluxo de Desenvolvimento

1. Crie uma nova branch a partir da `develop`:
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b <tipo>/<titulo-da-branch>
   git push -u origin <tipo>/<titulo-da-branch>
   ```
   Também dá para criar a branch pelo site do GitHub: selecione a `develop` no seletor de branches, digite o nome novo e clique em "Create branch".

2. Abra o notebook da sua branch no Colab pelo endereço:
   `https://colab.research.google.com/github/<usuario>/<repositorio>/blob/<tipo>/<titulo-da-branch>/<caminho>/<notebook>.ipynb`

3. Desenvolva as alterações e salve cada assunto com **Arquivo → Salvar uma cópia no GitHub**, escolhendo o mesmo repositório, a **sua branch** e o mesmo caminho do arquivo. A mensagem de commit do diálogo segue o padrão acima.

4. Abra um Pull Request (PR) da sua branch com destino à `develop`.

5. De preferência, o outro integrante revisa e faz o merge. A revisão inclui abrir o notebook da branch no Colab e rodar **Ambiente de execução → Reiniciar sessão e executar tudo**. Qualquer um dos dois pode fazer o merge se necessário.

6. Após a validação na `develop`, é feito o PR da `develop` para a `main`.

### Regras para o notebook

* **Uma etapa por vez em cada seção.** Como tudo fica em um único `.ipynb`, duas branches abertas mexendo na mesma seção quase sempre geram conflito. Combine entre vocês quem está em qual seção.
* **Salve sem saídas nas branches de tarefa.** Em **Editar → Configurações do notebook**, marque "Omitir a saída das células de código ao salvar este notebook". Isso reduz o tamanho do arquivo e os conflitos. O PR da `develop` para a `main` (entrega) leva o notebook executado do início ao fim **com** as saídas.
* **Antes de abrir o PR**, atualize a sua branch com a `develop` (botão "Update branch" do PR ou `git merge develop` localmente).

### Conflitos de Merge

Leia as duas versões do trecho em conflito, mantenha o comportamento que as duas branches queriam, remova os marcadores de conflito e rode o notebook inteiro no Colab antes de concluir o merge. Em `.ipynb`, os marcadores de conflito quebram o JSON. Use o `nbdime` (`pip install nbdime` e `nbdime mergetool`) para resolver por célula, ou mantenha uma das versões e refaça manualmente no Colab as células da outra. O commit de resolução usa o tipo `fix:`, como em `fix: resolve conflito de merge`.

---

## Regras de Código

* **Idioma:** nomes de funções e variáveis em português, em `snake_case`, como `ler_video`, `aplicar_prompt`, `mascara_inicial`.
* **Constantes de ajuste:** em MAIÚSCULAS com `_`, declaradas na célula de configuração da seção que as usa, como `STRIDE`, `MAX_LADO`, `MIN_AREA_PCT`, `CONF_MIN_YOLO`. Não espalhe números mágicos pelo código.
* **Comentários no código:** em português, **sem acento e sem caracteres especiais** (`nao`, `mascara`, `direcao`, `regiao`).
* **Células markdown:** em português, **com** acentos. Cada seção do notebook começa com uma célula markdown dizendo o que ela faz e qual seção do PDF da professora ela atende (por exemplo, "§6 Treinamento do detector YOLO").
* **Unidades no nome:** colunas e variáveis com medida levam o sufixo da unidade, como no CSV atual: `_px`, `_pct`, `_graus`, `_s`, `_m`, `_m_s`. Medidas na imagem ficam em pixels ou proporções; nada de "velocidade" sem dizer que é `px/s`.
* **Coordenadas de prompt** em fração da imagem (0 a 1), como no notebook atual.
* **Aleatoriedade:** toda operação aleatória usa a constante `SEED`.
* **Versões:** a célula de instalação fixa as versões (`pip install pacote==x.y.z`). Nada de `pip install -U` sem versão.
* **Caminhos:** todos os caminhos vêm de constantes da célula de configuração (`PASTA_PROJETO`, `PASTA_DADOS`, `PASTA_RESULTADOS`).
* **Arquivos de dados e resultados:** nomes em `snake_case`, sem acento, como `video_pluma.mp4` e `atributos_por_quadro.csv`. Pesos e previsões levam o identificador do experimento, como `yolo_pluma_exp03.pt`.
* **Arquivos grandes:** o GitHub recusa arquivos acima de 100 MB. Vídeos, quadros extraídos e datasets ficam na pasta compartilhada do Google Drive, com o link no README. Vão para o Git o notebook, o README, as convenções, os CSVs de metadados, de registro e de resultados, as figuras e os pesos pequenos.
* **Chaves e senhas:** a chave da API do Copernicus (CDS) fica nos **Secrets do Colab** (ícone de chave na barra lateral) e é lida com `google.colab.userdata`. Nunca escreva a chave no notebook nem faça commit dela.
* **Atividades anteriores:** não altere as pastas de atividades já entregues (como `exc_19_10/`) sem pedido do grupo.
