# ferramenta local para desenhar as mascaras de referencia (secao 7 do guia)
# uso: python anotar_referencias.py [pasta_quadros] [n_quadros]
# grava os poligonos no formato COCO, lido por carregar_referencias() no notebook
#
# controles na janela:
#   clique esquerdo  adiciona um vertice no contorno da pluma
#   clique direito   desfaz o ultimo vertice
#   n                fecha o poligono atual e comeca outro (pluma em mais de um pedaco)
#   s ou Enter       salva o quadro e vai para o proximo
#   p                pula o quadro sem salvar
#   r                recomeca o quadro atual
#   q ou Esc         salva o que ja foi feito e sai
import json, os, sys
import cv2
import numpy as np

PASTA_PROJETO = os.path.abspath("dados_locais/modelagem")
VIDEO = "Incendio_Pluma"
PASTA_QUADROS = sys.argv[1] if len(sys.argv) > 1 else f"{PASTA_PROJETO}/dataset/quadros/{VIDEO}"
N_QUADROS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SAIDA = f"{PASTA_PROJETO}/dataset/anotacoes/referencias_{VIDEO}.json"
ALTURA_TELA = 900          # altura maxima da janela, em px
JANELA = "referencia - pluma"

arquivos = sorted(f for f in os.listdir(PASTA_QUADROS) if f.endswith(".jpg"))
# quadros igualmente espacados: inicio, meio e fim do video
escolhidos = [arquivos[int(k)] for k in np.linspace(0, len(arquivos) - 1, N_QUADROS)]

coco = dict(images=[], annotations=[], categories=[dict(id=1, name="pluma")])
if os.path.exists(SAIDA):
    coco = json.load(open(SAIDA))
feitos = {im["file_name"] for im in coco["images"]}

poligonos, atual = [], []


def desenhar(img, escala):
    tela = cv2.resize(img, None, fx=escala, fy=escala)
    camada = tela.copy()
    for pol in poligonos:
        pts = (np.array(pol) * escala).astype(np.int32)
        cv2.fillPoly(camada, [pts], (0, 0, 255))
    tela = cv2.addWeighted(camada, 0.35, tela, 0.65, 0)
    for pol in poligonos:
        cv2.polylines(tela, [(np.array(pol) * escala).astype(np.int32)], True, (0, 255, 255), 2)
    if atual:
        pts = (np.array(atual) * escala).astype(np.int32)
        cv2.polylines(tela, [pts], False, (0, 255, 0), 2)
        for p in pts:
            cv2.circle(tela, tuple(int(v) for v in p), 3, (0, 255, 0), -1)
    return tela


def ao_clicar(evento, x, y, flags, escala):
    if evento == cv2.EVENT_LBUTTONDOWN:
        atual.append((x / escala, y / escala))
    elif evento == cv2.EVENT_RBUTTONDOWN and atual:
        atual.pop()


def salvar():
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump(coco, open(SAIDA, "w"), indent=1)


cv2.namedWindow(JANELA, cv2.WINDOW_AUTOSIZE)
for n, nome in enumerate(escolhidos):
    if nome in feitos:
        continue
    img = cv2.imread(f"{PASTA_QUADROS}/{nome}")
    h, w = img.shape[:2]
    escala = min(1.0, ALTURA_TELA / h)
    cv2.setMouseCallback(JANELA, ao_clicar, escala)
    poligonos, atual = [], []
    sair = False
    while True:
        tela = desenhar(img, escala)
        cv2.putText(tela, f"{n + 1}/{len(escolhidos)} {nome}", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.imshow(JANELA, tela)
        t = cv2.waitKey(30) & 0xFF
        if t == ord("n") and len(atual) >= 3:
            poligonos.append(list(atual)); atual = []
        elif t in (ord("s"), 13):
            if len(atual) >= 3:
                poligonos.append(list(atual)); atual = []
            if not poligonos:
                print("desenhe pelo menos um poligono antes de salvar (ou use p para pular)")
                continue
            id_img = len(coco["images"]) + 1
            coco["images"].append(dict(id=id_img, file_name=nome, width=w, height=h))
            for pol in poligonos:
                coco["annotations"].append(dict(id=len(coco["annotations"]) + 1, image_id=id_img, category_id=1,
                                                segmentation=[[round(float(v), 1) for p in pol for v in p]]))
            salvar()
            print(f"salvo: {nome} ({len(poligonos)} poligono(s))")
            break
        elif t == ord("p"):
            break
        elif t == ord("r"):
            poligonos, atual = [], []
        elif t in (ord("q"), 27):
            sair = True
            break
    if sair:
        break
cv2.destroyAllWindows()
salvar()
print(f"{len(coco['images'])} quadros com referencia em {SAIDA}")
