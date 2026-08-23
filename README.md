
link do repositorio https://github.com/fbgrangeiro/Deep_learning

# Deep Learning and Vision — Deep Neural Networks

Entrega da disciplina: dois projetos práticos em PyTorch (MLP e CNN 1D) e três estudos de caso
de diagnóstico, além dos logs de TensorBoard e do relatório técnico em PDF.

---

## Estrutura

```
entrega/
├── README.md                     <- este arquivo
├── requirements.txt              <- versões exatas do ambiente
│
├── projeto1_mlp/
│   ├── projeto1_mlp_bike_sharing.ipynb    <- notebook autocontido (executado, com saídas)
│   ├── data/                              <- UCI Bike Sharing (baixado automaticamente)
│   └── checkpoints/                       <- state_dict dos modelos (.pt)
│
├── projeto2_cnn1d/
│   ├── projeto2_cnn1d_uci_har.ipynb       <- notebook autocontido (executado, com saídas)
│   ├── data/                              <- UCI HAR (baixado automaticamente)
│   └── checkpoints/                       <- state_dict dos modelos (.pt)
│
├── runs/                         <- logs do TensorBoard dos dois projetos
│
└── relatorio/
    ├── <nome>_deep-learning-and-vision_deep-neural-networks.pdf   <- relatório entregue
    ├── relatorio.html                     <- fonte do PDF
    ├── gerar_relatorio.py                 <- monta o HTML a partir dos JSONs
    ├── gerar_pdf.py                       <- gera HTML + PDF com o nome de arquivo exigido
    ├── figuras/                           <- todas as figuras dos notebooks
    ├── resultados_projeto1.json           <- números exportados pelo notebook 1
    └── resultados_projeto2.json           <- números exportados pelo notebook 2
```

Nenhum número do relatório é digitado à mão: `gerar_relatorio.py` lê os dois JSONs exportados
pelos notebooks e injeta os valores no texto. Reexecutar os notebooks e regerar o PDF mantém
relatório e código sincronizados por construção.

---

## Reprodução

### 1. Ambiente

```bash
# com GPU NVIDIA (CUDA 12.8) — reproduz o ambiente original
pip install torch==2.11.0+cu128 torchvision==0.26.0+cu128 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# ou somente CPU
pip install torch==2.11.0 torchvision==0.26.0
pip install -r requirements.txt
```

### 2. Execução

Os dois notebooks são **autocontidos** e rodam de ponta a ponta sem edição manual: cada um baixa o
próprio dataset do repositório UCI na primeira execução, treina, avalia e exporta figuras, checkpoints
e um JSON de resultados.

```bash
jupyter lab
# abrir e executar:
#   projeto1_mlp/projeto1_mlp_bike_sharing.ipynb
#   projeto2_cnn1d/projeto2_cnn1d_uci_har.ipynb
```

Ou, sem abrir a interface:

```bash
jupyter nbconvert --to notebook --execute --inplace projeto1_mlp/projeto1_mlp_bike_sharing.ipynb
jupyter nbconvert --to notebook --execute --inplace projeto2_cnn1d/projeto2_cnn1d_uci_har.ipynb
```

**Único ajuste manual possível:** a variável `DATA_DIR`, na célula de configuração de cada notebook,
caso os dados já estejam em outro lugar do disco. Sem alteração nenhuma, o download é automático.

Os notebooks fixam semente (`SEED = 42`) em `random`, `numpy` e `torch`. Pequenas variações de última
casa decimal podem ocorrer entre GPUs diferentes por conta do não determinismo de kernels CUDA.

### 3. Regerar o relatório em PDF

```bash
cd relatorio
python gerar_pdf.py "Francisco Bruno Lopes Grangeiro"
```

Produz `relatorio.html` a partir dos JSONs e imprime o PDF via Chrome/Edge headless, já com o
nome de arquivo exigido pela entrega. O nome completo vai para a capa; o nome do arquivo segue o
template `nome_sobrenome` (primeiro e último elemento). Para usar o nome completo no arquivo:
`python gerar_pdf.py "Francisco Bruno Lopes Grangeiro" --arquivo "francisco_bruno_lopes_grangeiro"`. Sem Chrome/Edge, abra `relatorio.html` no navegador e use
*Imprimir → Salvar como PDF* (A4, margens padrão, sem cabeçalho/rodapé).

### 4. TensorBoard

```bash
tensorboard --logdir runs
```

Escalares registrados por época em **todos** os treinamentos: `loss/train`, `loss/val`, `lr`,
`metric/<métrica>/train`, `metric/<métrica>/val`, `grad_norm/global_mean`, `grad_norm/global_max` e
a norma do gradiente **por camada** (`grad_norm/h0`, `h1`, …). O treinamento final do Projeto 1
registra também histogramas de peso por camada.

Organização das *runs*:

| Prefixo | Conteúdo |
|---|---|
| `p1_cls/*` | ablações de classificação do Projeto 1 (arquitetura, ativação, init, normalização, dropout, scheduler, encoding) |
| `p1_reg/*` | variante de regressão do Projeto 1 |
| `p1_diag/*` | diagnóstico de vanishing gradient (antes e depois da correção) |
| `p2/*` | Projeto 2: varredura de LR, ablações de kernel/arquitetura/augmentation, modelo final |
| `p2_diag/*` | diagnóstico da normalização de canais (antes e depois) |
| `p2_alt/*` | GRU bidirecional — verificação empírica da alternativa arquitetural da Etapa 2 |

### 5. Checkpoints

Cada `.pt` guarda `model_state` (o `state_dict`), a configuração da arquitetura (`cfg`), a época, a
métrica de validação e os metadados de pré-processamento. Recarga:

```python
blob = torch.load("checkpoints/p1_cls_FINAL.pt", map_location="cpu", weights_only=False)
model = MLP(**blob["cfg"])            # a classe está definida no próprio notebook
model.load_state_dict(blob["model_state"])
model.eval()
```

Os notebooks verificam essa recarga por igualdade exata dos logits — seção 10.2 em ambos.

---

## Datasets

| Projeto | Dataset | Origem | Tamanho |
|---|---|---|---|
| 1 | Bike Sharing (horário) | [UCI ML Repository #275](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) | 17.379 registros × 16 atributos |
| 2 | Human Activity Recognition Using Smartphones | [UCI ML Repository #240](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) | 10.299 janelas de 9×128 amostras |

Ambos são baixados automaticamente pelos notebooks. Nenhuma credencial é necessária.

As pastas `data/` acompanham o pacote para que os notebooks rodem sem depender de conexão. Elas
respondem por quase todo o tamanho da entrega (~270 MB de 306 MB) e **podem ser apagadas antes de
compactar**: na primeira execução, cada notebook baixa e extrai o próprio dataset do UCI.

```bash
rm -rf projeto1_mlp/data projeto2_cnn1d/data    # entrega cai para ~35 MB
```

---

## Uso de ferramentas de IA

Este trabalho foi desenvolvido com apoio do **Claude (Anthropic)** na implementação do código,
na organização dos experimentos e na redação do relatório. Todas as escolhas de modelagem,
os resultados numéricos e as conclusões foram verificados por execução própria do código
incluído nesta entrega. A declaração completa de uso está na seção final do relatório em PDF.
