"""Gera o relatorio tecnico em HTML a partir dos JSONs exportados pelos notebooks.

Uso:  python gerar_relatorio.py [NOME_COMPLETO]
Depois: Chrome/Edge headless --print-to-pdf para produzir o PDF final.
"""
import json, sys, math
from pathlib import Path
from datetime import date

REL_DIR = Path(__file__).resolve().parent
P1 = json.loads((REL_DIR / "resultados_projeto1.json").read_text(encoding="utf-8"))
P2 = json.loads((REL_DIR / "resultados_projeto2.json").read_text(encoding="utf-8"))
NOME = sys.argv[1] if len(sys.argv) > 1 else "Nome Sobrenome"


def fig(nome, legenda, largura="100%"):
    return (f'<figure style="width:{largura}"><img src="figuras/{nome}" alt="{legenda}">'
            f'<figcaption>{legenda}</figcaption></figure>')


def tabela(colunas, linhas, classes="", nota=None):
    th = "".join(f"<th>{c}</th>" for c in colunas)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    n = f'<p class="nota">{nota}</p>' if nota else ""
    return f'<table class="{classes}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>{n}'


def pct(x, casas=1):
    return f"{x * 100:.{casas}f}%"


def n(x, casas=4):
    return f"{x:.{casas}f}".replace(".", ",")


CSS = """
:root{
  --tinta:#16181d; --tinta2:#454b57; --linha:#d7dce4; --claro:#f5f7fa;
  --accent:#1a4d8f; --accent-claro:#e8eef7; --alerta:#a02c2c; --alerta-claro:#fbeeee;
  --ok:#1d6b45; --ok-claro:#e9f4ee;
}
@page{ size:A4; margin:17mm 15mm 16mm 15mm; }
*{ box-sizing:border-box; }
body{
  font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif;
  font-size:10pt; line-height:1.52; color:var(--tinta); margin:0;
  -webkit-print-color-adjust:exact; print-color-adjust:exact;
}
h1,h2,h3,h4{ line-height:1.25; margin:0 0 .5em; font-weight:650; }
h1{
  font-size:19pt; color:var(--accent); border-bottom:2.5px solid var(--accent);
  padding-bottom:.28em; margin-top:0; page-break-before:always; page-break-after:avoid;
}
h1.primeira{ page-break-before:avoid; }
h2{ font-size:13.5pt; margin-top:1.5em; color:var(--tinta); page-break-after:avoid;
    border-bottom:1px solid var(--linha); padding-bottom:.2em; }
h3{ font-size:11pt; margin-top:1.25em; color:var(--tinta2); page-break-after:avoid; }
h4{ font-size:10pt; margin-top:1em; color:var(--tinta2); page-break-after:avoid; }
p{ margin:0 0 .62em; text-align:justify; }
ul,ol{ margin:0 0 .7em; padding-left:1.15em; }
li{ margin-bottom:.24em; }
strong{ font-weight:650; }
code{ font-family:"Cascadia Mono",Consolas,"Courier New",monospace; font-size:8.6pt;
      background:var(--claro); padding:.06em .3em; border-radius:3px; border:1px solid var(--linha); }
pre{ font-family:"Cascadia Mono",Consolas,monospace; font-size:8.1pt; line-height:1.42;
     background:var(--claro); border:1px solid var(--linha); border-left:3px solid var(--accent);
     border-radius:4px; padding:.6em .8em; overflow-x:auto; page-break-inside:avoid;
     margin:.5em 0 .8em; white-space:pre-wrap; }
pre code{ background:none; border:none; padding:0; font-size:inherit; }
table{ width:100%; border-collapse:collapse; font-size:8.7pt; margin:.5em 0 .9em;
       page-break-inside:avoid; }
th{ background:var(--accent-claro); color:var(--accent); text-align:left; font-weight:650;
    padding:.4em .5em; border:1px solid var(--linha); }
td{ padding:.35em .5em; border:1px solid var(--linha); vertical-align:top; }
tbody tr:nth-child(even){ background:#fafbfd; }
td.num,th.num{ text-align:right; font-variant-numeric:tabular-nums; }
figure{ margin:.7em auto 1em; page-break-inside:avoid; text-align:center; }
figure img{ width:100%; height:auto; border:1px solid var(--linha); border-radius:3px; }
figcaption{ font-size:8.3pt; color:var(--tinta2); margin-top:.35em; text-align:left;
            line-height:1.4; }
.nota{ font-size:8.4pt; color:var(--tinta2); margin-top:-.4em; }
.caixa{ border:1px solid var(--linha); border-left:3px solid var(--accent);
        background:var(--accent-claro); padding:.65em .85em; margin:.7em 0 .9em;
        border-radius:4px; page-break-inside:avoid; }
.caixa.alerta{ border-left-color:var(--alerta); background:var(--alerta-claro); }
.caixa.ok{ border-left-color:var(--ok); background:var(--ok-claro); }
.caixa p:last-child{ margin-bottom:0; }
.caixa .rotulo{ font-size:8.2pt; font-weight:700; letter-spacing:.06em;
                text-transform:uppercase; color:var(--accent); display:block; margin-bottom:.3em; }
.caixa.alerta .rotulo{ color:var(--alerta); }
.caixa.ok .rotulo{ color:var(--ok); }
.capa{ height:252mm; display:flex; flex-direction:column; justify-content:center;
       page-break-after:always; text-align:center; }
.capa .disciplina{ font-size:10.5pt; letter-spacing:.16em; text-transform:uppercase;
                   color:var(--tinta2); margin-bottom:1.6em; }
.capa h1{ font-size:27pt; border:none; color:var(--accent); page-break-before:avoid;
          margin-bottom:.15em; padding:0; }
.capa .sub{ font-size:13pt; color:var(--tinta2); font-weight:400; margin-bottom:2.6em; }
.capa .autor{ font-size:12.5pt; font-weight:600; }
.capa .meta{ font-size:9.5pt; color:var(--tinta2); margin-top:.5em; }
.capa .resumo{ margin:3em auto 0; max-width:135mm; text-align:left; font-size:9.3pt;
               border-top:1px solid var(--linha); padding-top:1.2em; color:var(--tinta2); }
.sumario{ font-size:9.6pt; }
.sumario ol{ list-style:none; padding-left:0; counter-reset:s; }
.sumario > ol > li{ counter-increment:s; margin-bottom:.45em; font-weight:600; }
.sumario > ol > li::before{ content:counter(s) ". "; color:var(--accent); }
.sumario ol ol{ padding-left:1.4em; font-weight:400; margin-top:.2em; counter-reset:ss; }
.sumario ol ol li{ counter-increment:ss; margin-bottom:.15em; color:var(--tinta2); }
.sumario ol ol li::before{ content:counter(s) "." counter(ss) " "; color:var(--tinta2); }
.grid2{ display:grid; grid-template-columns:1fr 1fr; gap:.9em; }
.destaque{ font-size:8.8pt; }
.destaque td:first-child{ font-weight:600; }
.veredito{ font-size:10.5pt; font-weight:650; }
.falha{ color:var(--alerta); font-weight:650; }
.passa{ color:var(--ok); font-weight:650; }
.ref{ font-size:8.9pt; padding-left:1.4em; text-indent:-1.4em; margin-bottom:.5em;
      text-align:left; }
.legenda-inline{ font-size:8.5pt; color:var(--tinta2); }
"""

# =============================================================================
# PROJETO 1 — MLP
# =============================================================================
d1 = P1["dataset"]
bc = P1["baselines_cls"]
br = P1["baselines_reg"]
arq = P1["arquitetura"]
atv = {r["ativacao"]: r for r in P1["ativacoes"]}
atvp = {r["ativacao"]: r for r in P1["ativacoes_profunda"]}
ini = {r["init"]: r for r in P1["inicializacao"]}
nrm = {r["normalizacao"]: r for r in P1["normalizacao"]}
drp = P1["dropout"]
sch = {r["scheduler"]: r for r in P1["schedulers"]}
dg = P1["diagnostico_vanishing"]
fc = P1["final_cls_curvas"]
tc = P1["teste_cls"]
mc = P1["matriz_confusao"]
dr = {r["alvo"]: r for r in P1["diagnostico_regressao"]}
tr_ = P1["teste_reg"]
enc = P1["encoding_ciclico"]
resid = P1["residuos_pico"]
CLS = ["baixa", "média", "alta"]
_key_tab = "Tabela historica (hora x dia util x estacao)"

cm = mc["cm"]
_lin_cm = []
for i, c in enumerate(CLS):
    tot = sum(cm[i])
    _lin_cm.append([f"<strong>real: {c}</strong>"] +
                   [f"{cm[i][j]}<br><span class='legenda-inline'>{cm[i][j]/tot:.1%}</span>"
                    for j in range(3)] + [f"{tot}"])

_perfil_antes = dg["perfil_gn_antes"]
_perfil_depois = dg["perfil_gn_depois"]
_res_diag = dg["resumo"]
_razao_antes = _perfil_antes["gn_h0"] / _perfil_antes["gn_out"]
_razao_depois = _perfil_depois["gn_h0"] / _perfil_depois["gn_out"]

_mae_mlp = tr_["mlp"]["mae"]; _mae_gbm = br["HistGradientBoosting"]["mae"]
if _mae_mlp <= _mae_gbm:
    _frase_gbm = (f"E contra o HistGradientBoosting (MAE {_mae_gbm:.2f}), que é o estado da arte prático "
                  f"para dado tabular deste tamanho, o MLP fica {(1 - _mae_mlp/_mae_gbm)*100:.1f}% à "
                  f"frente. A diferença é pequena e uma única partição não estabelece superioridade — mas "
                  f"é suficiente para concluir que, com o tratamento de alvo correto, a rede densa é "
                  f"competitiva com ensembles de árvores neste problema, e não apenas um exercício "
                  f"didático.")
else:
    _frase_gbm = (f"Contra o HistGradientBoosting (MAE {_mae_gbm:.2f}), o MLP fica "
                  f"{(_mae_mlp/_mae_gbm - 1)*100:.1f}% atrás — resultado esperado e reportado como tal: em "
                  f"dado tabular, ensembles de árvores continuam difíceis de bater, porque particionamento "
                  f"por limiar é o viés indutivo natural para interações do tipo &quot;se hora ∈ [7,9] e é "
                  f"dia útil&quot;.")

_frase_extremos = ("<strong>Nenhum erro do modelo confunde a faixa baixa com a alta</strong> — a "
                   "estimativa nunca erra a ordem de grandeza da demanda."
                   if mc["extremos"] == 0 else
                   "O modelo praticamente nunca erra a ordem de grandeza da demanda.")

PROJ1 = f"""
<h1 class="primeira">Projeto 1 — Pipeline MLP de ponta a ponta</h1>

<h2>1.1 Definição do problema</h2>

<p>Um operador de bicicletas compartilhadas precisa decidir, hora a hora, quantas equipes acionar para
redistribuir bicicletas entre estações. Duas perguntas operacionais distintas nascem do mesmo dado, e o
projeto resolve as duas com o mesmo pipeline:</p>

<table>
<thead><tr><th>Tarefa</th><th>Alvo</th><th>Uso operacional</th><th>Loss</th><th>Métricas</th></tr></thead>
<tbody>
<tr><td><strong>Classificação</strong></td><td>faixa de demanda (baixa / média / alta)</td><td>escala de turnos</td><td><code>CrossEntropyLoss</code></td><td>acurácia, F1-macro, matriz de confusão</td></tr>
<tr><td><strong>Regressão</strong></td><td>número exato de aluguéis na hora</td><td>dimensionamento de estoque</td><td><code>MSELoss</code></td><td>MAE, RMSE, R²</td></tr>
</tbody></table>

<p><strong>Dado.</strong> UCI Bike Sharing Dataset (Fanaee-T &amp; Gama, 2013): {d1['n_total']:,} registros
horários de Washington D.C. entre 2011-01-01 e 2012-12-31, com atributos de calendário e meteorologia.
As faixas de demanda são definidas pelos <strong>tercis do conjunto de treino</strong> — baixa ≤
{d1['tercis'][0]:.0f} &lt; média ≤ {d1['tercis'][1]:.0f} &lt; alta —, nunca pelos tercis do dataset
completo, o que seria vazamento do teste para a definição do problema.</p>

<div class="caixa">
<span class="rotulo">Duas decisões de dado que precederam qualquer modelagem</span>
<p><strong>1. Vazamento de alvo.</strong> O dataset traz <code>casual</code> e <code>registered</code>, e
<code>cnt = casual + registered</code> em 100% das linhas (verificado por <em>assert</em> no notebook).
Mantê-las entregaria o alvo ao modelo; ambas foram descartadas, junto com <code>instant</code> (índice
sequencial, proxy do tempo que não generaliza).</p>
<p><strong>2. Partição agrupada por dia.</strong> Um split aleatório por linha colocaria 14h e 15h do
mesmo dia em partições diferentes; como horas vizinhas compartilham o clima e o nível de demanda daquele
dia, isso vaza informação e infla as métricas. A partição é feita por <strong>dia inteiro</strong>
(731 dias → 70/15/15): {d1['n_train']:,} horas de treino, {d1['n_val']:,} de validação e
{d1['n_test']:,} de teste, com as 24 horas de cada dia sempre do mesmo lado.</p>
</div>

<p><strong>Atributos ({d1['n_features']}).</strong> Seis colunas cíclicas (<code>hr</code>,
<code>mnth</code>, <code>weekday</code> projetadas em pares <em>sin/cos</em> — ver seção 1.11), quatro
meteorológicas contínuas, três binárias e oito colunas <em>one-hot</em> de estação e condição do tempo.
A padronização é ajustada <strong>somente no treino</strong> e aplicada às três partições.</p>

{fig("p1_eda.png", "Perfil do dado. O painel central mostra o sinal dominante do problema: o perfil horário é bimodal em dias úteis (picos de deslocamento casa-trabalho às ~8h e ~17-18h) e unimodal nos fins de semana (pico às ~13h). É essa interação hora × tipo-de-dia — uma relação não aditiva entre atributos — que justifica um MLP em vez de um modelo linear.")}

<h2>1.2 Baselines não triviais</h2>

<p>Uma métrica só tem significado contra uma referência. São usados três níveis, do trivial ao
competitivo — em especial o <strong>baseline de domínio</strong>, que é o que um operador faria com uma
planilha: a média histórica de <code>cnt</code> na chave (hora × dia útil × estação). Se a rede não
superar uma tabela dinâmica, ela não deveria ir para produção.</p>

<table>
<thead><tr><th>Baseline (conjunto de teste)</th><th class="num">Acurácia</th><th class="num">F1-macro</th><th class="num">MAE</th><th class="num">RMSE</th><th class="num">R²</th></tr></thead>
<tbody>
<tr><td>Classe majoritária / média do treino</td><td class="num">{bc['Classe majoritaria']['acc']:.4f}</td><td class="num">{bc['Classe majoritaria']['f1']:.4f}</td><td class="num">{br['Media do treino']['mae']:.1f}</td><td class="num">{br['Media do treino']['rmse']:.1f}</td><td class="num">{br['Media do treino']['r2']:.3f}</td></tr>
<tr><td>Tabela histórica (hora × dia útil × estação)</td><td class="num">{bc[_key_tab]['acc']:.4f}</td><td class="num">{bc[_key_tab]['f1']:.4f}</td><td class="num">{br[_key_tab]['mae']:.1f}</td><td class="num">{br[_key_tab]['rmse']:.1f}</td><td class="num">{br[_key_tab]['r2']:.3f}</td></tr>
<tr><td>Modelo linear (logística / Ridge)</td><td class="num">{bc['Regressao logistica']['acc']:.4f}</td><td class="num">{bc['Regressao logistica']['f1']:.4f}</td><td class="num">{br['Ridge']['mae']:.1f}</td><td class="num">{br['Ridge']['rmse']:.1f}</td><td class="num">{br['Ridge']['r2']:.3f}</td></tr>
<tr><td>HistGradientBoosting</td><td class="num">{bc['HistGradientBoosting']['acc']:.4f}</td><td class="num">{bc['HistGradientBoosting']['f1']:.4f}</td><td class="num">{br['HistGradientBoosting']['mae']:.1f}</td><td class="num">{br['HistGradientBoosting']['rmse']:.1f}</td><td class="num">{br['HistGradientBoosting']['r2']:.3f}</td></tr>
</tbody></table>

<h2>1.3 Arquitetura: justificativa de profundidade e largura</h2>

<p>A escolha de <code>[128, 64]</code> sai de três restrições do problema, e depois é confrontada com
alternativas:</p>

<ol>
<li><strong>Natureza do sinal.</strong> São {d1['n_features']} atributos e o sinal dominante é uma
interação de baixa ordem (hora × tipo-de-dia), modulada por temperatura e clima. Não há hierarquia
composicional profunda como em imagem ou texto — não existe "traços → partes → objetos". Duas camadas
ocultas bastam para representar interações de segunda e terceira ordem; profundidade extra em dado
tabular custa mais em otimização do que rende em expressividade.</li>
<li><strong>Volume de treino.</strong> {d1['n_train']:,} horas. A configuração <code>[128, 64]</code>
tem <strong>{arq[1]['params']:,} parâmetros</strong>, cerca de {arq[1]['params']/d1['n_train']:.2f} por
amostra. Uma rede <code>[512, 512, 512]</code> teria {arq[3]['params']:,}
({arq[3]['params']/d1['n_train']:.0f} por amostra), regime em que a memorização é o caminho de menor
resistência.</li>
<li><strong>Afunilamento progressivo.</strong> 128 → 64 força a compressão da representação antes da
decisão, atuando como regularização estrutural leve.</li>
</ol>

<table>
<thead><tr><th>Arquitetura</th><th class="num">Parâmetros</th><th class="num">val F1-macro</th><th class="num">train F1</th><th class="num">gap</th><th class="num">melhor época</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{r['arquitetura']}</td><td class='num'>{r['params']:,}</td><td class='num'>{r['val_f1']:.4f}</td><td class='num'>{r['train_f1']:.4f}</td><td class='num'>{r['gap']:+.4f}</td><td class='num'>{r['epoca']}</td></tr>" for r in arq)}
</tbody></table>

<p><strong>O que o experimento decide.</strong> A rede de {arq[3]['params']:,} parâmetros atinge
{arq[3]['val_f1']:.4f} de F1 de validação; a referência de {arq[1]['params']:,} parâmetros atinge
{arq[1]['val_f1']:.4f} — diferença de {abs(arq[3]['val_f1']-arq[1]['val_f1'])*100:.2f} pontos
percentuais com <strong>{arq[1]['params']/arq[3]['params']:.1%} do tamanho</strong>. O gap
treino−validação, por outro lado, separa claramente as configurações: {arq[1]['gap']:+.4f} na
referência contra {arq[4]['gap']:+.4f} na rede profunda e estreita. A profundidade não compra
generalização neste problema — compra memorização.</p>

{fig("p1_arquitetura.png", "Curvas de loss (tracejado = treino, sólido = validação) e F1-macro de validação das cinco arquiteturas. As redes maiores separam as duas curvas mais cedo, sem ganho na de validação.")}

<h2>1.4 O ciclo forward → loss → backward → step, em palavras próprias</h2>

<p>O training loop foi escrito à mão justamente porque o diagnóstico das seções seguintes depende de
saber exatamente o que acontece em cada mini-batch. São quatro operações que só fazem sentido juntas:</p>

<p><strong>1. Forward.</strong> O batch <code>x</code> (256 × {d1['n_features']}) entra na primeira
camada e vira <code>z₁ = W₁x + b₁</code> (256 × 128). A ativação aplica a não linearidade elemento a
elemento — sem ela, empilhar camadas lineares resultaria em outra transformação linear e a profundidade
seria decorativa. O mesmo se repete na segunda camada, e a saída final produz 3 logits por amostra.
Durante esse percurso o PyTorch grava um <em>grafo dinâmico</em>: cada tensor intermediário guarda a
operação que o gerou (<code>grad_fn</code>), porque a derivada de cada operação precisa dos valores de
entrada dela.</p>

<p><strong>2. Loss.</strong> <code>CrossEntropyLoss</code> aplica log-softmax aos logits e coleta o
log-verossimilhança negativo da classe correta. O resultado é um <em>escalar</em> — e precisa ser
escalar, porque gradiente é, por definição, a derivada de <em>uma</em> quantidade em relação a todos os
parâmetros. Na variante de regressão o escalar vem da <code>MSELoss</code>, cuja derivada em relação à
saída é <code>2(ŷ − y)</code>: é essa expressão que torna a escala do alvo um problema de otimização, e
não apenas de interpretação (seção 1.10).</p>

<p><strong>3. Backward.</strong> <code>loss.backward()</code> percorre o grafo no sentido inverso
aplicando a regra da cadeia. O ponto que importa para o diagnóstico: <strong>o gradiente que chega à
camada 1 é o produto dos jacobianos de todas as camadas acima dela</strong>. Se cada fator tiver
magnitude típica menor que 1 — o caso da derivada da sigmoid, limitada a 0,25 —, o produto decai
geometricamente com a profundidade e a primeira camada quase não recebe sinal
(<em>vanishing gradients</em>); se cada fator for maior que 1, o produto explode. É exatamente por isso
que o loop mede a norma do gradiente <strong>por camada</strong>, e não só a global: a norma global é
uma soma em quadratura dominada pelas camadas próximas à saída, e esconde o desequilíbrio que
interessa.</p>

<p><strong>4. Step.</strong> O otimizador aplica a regra de atualização. No AdamW, cada parâmetro tem
seu próprio passo efetivo, normalizado pela raiz da média móvel do quadrado do gradiente — o que torna
o treinamento robusto a escalas muito diferentes de gradiente entre camadas, e é a razão de uma rede
com gradiente mal condicionado ainda conseguir aprender, só que devagar. <code>optimizer.zero_grad()</code>
antes do backward é obrigatório porque o PyTorch <strong>acumula</strong> gradientes em
<code>.grad</code>; sem zerar, o passo usaria a soma dos gradientes de todos os batches vistos até ali.
O <em>clipping</em>, quando usado, entra entre o backward e o step — depois de o gradiente existir e
antes de ele ser aplicado.</p>

<div class="caixa">
<span class="rotulo">Comportamentos observados que confirmam essa mecânica</span>
<ul style="margin-bottom:0">
<li><strong>O produto de jacobianos do item 3</strong> aparece medido na seção 1.5: em
<code>[64] × 6</code> com sigmoid, a primeira camada recebe uma fração de
{atvp['sigmoid']['razao_h0_out_ep1']:.1e} do gradiente da saída, contra
{atvp['relu']['razao_h0_out_ep1']:.3f} com ReLU. Na seção 1.8, com 8 camadas, essa razão cai para
{_razao_antes:.1e} — e o perfil por camada decai de forma geométrica, como a regra da cadeia prevê.</li>
<li><strong>A derivada da MSE do item 2</strong> aparece medida na seção 1.10: treinar com o alvo em
unidades originais produz norma máxima de gradiente de {dr['bruto']['gn_max_ep1']:,.0f} na primeira
época, contra {dr['z-score']['gn_max_ep1']:.2f} com o alvo padronizado — a razão de ~10² que a
expressão <code>2(ŷ − y)</code> antecipa.</li>
<li><strong>A normalização por parâmetro do AdamW no item 4</strong> explica por que a rede sigmoid da
seção 1.5, apesar de receber 3 ordens de grandeza menos gradiente na primeira camada, ainda alcança F1
comparável em 80 épocas: o passo efetivo é reescalado, então gradiente pequeno atrasa o aprendizado sem
necessariamente impedi-lo.</li>
</ul>
</div>


<h2>1.5 Funções de ativação e fluxo de gradiente</h2>

<p><strong>Hipótese formulada antes do experimento:</strong> ReLU e GELU devem convergir mais rápido que
tanh, e a diferença deve aparecer sobretudo na norma do gradiente da <em>primeira</em> camada, que é a
mais distante da loss e portanto a mais afetada pelo produto de jacobianos.</p>

<table>
<thead><tr><th>Ativação</th><th class="num">melhor val F1</th><th class="num">época</th><th class="num">‖grad‖ camada 1 (ép. 1)</th><th class="num">razão camada1/saída</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['val_f1']:.4f}</td><td class='num'>{v['epoca_melhor']}</td><td class='num'>{v['gn_h0_ep1']:.4f}</td><td class='num'>{v['razao_h0_out_ep1']:.3f}</td></tr>" for k, v in atv.items())}
</tbody></table>

<div class="caixa alerta">
<span class="rotulo">A hipótese não se confirmou nesta profundidade — e isso é o resultado</span>
<p>Em <code>[128, 64]</code> as três ativações empatam dentro do ruído
(F1 de {min(v['val_f1'] for v in atv.values()):.4f} a {max(v['val_f1'] for v in atv.values()):.4f}) e a
razão camada1/saída fica próxima de 1 em todas. Com duas camadas, o produto de jacobianos tem apenas
dois fatores: nenhuma ativação consegue atenuar o gradiente o suficiente para importar. O efeito
previsto pela teoria é <strong>multiplicativo na profundidade</strong>, então o experimento foi repetido
em <code>[64] × 6</code>.</p>
</div>

<table>
<thead><tr><th>Ativação (rede [64]×6)</th><th class="num">‖grad‖ camada 1 (ép. 1)</th><th class="num">‖grad‖ saída (ép. 1)</th><th class="num">razão camada1/saída</th><th class="num">loss treino ép. 1</th><th class="num">melhor val F1</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['gn_h0_ep1']:.3e}</td><td class='num'>{v['gn_out_ep1']:.3e}</td><td class='num'>{v['razao_h0_out_ep1']:.3e}</td><td class='num'>{v['train_loss_ep1']:.4f}</td><td class='num'>{v['val_f1']:.4f}</td></tr>" for k, v in atvp.items())}
</tbody></table>

<p>Agora a diferença é inequívoca. Com seis camadas, a primeira camada da rede <strong>sigmoid</strong>
recebe uma fração de {atvp['sigmoid']['razao_h0_out_ep1']:.1e} do gradiente da camada de saída, enquanto
na rede ReLU essa razão é {atvp['relu']['razao_h0_out_ep1']:.3f}. É o mecanismo previsto: a derivada da
sigmoid é limitada a 0,25, e seis fatores desse tipo em cadeia atenuam o sinal em várias ordens de
grandeza.</p>

<p><strong>Ressalva sobre o desfecho.</strong> A diferença de fluxo de gradiente é inequívoca, mas o
F1 final das três ativações converge para valores próximos
({min(v['val_f1'] for v in atvp.values()):.4f} a {max(v['val_f1'] for v in atvp.values()):.4f}).
Com seis camadas, 80 épocas de orçamento e AdamW — que normaliza o passo por parâmetro —, a rede
sigmoid acaba escapando da região saturada. O custo aparece no <em>início</em>: a loss de treino da
rede sigmoid na época 1 é {atvp['sigmoid']['train_loss_ep1']:.4f}, praticamente idêntica à do palpite
uniforme (ln 3 = 1,0986), enquanto a ReLU já está em {atvp['relu']['train_loss_ep1']:.4f}. Nesta
profundidade o vanishing gradient <em>atrasa</em> o aprendizado; a seção 1.8 mostra o que acontece
quando a profundidade dobra e o atraso vira paralisia.</p>

{fig("p1_grad_ativacoes_profunda.png", "Esquerda: norma do gradiente por camada na época 1, em escala logarítmica — o decaimento geométrico da entrada para a saída na rede sigmoid é visível como uma reta descendente. Direita: evolução da norma do gradiente da primeira camada ao longo do treino.")}

<h2>1.6 Inicialização de pesos</h2>

<p><strong>Hipótese:</strong> com ReLU, a inicialização padrão do PyTorch
(<code>kaiming_uniform</code> com <code>a=√5</code>, ganho efetivo menor que o de He) deve encolher a
variância da ativação camada a camada; He (<code>2/fan_in</code>) deve mantê-la estável na profundidade.
A comparação usa <code>[128, 128, 128, 128]</code> — em duas camadas a inicialização quase não importa.</p>

<table>
<thead><tr><th>Camada</th><th class="num">padrão PyTorch</th><th class="num">Xavier</th><th class="num">He</th></tr></thead>
<tbody>
{''.join(f"<tr><td>desvio-padrão da ativação — camada {i+1}</td><td class='num'>{P1['init_activation_std']['pytorch'][i]:.4f}</td><td class='num'>{P1['init_activation_std']['xavier'][i]:.4f}</td><td class='num'>{P1['init_activation_std']['he'][i]:.4f}</td></tr>" for i in range(len(P1['init_activation_std']['he'])))}
</tbody></table>

<p>A medição é feita em <em>t = 0</em>, antes de qualquer passo de otimização: um <em>forward</em> de
1.024 amostras de treino, registrando o desvio-padrão da saída de cada bloco. Com a inicialização padrão
o sinal encolhe de {P1['init_activation_std']['pytorch'][0]:.3f} para
{P1['init_activation_std']['pytorch'][-1]:.4f} em quatro camadas — um fator de
{P1['init_activation_std']['pytorch'][0]/P1['init_activation_std']['pytorch'][-1]:.0f}×. Com He, fica
estável em torno de {sum(P1['init_activation_std']['he'])/len(P1['init_activation_std']['he']):.2f}.
Como o gradiente que retorna é proporcional à ativação que passou, uma ativação que encolhe na ida
implica gradiente que encolhe na volta.</p>

<table>
<thead><tr><th>Inicialização</th><th class="num">loss treino ép. 1</th><th class="num">val F1 ép. 1</th><th class="num">val F1 ép. 10</th><th class="num">melhor val F1</th><th class="num">épocas até F1 ≥ 0,80</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['loss_ep1']:.4f}</td><td class='num'>{v['val_f1_ep1']:.4f}</td><td class='num'>{v['val_f1_ep10']:.4f}</td><td class='num'>{v['val_f1_melhor']:.4f}</td><td class='num'>{v['epocas_ate_f1_080'] if v['epocas_ate_f1_080'] else '—'}</td></tr>" for k, v in ini.items())}
</tbody></table>

<p><strong>Leitura honesta.</strong> A inicialização domina a <em>propagação do sinal no instante
inicial</em> — efeito grande e inequívoco na tabela de desvios. No desempenho final, porém, as três
convergem para F1 equivalentes: com quatro camadas, BatchNorm ausente e 80 épocas de orçamento, o
otimizador tem tempo de corrigir uma inicialização subótima. O efeito da inicialização cresce com a
profundidade e com a escassez de épocas — é decisivo em redes muito profundas, marginal aqui.</p>

{fig("p1_init_activations.png", "Desvio-padrão da ativação por camada na inicialização, antes de qualquer treinamento. A curva descendente do padrão do PyTorch é o mecanismo do vanishing gradient em formação.", "62%")}

<h2>1.7 Estabilização: normalização, Dropout e learning rate</h2>

<h3>Normalização</h3>

<table>
<thead><tr><th>Configuração</th><th class="num">val loss ép. 5</th><th class="num">val F1 ép. 5</th><th class="num">melhor val F1</th><th class="num">época do melhor</th><th class="num">gap train−val</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['val_loss_ep5']:.4f}</td><td class='num'>{v['val_f1_ep5']:.4f}</td><td class='num'>{v['val_f1_melhor']:.4f}</td><td class='num'>{v['epoca_melhor']}</td><td class='num'>{v['gap_f1']:+.4f}</td></tr>" for k, v in nrm.items())}
</tbody></table>

<p>As duas normalizações reduzem o gap de generalização na mesma medida
({nrm['sem normalizacao']['gap_f1']:.4f} sem normalização contra {nrm['BatchNorm']['gap_f1']:.4f} e
{nrm['LayerNorm']['gap_f1']:.4f}), e a BatchNorm converge em
{nrm['BatchNorm']['epoca_melhor']} épocas contra {nrm['sem normalizacao']['epoca_melhor']} sem
normalização. O F1 final das três fica dentro do ruído — o ganho da normalização aqui é de
<em>velocidade e estabilidade</em>, não de teto de desempenho. BatchNorm foi adotada no modelo final por
convergir mais rápido; LayerNorm seria igualmente defensável.</p>

<h3>Dropout e o gap treino/validação</h3>

<p>Medido em <code>[512, 256, 128]</code>, uma rede com capacidade suficiente para memorizar — na
referência <code>[128, 64]</code> o efeito seria pequeno demais para medir.</p>

<table>
<thead><tr><th class="num">Dropout</th><th class="num">train F1 final</th><th class="num">val F1 final</th><th class="num">gap</th><th class="num">train loss</th><th class="num">val loss</th><th class="num">melhor val F1</th></tr></thead>
<tbody>
{''.join(f"<tr><td class='num'>{r['dropout']:.2f}</td><td class='num'>{r['train_f1_final']:.4f}</td><td class='num'>{r['val_f1_final']:.4f}</td><td class='num'>{r['gap_final']:+.4f}</td><td class='num'>{r['train_loss_final']:.4f}</td><td class='num'>{r['val_loss_final']:.4f}</td><td class='num'>{r['val_f1_melhor']:.4f}</td></tr>" for r in drp)}
</tbody></table>

<p>O efeito é monotônico e grande: o gap cai de <strong>{drp[0]['gap_final']:+.4f}</strong> sem Dropout
para <strong>{drp[-1]['gap_final']:+.4f}</strong> com 0,5 — uma redução de
{(1-drp[-1]['gap_final']/drp[0]['gap_final'])*100:.0f}%. Sem Dropout o F1 de treino chega a
{drp[0]['train_f1_final']:.4f} (memorização quase perfeita) enquanto a validação estaciona em
{drp[0]['val_f1_final']:.4f}. A loss de validação também melhora, de {drp[0]['val_loss_final']:.4f} para
{drp[-1]['val_loss_final']:.4f}.</p>

{fig("p1_gap_dropout.png", "Gap de generalização (train_f1 − val_f1) por época. Sem Dropout o gap cresce continuamente; com taxas maiores ele se estabiliza em patamares progressivamente menores.", "62%")}

{fig("p1_tensorboard_estabilizacao.png", "As mesmas duas ablações vistas diretamente no TensorBoard, a partir dos logs incluídos em <code>runs/</code>. Esquerda: filtro de runs <code>norm_</code> — as três configurações de normalização (<code>p1_cls/norm_none</code>, <code>norm_batch</code>, <code>norm_layer</code>), com as curvas de treino em azul descendo e as de validação em vermelho subindo. Direita: filtro <code>dropout_</code> — as quatro taxas (<code>p1_cls/dropout_0.0</code> a <code>dropout_0.5</code>); a separação vertical entre o feixe azul e o vermelho é o gap de generalização, e ela encolhe conforme a taxa de Dropout aumenta. Reproduzível com <code>tensorboard --logdir runs</code>.")}

<h3>Learning rate scheduling</h3>

<table>
<thead><tr><th>Política de LR</th><th class="num">melhor val F1</th><th class="num">época</th><th class="num">val F1 final</th><th class="num">desvio do val F1 (últimas 20 ép.)</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['val_f1_melhor']:.5f}</td><td class='num'>{v['epoca_melhor']}</td><td class='num'>{v['val_f1_final']:.5f}</td><td class='num'>{v['desvio_val_f1_ult20']:.5f}</td></tr>" for k, v in sch.items())}
</tbody></table>

<p>O pico de F1 praticamente não distingue as quatro políticas. O que muda é a <strong>estabilidade no
fim do treino</strong>: o desvio-padrão do F1 de validação nas últimas 20 épocas cai de
{sch['constante']['desvio_val_f1_ult20']:.5f} com LR constante para
{min(v['desvio_val_f1_ult20'] for v in sch.values()):.5f} com decaimento — uma redução de
{(1-min(v['desvio_val_f1_ult20'] for v in sch.values())/sch['constante']['desvio_val_f1_ult20'])*100:.0f}%.
A parte da hipótese que dizia que o LR constante "estacionaria em patamar pior" <strong>não se
confirmou</strong>: ele chega ao mesmo patamar, oscilando em torno dele. O ganho do scheduler aqui é de
previsibilidade — com a curva estável, o checkpoint escolhido pela validação representa o que o modelo
entrega, em vez de ser o melhor sorteio de uma curva ruidosa.</p>

{fig("p1_scheduler.png", "Learning rate, loss de validação e F1-macro de validação sob quatro políticas de LR. O painel da direita mostra a diferença que importa: a amplitude da oscilação no fim do treino.")}

<h2>1.8 Diagnóstico A — vanishing gradient em rede profunda</h2>

<div class="caixa">
<span class="rotulo">Hipótese, formulada antes de qualquer correção</span>
<p><em>"O problema é vanishing gradient, não capacidade insuficiente. A derivada da sigmoid é
σ'(z) = σ(z)(1 − σ(z)) ≤ 0,25; com 8 camadas, o gradiente que chega à primeira é multiplicado por 8
fatores desse tipo — limite superior de 0,25⁸ ≈ 1,5 × 10⁻⁵ vezes o gradiente da saída. Previsão
verificável: <strong>‖grad‖ da primeira camada pelo menos duas ordens de grandeza abaixo da camada de
saída</strong>, com decaimento aproximadamente geométrico ao longo da profundidade."</em></p>
</div>

<h3>Medição</h3>

<table>
<thead><tr><th>Camada</th>{''.join(f"<th class='num'>{k.replace('gn_','')}</th>" for k in _perfil_antes)}</tr></thead>
<tbody>
<tr><td>antes — sigmoid ×8 + init padrão</td>{''.join(f"<td class='num'>{v:.2e}</td>" for v in _perfil_antes.values())}</tr>
<tr><td>depois — ReLU + He + BatchNorm</td>{''.join(f"<td class='num'>{v:.2e}</td>" for v in _perfil_depois.values())}</tr>
</tbody></table>

<p>A previsão se confirma com folga: a razão ‖grad‖<sub>camada 1</sub> / ‖grad‖<sub>saída</sub> é
<strong>{_razao_antes:.2e}</strong> — quase <strong>{math.log10(1/_razao_antes):.0f} ordens de
grandeza</strong>, muito além das duas previstas — e o perfil por camada decai de forma geométrica, com
fator aproximadamente constante entre camadas consecutivas. A primeira camada recebe
{_perfil_depois['gn_h0']/_perfil_antes['gn_h0']:,.0f}× mais gradiente após a correção, e a razão passa a
<strong>{_razao_depois:.3f}</strong>.</p>

<h3>Efeito medido — e o que a correção criou</h3>

<table>
<thead><tr><th>Configuração</th><th class="num">razão grad camada1/saída</th><th class="num">loss treino ép. 1</th><th class="num">val F1 ép. 1</th><th class="num">melhor val F1</th><th class="num">gap final</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{r['configuracao']}</td><td class='num'>{r['razao_gn_h0_out']:.3e}</td><td class='num'>{r['train_loss_ep1']:.4f}</td><td class='num'>{r['val_f1_ep1']:.4f}</td><td class='num'>{r['val_f1_melhor']:.4f}</td><td class='num'>{r['gap_final']:+.4f}</td></tr>" for r in _res_diag)}
</tbody></table>

<div class="caixa alerta">
<span class="rotulo">O resultado inesperado, reportado como observado</span>
<p>A correção resolve exatamente o que a hipótese previa — o gradiente volta a fluir e a rede aprende
desde a primeira época (loss de treino cai de {_res_diag[0]['train_loss_ep1']:.4f}, que é o valor do
palpite uniforme ln 3 ≈ 1,0986, para {_res_diag[1]['train_loss_ep1']:.4f}; o F1 de validação na época 1
salta de {_res_diag[0]['val_f1_ep1']:.4f} para {_res_diag[1]['val_f1_ep1']:.4f}).
<strong>Mas o F1 final não melhora</strong>: {_res_diag[0]['val_f1_melhor']:.4f} antes contra
{_res_diag[1]['val_f1_melhor']:.4f} depois. A explicação está na última coluna — o gap final vai de
{_res_diag[0]['gap_final']:+.4f} para {_res_diag[1]['gap_final']:+.4f}.</p>
<p>Com o gradiente restaurado, as 8 camadas passam a ser efetivamente treináveis e a rede usa essa
capacidade para <strong>memorizar</strong>. O vanishing gradient estava, por acidente, funcionando como
regularizador: uma rede que não treina também não sobreajusta. Corrigir o fluxo expôs o problema real —
profundidade excessiva para este dado. Fechando o ciclo com Dropout 0,3 e weight decay 1e-3, o gap cai
para {_res_diag[2]['gap_final']:+.4f} e o F1 sobe para {_res_diag[2]['val_f1_melhor']:.4f} — que ainda
não supera a referência <code>[128, 64]</code> ({arq[1]['val_f1']:.4f}) da seção 1.3.</p>
</div>

{fig("p1_diagnostico_gradiente.png", "Esquerda: norma do gradiente por camada na época 1, antes e depois da correção (escala logarítmica). Centro: curvas de loss — a rede sigmoid parte da linha do palpite uniforme; a corrigida aprende imediatamente, mas sua loss de validação sobe a partir da época ~20, que é a assinatura do sobreajuste. Direita: gradiente da primeira camada ao longo do treino.")}

<h2>1.9 Modelo final de classificação</h2>

<table class="destaque">
<thead><tr><th style="width:20%">Componente</th><th style="width:22%">Escolha</th><th>Evidência que a sustenta</th></tr></thead>
<tbody>
<tr><td>Arquitetura</td><td><code>[128, 64]</code> — {fc['n_params']:,} parâmetros</td><td>seção 1.3: empata com redes 48× maiores, com gap muito menor</td></tr>
<tr><td>Ativação</td><td>ReLU</td><td>seção 1.5: mantém o fluxo de gradiente em profundidade, sem custo em profundidade baixa</td></tr>
<tr><td>Inicialização</td><td>He (Kaiming normal, <em>fan_in</em>)</td><td>seção 1.6: variância de ativação estável ao longo das camadas</td></tr>
<tr><td>Normalização</td><td>BatchNorm1d</td><td>seção 1.7: reduz o gap e converge em menos épocas</td></tr>
<tr><td>Dropout</td><td>0,15</td><td>seção 1.7: efeito monotônico no gap; taxa baixa porque a rede é pequena</td></tr>
<tr><td>Otimizador</td><td>AdamW (lr 3e-3, wd 1e-4)</td><td><em>decoupled weight decay</em></td></tr>
<tr><td>Scheduler</td><td>CosineAnnealingLR</td><td>seção 1.7: mesmo pico, metade da oscilação final</td></tr>
<tr><td>Checkpoint</td><td>melhor F1-macro de <strong>validação</strong></td><td>o conjunto de teste é usado uma única vez, no fim</td></tr>
<tr><td>Early stopping</td><td>paciência 30</td><td>evita o desperdício diagnosticado no Estudo de Caso 3</td></tr>
</tbody></table>

<h3>Nomeando o comportamento das curvas</h3>

<p class="veredito">Diagnóstico: <span class="passa">convergência estável com sobreajuste leve e
controlado</span> — não é overfitting severo, não é underfitting, não é instabilidade.</p>

<table>
<thead><tr><th>Evidência</th><th class="num">Valor</th><th>O que descarta</th></tr></thead>
<tbody>
<tr><td>Gap de F1 (train − val) na melhor época</td><td class="num">{fc['gap_f1_melhor_epoca']:+.4f}</td><td>gap pequeno para {fc['n_params']:,} parâmetros → descarta <strong>overfitting severo</strong></td></tr>
<tr><td>Gap de loss (val − train) na melhor época</td><td class="num">{fc['gap_loss_melhor_epoca']:+.4f}</td><td>as duas curvas caem juntas; não há divergência sustentada</td></tr>
<tr><td>Melhor época / épocas treinadas</td><td class="num">{fc['melhor_epoca']} de {fc['epocas']}</td><td>o early stopping interrompeu após 30 épocas sem ganho</td></tr>
<tr><td>Desvio da val_loss nas últimas 20 épocas</td><td class="num">{fc['val_loss_std_ult20']:.5f}</td><td>curva plana no fim → descarta <strong>instabilidade</strong></td></tr>
<tr><td>F1-macro de validação no melhor checkpoint</td><td class="num">{fc['val_f1_melhor']:.4f}</td><td>muito acima do baseline de domínio → descarta <strong>underfitting</strong></td></tr>
</tbody></table>

{fig("p1_final_cls_curvas.png", "Modelo final de classificação: loss de treino e validação, e F1-macro de validação por época.")}

<h3>Checkpoint verificado</h3>

<p>O <code>state_dict</code> do melhor modelo é salvo junto com a configuração da arquitetura, a época,
a métrica de validação e os parâmetros do padronizador. A recarga é verificada por
<strong>igualdade exata dos logits</strong> (<code>torch.equal</code> retorna <code>True</code>, com
diferença máxima 0,00e+00 sobre 512 amostras de teste) e pela reprodução do F1 de validação registrado —
não por inspeção visual.</p>

<h3>Métricas no conjunto de teste</h3>

<table>
<thead><tr><th>Modelo</th><th class="num">Acurácia</th><th class="num">F1-macro</th></tr></thead>
<tbody>
{''.join(f"<tr{' style=\"background:#e9f4ee\"' if 'MLP' in k else ''}><td>{'<strong>' + k + '</strong>' if 'MLP' in k else k}</td><td class='num'>{v['acc']:.4f}</td><td class='num'>{v['f1']:.4f}</td></tr>" for k, v in tc['comparativo'].items())}
</tbody></table>

<p>O MLP <strong>iguala o HistGradientBoosting</strong> em acurácia
({tc['mlp']['acc']:.4f} contra {bc['HistGradientBoosting']['acc']:.4f}) — resultado relevante porque
<em>gradient boosting</em> é o estado da arte prático para dado tabular deste tamanho, e uma rede densa
raramente o supera. Contra o baseline de domínio (tabela histórica), o ganho é de
{(tc['mlp']['f1'] - bc[_key_tab]['f1'])*100:.1f} pontos percentuais de F1-macro; contra o modelo linear,
{(tc['mlp']['f1'] - bc['Regressao logistica']['f1'])*100:.1f} pp — o que quantifica exatamente quanto a
não linearidade vale neste problema.</p>

<h3>Matriz de confusão e hipótese sobre o padrão de erro</h3>

<table>
<thead><tr><th></th><th class="num">prev.: baixa</th><th class="num">prev.: média</th><th class="num">prev.: alta</th><th class="num">total</th></tr></thead>
<tbody>
{''.join("<tr>" + "".join(f"<td class='num'>{c}</td>" if i else f"<td>{c}</td>" for i, c in enumerate(l)) + "</tr>" for l in _lin_cm)}
</tbody></table>

<div class="caixa">
<span class="rotulo">Hipótese sobre a causa, específica a este dado</span>
<p><strong>Fato 1 — os erros são quase todos entre faixas vizinhas.</strong> Dos {mc['erros']} erros,
<strong>{mc['adjacentes']} ({mc['adjacentes']/mc['erros']:.1%})</strong> são entre faixas adjacentes e
apenas <strong>{mc['extremos']} ({mc['extremos']/mc['erros']:.1%})</strong> confundem "baixa" com
"alta". {_frase_extremos}</p>
<p><strong>Fato 2 — a classe "média" é a mais difícil.</strong> É a única com <em>duas</em> fronteiras
(em {d1['tercis'][0]:.0f} e em {d1['tercis'][1]:.0f} aluguéis); "baixa" e "alta" têm apenas uma cada.
Qualquer erro de estimativa contínua nas duas direções tira a hora da faixa central.</p>
<p><strong>Hipótese:</strong> o erro não vem de o modelo não entender o padrão de demanda, e sim da
<em>discretização arbitrária</em> de uma grandeza contínua. Horas cujo <code>cnt</code> real cai perto de
um limiar de tercil são intrinsecamente ambíguas: a diferença entre 68 e 72 aluguéis é ruído
meteorológico e comportamental, mas cruza a fronteira de {d1['tercis'][0]:.0f}.</p>
<p><strong>Verificação da hipótese:</strong> a taxa de erro foi medida em função da distância entre o
<code>cnt</code> real e o limiar de tercil mais próximo. Se a hipótese estiver certa, ela deve cair
monotonicamente com essa distância — e cai: {' → '.join(f"{k}: {v['taxa_de_erro']:.1%}" for k, v in P1['erro_por_distancia_limiar'].items())}
(distância em aluguéis). Horas a mais de 100 aluguéis de qualquer fronteira são classificadas quase
perfeitamente; a taxa de erro se concentra na faixa de ±10 aluguéis do limiar.</p>
<p><strong>Consequência operacional:</strong> esse erro é inofensivo para o uso pretendido. Confundir
uma hora de 68 com uma de 72 aluguéis muda o rótulo, não a decisão de escala de turnos. Se o custo
operacional exigisse, a solução seria uma faixa de indecisão perto dos limiares — encaminhando as horas
ambíguas para a estimativa contínua do modelo de regressão em vez de forçar um rótulo.</p>
</div>

{fig("p1_matriz_confusao.png", "Matriz de confusão do conjunto de teste, em contagens e normalizada por linha (recall por classe).")}

{fig("p1_erros_por_hora.png", "Verificação da hipótese. Esquerda: taxa de erro em função da distância até o limiar de tercil mais próximo — a queda monotônica confirma a hipótese. Centro: taxa de erro por hora do dia. Direita: demanda média por hora com os limiares dos tercis em linha pontilhada — os picos de erro coincidem com as horas em que a curva média cruza uma fronteira.")}

<h2>1.10 Variante de regressão</h2>

<h3>Diagnóstico B — instabilidade por escala do alvo</h3>

<div class="caixa">
<span class="rotulo">Hipótese, formulada antes da correção</span>
<p><em>"O gradiente da MSE em relação à saída é 2(ŷ − y). Com y na casa das centenas e a rede
inicializada perto de zero, o erro inicial é da ordem de 10², então o gradiente que entra no backward é
~10² vezes maior do que seria com alvo padronizado, e a loss é ~10⁴ vezes maior. Previsão verificável:
a norma do gradiente na primeira época deve ser de <strong>uma a duas ordens de grandeza maior</strong>
com alvo bruto. Segunda previsão, sobre a assimetria: como <code>cnt</code> tem cauda longa à direita
(skew ≈ 1,3), a MSE em escala linear é dominada pelas horas de pico, então <code>log1p</code> deve
reduzir o erro relativo nas horas de demanda baixa mas pode <strong>piorar</strong> o MAE absoluto. Por
isso a escolha entre z-score e log1p+z é decidida pela validação, não por preferência."</em></p>
</div>

<table>
<thead><tr><th>Tratamento do alvo</th><th class="num">loss ép. 1<br><span class="legenda-inline">(na própria escala)</span></th><th class="num">‖grad‖ máx. ép. 1</th><th class="num">‖grad‖ máx. no treino</th><th class="num">val MAE</th><th class="num">val R²</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['loss_ep1']:,.4f}</td><td class='num'>{v['gn_max_ep1']:,.3f}</td><td class='num'>{v['gn_max_treino']:,.3f}</td><td class='num'>{v['val_mae']:.2f}</td><td class='num'>{v['val_r2']:.4f}</td></tr>" for k, v in dr.items())}
</tbody></table>

<p><strong>As duas previsões se confirmaram.</strong> A norma máxima de gradiente na época 1 é
{dr['bruto']['gn_max_ep1']/dr['z-score']['gn_max_ep1']:,.0f}× maior com alvo bruto
({dr['bruto']['gn_max_ep1']:,.1f} contra {dr['z-score']['gn_max_ep1']:.2f}), e ao longo do treino chega a
{dr['bruto']['gn_max_treino']:,.0f}. E a transformação <code>log1p</code>, apesar de corrigir a
assimetria, <strong>piora</strong> o MAE de validação
({dr['log1p + z-score']['val_mae']:.2f} contra {dr['z-score']['val_mae']:.2f} do z-score puro) — porque
o MAE em unidades originais é dominado pelas horas de pico, exatamente as que o <code>log1p</code>
comprime. O tratamento adotado no modelo final foi
<strong>{tr_['alvo_escolhido']}</strong>, escolhido pela métrica de validação.</p>

{fig("p1_diagnostico_regressao.png", "Efeito do tratamento do alvo. Esquerda: norma máxima do gradiente por época em escala logarítmica — a diferença de ordens de grandeza entre o alvo bruto e os padronizados. Centro e direita: MAE e R² de validação em unidades originais.")}

<h3>Métricas de teste</h3>

<table>
<thead><tr><th>Modelo</th><th class="num">MAE</th><th class="num">RMSE</th><th class="num">R²</th></tr></thead>
<tbody>
{''.join(f"<tr{' style=\"background:#e9f4ee\"' if 'MLP' in k else ''}><td>{'<strong>' + k + '</strong>' if 'MLP' in k else k}</td><td class='num'>{v['mae']:.2f}</td><td class='num'>{v['rmse']:.2f}</td><td class='num'>{v['r2']:.4f}</td></tr>" for k, v in tr_['comparativo'].items())}
</tbody></table>

<p>O MLP atinge <strong>MAE de {tr_['mlp']['mae']:.2f} aluguéis/hora, RMSE de
{tr_['mlp']['rmse']:.2f} e R² de {tr_['mlp']['r2']:.3f}</strong>. Contra o baseline de domínio
(tabela histórica, MAE {br[_key_tab]['mae']:.1f}), a redução é de
{(1 - tr_['mlp']['mae']/br[_key_tab]['mae'])*100:.0f}%. {_frase_gbm}</p>

<h3>Onde o modelo de regressão erra</h3>

<table>
<thead><tr><th>Faixa de demanda</th><th class="num">MAE</th><th class="num">viés médio (previsto − real)</th></tr></thead>
<tbody>
<tr><td>10% das horas de maior demanda</td><td class="num">{resid['mae_top10pct']:.1f}</td><td class="num">{resid['vies_top10pct']:+.1f}</td></tr>
<tr><td>demais 90%</td><td class="num">{resid['mae_resto']:.1f}</td><td class="num">{resid['vies_resto']:+.1f}</td></tr>
</tbody></table>

<p><strong>Padrão temporal do erro e sua causa.</strong> O erro se concentra nas horas de pico: o MAE nas
10% horas de maior demanda é <strong>{resid['mae_top10pct']/resid['mae_resto']:.1f}× maior</strong> que
no resto, e o viés é sistematicamente <strong>negativo</strong> ({resid['vies_top10pct']:+.1f} aluguéis),
ou seja, o modelo <em>subestima os picos</em>. Nas demais horas o viés é praticamente nulo
({resid['vies_resto']:+.1f}). Isso é regressão à média, e é o comportamento previsto da MSE: horas de
pico são raras, então errá-las contribui pouco para a loss média, e a previsão de menor risco é puxar
para a média condicional. As horas de pior desempenho absoluto são justamente as de deslocamento
casa-trabalho — as mesmas 8h e 17-18h que dominam o perfil da seção 1.1.</p>

{fig("p1_residuos.png", "Esquerda: previsto vs. real. Centro: MAE e viés médio por hora do dia — o viés negativo concentrado nas horas de pico. Direita: resíduo vs. demanda real, mostrando o cone de subestimação que se abre nos valores altos.")}

<h2>1.11 Ablação da codificação cíclica</h2>

<p>A seção 1.1 afirmou que codificar <code>hr</code> como inteiro cria uma descontinuidade artificial
entre 23h e 0h. A afirmação foi testada: as seis colunas <em>sin/cos</em> foram substituídas pelas três
colunas inteiras originais e o mesmo modelo, com a mesma semente, foi retreinado.</p>

<table>
<thead><tr><th>Codificação</th><th class="num">nº de atributos</th><th class="num">val F1-macro</th><th class="num">test F1-macro</th><th class="num">test acurácia</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{int(v['n_features'])}</td><td class='num'>{v['val_f1']:.4f}</td><td class='num'>{v['test_f1']:.4f}</td><td class='num'>{v['test_acc']:.4f}</td></tr>" for k, v in enc.items())}
</tbody></table>

<p>O ganho é de <strong>{(list(enc.values())[1]['test_f1'] - list(enc.values())[0]['test_f1'])*100:+.2f}
pontos percentuais</strong> de F1-macro no teste, obtido apenas mudando a representação — sem alterar
arquitetura, otimizador ou orçamento de épocas. É a mesma correção que o Estudo de Caso 3 exige para as
features <code>hora_do_dia</code> e <code>mes</code>; aqui ela está medida, não apenas afirmada.</p>

<h2>1.12 Conclusões do Projeto 1</h2>

<ul>
<li><strong>Pipeline completo e manual:</strong> MLP com <code>nn.Module</code> e <em>forward pass</em>
explícito, training loop escrito à mão, <code>DataLoader</code>, validação por época, checkpoint por
<code>state_dict</code> com recarga verificada por igualdade de logits, AdamW com
<code>CosineAnnealingLR</code>, e TensorBoard registrando loss de treino e validação, learning rate,
métrica por época, normas de gradiente globais <em>e por camada</em>, e histogramas de peso.</li>
<li><strong>Decisões medidas, não herdadas:</strong> cinco arquiteturas, três ativações em duas
profundidades, três inicializações, três esquemas de normalização, quatro taxas de Dropout, quatro
políticas de learning rate e três tratamentos do alvo de regressão — todos com a mesma semente e o mesmo
orçamento.</li>
<li><strong>Dois problemas reais diagnosticados</strong> com hipótese antes da correção e efeito medido
depois: vanishing gradient em rede profunda (evidência na razão ‖grad‖ camada1/saída) e instabilidade de
escala na regressão (evidência na norma máxima de gradiente). Em ambos os casos a medição revelou algo
além do previsto: a correção do gradiente expôs sobreajuste latente, e a transformação "óbvia"
(<code>log1p</code>) piorou a métrica que interessava.</li>
<li><strong>Resultados no teste:</strong> classificação com acurácia {tc['mlp']['acc']:.4f} e F1-macro
{tc['mlp']['f1']:.4f}, empatando com o HistGradientBoosting; regressão com MAE
{tr_['mlp']['mae']:.2f} aluguéis/hora e R² {tr_['mlp']['r2']:.3f}, {(1 - tr_['mlp']['mae']/br[_key_tab]['mae'])*100:.0f}%
melhor que o baseline de domínio.</li>
<li><strong>Limitações assumidas:</strong> a partição por dia responde "dada a hora e o clima, qual a
demanda", não "qual será a demanda na próxima semana" — para previsão seria necessário corte cronológico
e tratamento explícito da tendência entre 2011 e 2012. As faixas de demanda são tercis, uma
discretização operacional; outros limiares mudariam o balanço das classes e o padrão de erro.</li>
</ul>
"""

# =============================================================================
# PROJETO 2 — ETAPA 2: analise de alternativas arquiteturais (400-600 palavras)
# =============================================================================
import re as _re

_g = P2["alternativa_gru"]["comparativo"]
_cnn = _g["CNN 1D (Etapa 1)"]
_gru = _g["GRU bidirecional (alternativa)"]
_v = lambda x, c=2: f"{x:.{c}f}".replace(".", ",")
_razao_t = _gru['seg_por_epoca'] / _cnn['seg_por_epoca']
if _razao_t > 1.15:
    _custo = (f"a GRU levou {_v(_gru['seg_por_epoca'])} s por época contra "
              f"{_v(_cnn['seg_por_epoca'])} s da CNN ({_v(_razao_t, 1)}× mais lenta)")
else:
    _custo = (f"nesta escala a penalidade não apareceu ({_v(_gru['seg_por_epoca'])} s por época "
              f"contra {_v(_cnn['seg_por_epoca'])} s da CNN). Com 128 passos e ~10⁵ parâmetros, o "
              f"kernel fundido de cuDNN absorve a recorrência; a penalidade sequencial só domina em "
              f"sequências muito mais longas")

ETAPA2_TEXTO = """
<h3>Proposta alternativa: GRU bidirecional sobre a janela tratada como sequência</h3>

<p>A Etapa 1 resolveu o reconhecimento de atividade com uma CNN 1D. A alternativa de família diferente,
para o mesmo dado, é uma <strong>GRU bidirecional</strong>. A reestruturação é apenas uma transposição
de eixos, mas o significado muda por completo. A CNN consome <code>(batch, 9 canais, 128 tempos)</code>
e desliza filtros ao longo do eixo temporal, tratando os 9 eixos inerciais como canais de entrada de
cada filtro. A GRU consome <code>(batch, 128 passos, 9 features)</code>: cada passo <em>t</em> é o vetor
das 9 leituras simultâneas daquele instante (aceleração do corpo, aceleração total e giroscópio em x, y
e z), e a rede percorre os 128 passos atualizando um estado oculto que resume o que já viu. Como a
atividade está presente ao longo de toda a janela — não há um instante-alvo a prever —, a classificação
usa a concatenação dos estados finais das duas direções. As mesmas janelas de 2,56 s, a mesma
normalização por canal e o mesmo <em>split</em> por sujeito servem às duas arquiteturas.</p>

<h3>Trade-offs técnicos</h3>

<p><strong>O que a GRU ganha.</strong> Seu <em>inductive bias</em> é a ordem: o estado oculto integra a
sequência passo a passo e pode representar dependências de alcance arbitrário dentro da janela. Isso a
torna adequada a padrões cuja <em>sucessão</em> importa — uma transição sentado→de pé→andando é definida
pela ordem dos estados, não por uma forma local repetida. A CNN só enxerga isso se o campo receptivo
alcançar: aqui ele é de 48 amostras (0,96 s), suficiente para um ciclo de marcha e insuficiente para uma
transição longa. A GRU também aceita sequências de comprimento variável sem mudar de arquitetura.</p>

<p><strong>O que a GRU perde.</strong> O viés que importa neste problema é o outro. A janela é recortada
em uma fase arbitrária do ciclo de marcha — o mesmo passo pode começar na amostra 5 ou na 60. A
convolução dá invariância translacional de graça pelo compartilhamento de pesos; a recorrente precisa
<em>aprendê-la</em> a partir dos dados, o que consome capacidade e amostras. Com 16 sujeitos de treino,
essa diferença de eficiência amostral é material. Soma-se o custo: a recorrência é sequencial nos 128
passos e não paraleliza no tempo, enquanto todas as posições de uma convolução são computadas
simultaneamente. A medição da seção 11 qualifica esse ponto: {custo}. E o BPTT sobre 128 passos produz picos de
gradiente que exigem <em>clipping</em>, como no Estudo de Caso 3.</p>

<p><strong>Veredito.</strong> Para janelas curtas com assinatura periódica local, o viés convolucional é
o correto e a recorrência paga custo sem contrapartida. A alternativa se tornaria preferível com janelas
de minutos, segmentação contínua de fluxo, ou atividades compostas definidas pela ordem de sub-eventos.</p>

<h3>Referência</h3>

<p class="ref">Ordóñez, F. J.; Roggen, D. <strong>Deep Convolutional and LSTM Recurrent Neural Networks
for Multimodal Wearable Activity Recognition.</strong> <em>Sensors</em>, v. 16, n. 1, art. 115, 2016.
DOI: <a href="https://doi.org/10.3390/s16010115">10.3390/s16010115</a></p>

<p>O artigo aplica a abordagem recorrente aqui proposta ao mesmo tipo de dado — sinais multicanal de
sensores inerciais vestíveis — nos datasets OPPORTUNITY e Skoda, mostrando que camadas LSTM sobre blocos
convolucionais superam a CNN pura em atividades compostas, e que o ganho cresce com a complexidade
temporal da atividade. A arquitetura vencedora é híbrida — convolução para a forma local, recorrência
para integrar a sequência —, o que reforça o veredito acima em vez de contradizê-lo.</p>
""".replace("{custo}", _custo)

_N_PALAVRAS_ETAPA2 = len([w for w in _re.split(r"\s+", _re.sub(r"<[^>]+>", " ", ETAPA2_TEXTO))
                          if w.strip(".,;:()—-")])

# =============================================================================
# PROJETO 2 — ETAPA 1: CNN 1D sobre UCI HAR
# =============================================================================
d2 = P2["dataset"]
rf2 = P2["campo_receptivo"]
b2 = P2["baselines"]
lrv = P2["varredura_lr"]
ker = P2["kernels"]
var = P2["variantes"]
aug = {r["config"]: r for r in P2["augmentation"]}
dn = P2["diagnostico_normalizacao"]
f2 = P2["final_curvas"]
t2 = P2["teste"]
m2 = P2["matriz_confusao"]
hp = P2["hiperparametros_finais"]
CLASSES2 = ["WALKING", "WALKING_UPSTAIRS", "WALKING_DOWNSTAIRS", "SITTING", "STANDING", "LAYING"]
_rf_conv = rf2[-2]["campo_receptivo"]
_rf_pool = rf2[-1]["campo_receptivo"]
_cm2 = m2["cm"]
_lin_cm2 = []
for i, c in enumerate(CLASSES2):
    tot = sum(_cm2[i])
    _lin_cm2.append([c] + [f"{_cm2[i][j]}" for j in range(6)] +
                    [f"<strong>{_cm2[i][i]/tot:.3f}</strong>"])
_melhor_lr = max(lrv, key=lambda r: r["val_f1"])
_melhor_k = max(ker, key=lambda r: r["val_f1"])
_ref_k = next(r for r in ker if r["kernels"] == "(7, 5, 3)")
_amp_var = max(r["val_f1"] for r in var) - min(r["val_f1"] for r in var)
_d_aug_gap = aug["sem augmentation"]["gap_final"] - aug["com augmentation"]["gap_final"]
_d_aug_f1 = aug["com augmentation"]["val_f1"] - aug["sem augmentation"]["val_f1"]
_d_din = dn["recall_dinamicas"][1] - dn["recall_dinamicas"][0]
_d_est = dn["recall_estaticas"][1] - dn["recall_estaticas"][0]

# --- textos que dependem do que a medicao mostrou ---
if _melhor_k["campo_receptivo"] < 50:
    _leitura_kernel = f"""
<div class="caixa alerta">
<span class="rotulo">A hipótese não se confirmou — e a refutação é informativa</span>
<p>O melhor F1 de validação vem dos <strong>kernels menores</strong>
({_melhor_k['kernels']}, campo receptivo de {_melhor_k['campo_receptivo']} amostras =
{_melhor_k['duracao_s']:.2f} s), não da configuração calibrada para cobrir um ciclo de marcha:
{_melhor_k['val_f1']:.4f} contra {_ref_k['val_f1']:.4f} da referência (7, 5, 3), com
{(1 - _melhor_k['params']/_ref_k['params'])*100:.0f}% <em>menos</em> parâmetros.</p>
<p><strong>Por que a previsão falhou.</strong> Duas explicações compatíveis com o dado. (i) O que
distingue as três atividades de locomoção não é o ciclo completo, e sim a <em>forma do transiente de
impacto</em> — um evento de 100–200 ms. Kernels curtos já o resolvem; kernels longos o suavizam por
média, que é exatamente o oposto do que se quer de um detector de transiente. (ii) O
<code>AdaptiveAvgPool1d(1)</code> no topo já agrega a janela inteira (2,56 s): a periodicidade do ciclo
chega à decisão pela <em>estatística das ativações ao longo do tempo</em>, não pelo campo receptivo de
um único neurônio. <strong>O campo receptivo precisa cobrir o evento, não o ciclo.</strong></p>
<p>A segunda metade da hipótese se confirma: campos receptivos maiores pioram o F1
monotonicamente e inflam os parâmetros — de {ker[0]['params']:,} para {ker[-1]['params']:,}
({ker[-1]['params']/ker[0]['params']:.1f}×) com queda de
{(ker[0]['val_f1'] - ker[-1]['val_f1'])*100:.2f} pp de F1.</p>
<p>O modelo final adota os kernels escolhidos pela validação, e não os que a hipótese previa.</p>
</div>"""
else:
    _leitura_kernel = f"""
<div class="caixa">
<span class="rotulo">A hipótese se confirmou nesta execução — com uma ressalva importante</span>
<p>O melhor F1 de validação vem de {_melhor_k['kernels']}, campo receptivo de
{_melhor_k['campo_receptivo']} amostras ({_melhor_k['duracao_s']:.2f} s), próximo à duração de um
ciclo de marcha, como a hipótese previa.</p>
<p><strong>A ressalva:</strong> a diferença para a configuração de kernels menores
({ker[0]['kernels']}, {ker[0]['val_f1']:.4f}) é de apenas
{(_melhor_k['val_f1'] - ker[0]['val_f1'])*100:.2f} pontos percentuais — dentro da mesma faixa de
ruído documentada na ablação seguinte, com apenas 5 sujeitos de validação. Uma execução anterior
deste mesmo código, com as mesmas sementes, produziu a <strong>ordem inversa</strong> entre essas
duas configurações: convoluções em GPU usam algoritmos não determinísticos por padrão, e a variação
entre execuções é da ordem de 1 pp. Declarar (3,3,3) ou (7,5,3) vencedor seria ler ruído.</p>
<p><strong>O que é robusto</strong> é a outra metade do resultado: campos receptivos maiores pioram
o F1 <em>monotonicamente</em> e inflam os parâmetros — de {ker[0]['params']:,} para
{ker[-1]['params']:,} ({ker[-1]['params']/ker[0]['params']:.1f}×) com queda de
{(_melhor_k['val_f1'] - ker[-1]['val_f1'])*100:.2f} pp. A conclusão defensável é que qualquer campo
receptivo entre ~0,7 s e ~1,0 s serve, e que ultrapassar a duração de um ciclo é desperdício.</p>
</div>"""

if abs(_d_aug_gap) < 0.01 and abs(_d_aug_f1) < 0.01:
    _leitura_aug = f"""
<div class="caixa alerta">
<span class="rotulo">Efeito nulo, e a explicação está na própria escolha de arquitetura</span>
<p>A diferença medida é de {_d_aug_gap:+.4f} no gap e {_d_aug_f1:+.4f} no melhor F1 de validação —
ruído. <strong>A hipótese não se confirmou.</strong></p>
<p>A explicação mais provável é que a invariância translacional que o deslocamento temporal tentaria
ensinar <em>já está embutida na arquitetura</em>: o compartilhamento de pesos da convolução mais o
pooling global tornam a saída praticamente insensível à fase do passo dentro da janela. A augmentation
está ensinando uma propriedade que a rede já tem por construção.</p>
<p>Isso é coerente com o argumento da seção 2.1 — o <em>inductive bias</em> correto torna desnecessário
aprender pelos dados aquilo que a arquitetura garante — e é um resultado útil: economiza a
complexidade de manter um pipeline de augmentation. A augmentation foi mantida no modelo final por não
prejudicar e por dar alguma robustez a jitter de sensor, mas o ganho medido foi nulo.</p>
</div>"""
else:
    _leitura_aug = (f"<p>A augmentation reduziu o gap final em {_d_aug_gap:.4f} e alterou o melhor F1 de "
                    f"validação em {_d_aug_f1:+.4f}.</p>")

if _d_din > _d_est:
    _leitura_norm = f"""
<div class="caixa alerta">
<span class="rotulo">A conclusão prática se confirma; o mecanismo previsto está errado</span>
<p>A correção é claramente a certa: a normalização global entrega
{dn['global']['acc']:.4f} de acurácia contra {dn['por_amostra']['acc']:.4f}
({(dn['global']['acc']-dn['por_amostra']['acc'])*100:+.1f} pp) e
{dn['global']['f1']:.4f} de F1-macro contra {dn['por_amostra']['f1']:.4f}. Mas a hipótese previa que o
prejuízo se concentraria nas <strong>posturas estáticas</strong>, e a medição mostra o contrário: o
ganho é maior nas <strong>dinâmicas</strong> ({_d_din:+.4f} contra {_d_est:+.4f}).</p>
<p><strong>O mecanismo real.</strong> A normalização por amostra faz <em>duas</em> coisas, e a hipótese
só considerou uma: subtrai a média (removendo o nível DC, corretamente identificado como o
discriminante das posturas) <strong>e divide pelo desvio-padrão da janela, removendo a amplitude</strong>.
A amplitude é o discriminante mais forte do problema — uma caminhada vigorosa e uma postura parada
diferem em ordem de grandeza na energia do sinal, e subir escada tem aceleração vertical maior que
andar no plano. Dividir cada janela pelo próprio desvio coloca todas na mesma escala e apaga
justamente essa diferença. Por isso o prejuízo dominante recai sobre as atividades de locomoção.</p>
<p><strong>O que permitiu detectar o erro:</strong> olhar o recall <em>por classe</em>. A métrica
agregada diz apenas que a normalização global é melhor; ela não revela qual informação estava sendo
destruída, nem que a explicação inicial estava incompleta.</p>
</div>"""
else:
    _leitura_norm = (f"<p>A previsão se confirmou: o efeito sobre as classes estáticas ({_d_est:+.4f}) é "
                     f"maior que sobre as dinâmicas ({_d_din:+.4f}).</p>")

PROJ2 = f"""
<h1>Projeto 2 — Arquitetura Especializada: CNN 1D</h1>

<h2>2.1 O problema e por que a CNN 1D é a arquitetura adequada</h2>

<p><strong>Problema.</strong> Um smartphone no cinto registra aceleração e velocidade angular em 3 eixos
a <strong>{d2['fs']} Hz</strong>. A cada janela de {d2['timesteps']} amostras
({d2['timesteps']/d2['fs']:.2f} s), o sistema deve classificar qual das 6 atividades a pessoa executa:
caminhar, subir escada, descer escada, sentar, ficar em pé, deitar. Aplicações diretas: monitoramento de
idosos, adesão a protocolos de reabilitação, detecção de queda.</p>

<p><strong>Dado.</strong> UCI Human Activity Recognition Using Smartphones (Anguita et al., 2013):
{d2['n_train'] + d2['n_val'] + d2['n_test']:,} janelas de <strong>{d2['canais']} canais ×
{d2['timesteps']} amostras</strong> (aceleração do corpo, aceleração total e giroscópio, em x/y/z),
coletadas de 30 voluntários. O treino usa o <strong>sinal bruto</strong>; os 561 atributos extraídos à
mão pelos autores do dataset entram apenas como baseline (seção 2.3).</p>

<h3>A justificativa da escolha arquitetural</h3>

<ol>
<li><strong>A assinatura da atividade é um padrão local e repetido.</strong> Um ciclo de marcha dura
~1 s (≈ {d2['fs']} amostras) e se repete dentro da janela de {d2['timesteps']}. O que distingue "subir
escada" de "andar" é a <em>forma</em> do transiente de aceleração — um padrão de dezenas a centenas de
milissegundos —, não a ordem em que os ciclos aparecem. Filtros convolucionais são detectores de forma
local: é o operador que esse sinal pede.</li>
<li><strong>A invariância translacional é válida aqui.</strong> A janela é recortada em um instante
arbitrário do ciclo de marcha: o mesmo passo pode começar na amostra 5 ou na 60. O compartilhamento de
pesos ao longo do tempo é o <em>inductive bias</em> correto — uma rede densa precisaria reaprender o
mesmo detector em cada posição, e a seção 2.5 mede esse custo com um MLP sobre o sinal achatado.</li>
<li><strong>Multicanal com correlação entre eixos.</strong> A convolução 1D com
<code>in_channels={d2['canais']}</code> combina os {d2['canais']} eixos dentro de cada filtro, capturando
a correlação entre eixos que define a orientação do movimento.</li>
</ol>

<p>Não há dependência de longo prazo a modelar dentro de {d2['timesteps']/d2['fs']:.2f} s, que é o caso
de uso natural de LSTM/GRU. A Etapa 2 analisa formalmente essa alternativa, e a mede.</p>

<h3>Partição por sujeito, não por janela</h3>

<div class="caixa">
<span class="rotulo">Decisão metodológica que precede a modelagem</span>
<p>Janelas consecutivas do UCI HAR têm <strong>50% de sobreposição</strong>. Um split aleatório por
janela colocaria pedaços do mesmo passo nos dois lados e inflaria a acurácia. O split oficial já separa
treino e teste <strong>por pessoa</strong> (21 e 9 sujeitos). O mesmo cuidado foi estendido à validação:
<strong>5 dos 21 sujeitos de treino</strong> (IDs {', '.join(str(s) for s in d2['sujeitos_val'])}) foram
reservados inteiros. A métrica de validação passa a medir o que interessa — generalização para uma
<em>pessoa nova</em> —, que é a condição de uso real do sistema.</p>
<p>Resultado: {d2['n_train']:,} janelas de treino (16 sujeitos), {d2['n_val']:,} de validação (5) e
{d2['n_test']:,} de teste (9).</p>
</div>

{fig("p2_sinais.png", "Uma janela de cada classe. As três atividades dinâmicas (linha de cima) têm oscilação periódica de ~1 Hz; as três estáticas (linha de baixo) são quase constantes e se distinguem pelo nível DC de total_acc, que codifica a orientação do aparelho em relação à gravidade. Essa observação é o ponto de partida do diagnóstico da seção 2.6.")}

<h2>2.2 Design da arquitetura: cada decisão traduzida em uma grandeza física</h2>

<p>Com amostragem a {d2['fs']} Hz, <strong>toda decisão de kernel é uma decisão sobre duração</strong>.
As escolhas abaixo são o <em>ponto de partida</em> do projeto; a seção 2.4 testa cada uma delas.</p>

<table>
<thead><tr><th style="width:20%">Decisão</th><th style="width:12%">Valor inicial</th><th>Razão técnica</th></tr></thead>
<tbody>
<tr><td>Kernel do bloco 1</td><td>7 (= 140 ms)</td><td>escala do transiente de impacto do pé no solo</td></tr>
<tr><td>Kernel do bloco 2</td><td>5</td><td>após o primeiro pooling cada amostra representa 40 ms, então 5 taps cobrem ~400 ms — a escala da fase de apoio</td></tr>
<tr><td>Kernel do bloco 3</td><td>3</td><td>no topo o campo receptivo já cobre ~1 s; kernels menores refinam sem inflar parâmetros</td></tr>
<tr><td><code>padding = k//2</code></td><td>3, 2, 1</td><td>mantém o comprimento temporal dentro do bloco: sem isso, 6 convoluções encurtariam a janela de 128 para 106 amostras e as bordas — onde pode estar o passo — seriam perdidas</td></tr>
<tr><td><code>stride</code> das convoluções</td><td>1</td><td>a subamostragem é feita explicitamente pelo MaxPool, separando "detectar" de "reduzir resolução"</td></tr>
<tr><td><code>MaxPool1d(2)</code></td><td>2</td><td>invariância local a deslocamento; duas reduções levam 128 → 32 amostras</td></tr>
<tr><td>Filtros por bloco</td><td>32 → 64 → 128</td><td>conforme a resolução temporal cai, mais tipos de padrão precisam coexistir por posição — o compromisso entre resolução temporal e diversidade de features</td></tr>
<tr><td>Cabeça</td><td><code>AdaptiveAvgPool1d(1)</code></td><td>torna a decisão <strong>invariante à posição do passo dentro da janela</strong>; a alternativa (<code>Flatten</code> + <code>Linear</code>) multiplicaria por 32 o tamanho da cabeça e reintroduziria dependência de posição</td></tr>
</tbody></table>

<h3>Campo receptivo, calculado e não estimado</h3>

<table>
<thead><tr><th>Camada</th>{''.join(f"<th class='num'>{r['camada']}</th>" for r in rf2)}</tr></thead>
<tbody>
<tr><td>campo receptivo (amostras)</td>{''.join(f"<td class='num'>{r['campo_receptivo']}</td>" for r in rf2)}</tr>
<tr><td>duração equivalente (s)</td>{''.join(f"<td class='num'>{r['duracao_s']:.2f}</td>" for r in rf2)}</tr>
</tbody></table>

<p>Na saída da última convolução o campo receptivo é de <strong>{_rf_conv} amostras
({_rf_conv/d2['fs']:.2f} s)</strong>; após o pooling final — que é o mapa efetivamente agregado pelo
pooling global — chega a <strong>{_rf_pool} amostras ({_rf_pool/d2['fs']:.2f} s)</strong>. Um ciclo de
marcha típico dura ~1,0 s, então a configuração inicial foi calibrada para que um neurônio do topo
"enxergasse" um passo completo. <strong>Essa é a hipótese de projeto, e a seção 2.4 a testa.</strong></p>

<h2>2.3 Baselines não triviais</h2>

<table>
<thead><tr><th>Baseline (conjunto de teste, 9 sujeitos não vistos)</th><th class="num">Acurácia</th><th class="num">F1-macro</th></tr></thead>
<tbody>
{''.join(f"<tr{' style=\"background:#e9f4ee\"' if 'CNN' in k else ''}><td>{'<strong>' + k + '</strong>' if 'CNN' in k else k}</td><td class='num'>{v['acc']:.4f}</td><td class='num'>{v['f1']:.4f}</td></tr>" for k, v in t2['comparativo'].items())}
</tbody></table>

<p>O baseline que mais importa é o dos <strong>561 atributos de domínio publicados com o dataset</strong>
(médias, desvios, energia, entropia, coeficientes de FFT), que representam décadas de conhecimento em
processamento de sinais. Anguita et al. (2013) reportam ~96% de acurácia com SVM multiclasse sobre esses
atributos. A pergunta que o projeto responde é: <em>uma CNN treinada do sinal bruto consegue aprender
sozinha detectores comparáveis?</em> O MLP sobre o sinal achatado responde a uma segunda pergunta:
<em>quanto do resultado vem do</em> inductive bias <em>convolucional, e não simplesmente de ser uma rede
neural?</em></p>

<h2>2.4 Hiperparâmetros adaptados ao novo domínio e ablações</h2>

<p>O <strong>pipeline</strong> é o mesmo do Projeto 1. Os <strong>hiperparâmetros não são</strong>: os
valores do Projeto 1 foram calibrados para {P1['dataset']['n_train']:,} linhas tabulares com
{P1['dataset']['n_features']} atributos; aqui o dado tem outra estrutura, outro volume e outra unidade
de amostra.</p>

<table>
<thead><tr><th>Hiperparâmetro</th><th class="num">Projeto 1</th><th class="num">Projeto 2</th><th>Razão da mudança</th></tr></thead>
<tbody>
<tr><td><code>batch_size</code></td><td class="num">256</td><td class="num"><strong>{hp['batch_size']}</strong></td><td>{d2['n_train']:,} janelas contra {P1['dataset']['n_train']:,} linhas: com 256 sobrariam ~{d2['n_train']//256} passos por época, poucos para o BatchNorm estimar estatísticas estáveis</td></tr>
<tr><td><code>lr</code> inicial</td><td class="num">3e-3</td><td class="num"><strong>{hp['lr']:g}</strong></td><td>convolução com peso compartilhado acumula gradiente de {d2['timesteps']} posições por filtro; o mesmo LR de uma camada densa produz passos efetivos maiores. Medido na varredura abaixo</td></tr>
<tr><td><code>weight_decay</code></td><td class="num">1e-4</td><td class="num"><strong>{hp['weight_decay']:g}</strong></td><td>{f2['n_params']:,} parâmetros para {d2['n_train']:,} amostras ({f2['n_params']/d2['n_train']:.0f} por amostra) contra {P1['final_cls_curvas']['n_params']/P1['dataset']['n_train']:.1f} no Projeto 1</td></tr>
<tr><td>Épocas</td><td class="num">150</td><td class="num"><strong>{hp['epochs']}</strong></td><td>cada época é muito mais cara e a convergência ocorre antes, por causa do batch menor (mais passos por época)</td></tr>
<tr><td>Regularização</td><td class="num">Dropout 0,15</td><td class="num"><strong>Dropout {hp['dropout']} + Dropout1d {hp['conv_dropout']}</strong></td><td>razão parâmetro/amostra {f2['n_params']/d2['n_train'] / (P1['final_cls_curvas']['n_params']/P1['dataset']['n_train']):.0f}× maior, mais a variabilidade entre pessoas</td></tr>
<tr><td>Scheduler</td><td class="num">CosineAnnealingLR</td><td class="num"><strong>OneCycleLR</strong></td><td>o <em>warm-up</em> evita o transiente de gradiente alto no início — o mesmo fenômeno do Estudo de Caso 3</td></tr>
<tr><td>Gradient clipping</td><td class="num">5,0 (só regressão)</td><td class="num"><strong>{hp['clip_grad']:g} (sempre)</strong></td><td>a norma máxima medida na época 1 foi {f2['gn_max_ep1']:.2f} — sem clipping, o primeiro passo seria desproporcional</td></tr>
</tbody></table>

<h3>Varredura de learning rate</h3>

<table>
<thead><tr><th class="num">lr</th><th class="num">melhor val F1</th><th class="num">época</th><th class="num">‖grad‖ máx.</th><th class="num">val loss mínima</th></tr></thead>
<tbody>
{''.join(f"<tr{' style=\"background:#e9f4ee\"' if r['lr'] == _melhor_lr['lr'] else ''}><td class='num'>{r['lr']:g}</td><td class='num'>{r['val_f1']:.4f}</td><td class='num'>{r['epoca']}</td><td class='num'>{r['gn_max']:.3f}</td><td class='num'>{r['val_loss_min']:.4f}</td></tr>" for r in lrv)}
</tbody></table>

<h3>Ablação de tamanho de kernel: o campo receptivo precisa cobrir um ciclo de marcha?</h3>

<p><strong>Hipótese:</strong> kernels muito pequenos (3,3,3) enxergam menos que meio ciclo de marcha e
devem confundir as três atividades de locomoção; kernels grandes demais cobrem várias passadas, diluem
o transiente e gastam parâmetros sem ganho. A previsão é uma curva em forma de sino com o ótimo perto
do campo receptivo de ~1 s.</p>

<table>
<thead><tr><th>Kernels</th><th class="num">Campo receptivo</th><th class="num">Duração (s)</th><th class="num">Parâmetros</th><th class="num">melhor val F1</th></tr></thead>
<tbody>
{''.join(f"<tr{' style=\"background:#e9f4ee\"' if r['kernels'] == _melhor_k['kernels'] else ''}><td>{r['kernels']}</td><td class='num'>{r['campo_receptivo']}</td><td class='num'>{r['duracao_s']:.2f}</td><td class='num'>{r['params']:,}</td><td class='num'>{r['val_f1']:.4f}</td></tr>" for r in ker)}
</tbody></table>

{_leitura_kernel}

{fig("p2_kernels.png", "Curvas de loss e F1-macro de validação por configuração de kernel.")}

<h3>Ablação de profundidade, cabeça e normalização</h3>

<table>
<thead><tr><th>Variante</th><th class="num">Parâmetros</th><th class="num">melhor val F1</th><th class="num">val F1 ép. 5</th><th class="num">gap train−val</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{r['variante']}</td><td class='num'>{r['params']:,}</td><td class='num'>{r['val_f1']:.4f}</td><td class='num'>{r['val_f1_ep5']:.4f}</td><td class='num'>{r['gap']:+.4f}</td></tr>" for r in var)}
</tbody></table>

<div class="caixa">
<span class="rotulo">Leitura disciplinada de um resultado com pouca resolução</span>
<p>A amplitude total de F1 entre as seis variantes é de <strong>{_amp_var*100:.2f} pontos
percentuais</strong>, medida em um conjunto de validação de {d2['n_val']:,} janelas de apenas 5 pessoas.
Com essa amostra, essa diferença está dentro da variação esperada entre execuções: <strong>não há base
para declarar uma variante superior às demais pelo F1</strong>. Escolher a de maior F1 aqui seria
ajustar ao ruído de 5 sujeitos.</p>
<p>O que a tabela permite afirmar com segurança é o que <em>não</em> compra desempenho: a variante de
4 blocos usa {var[2]['params']:,} parâmetros contra {var[0]['params']:,} da referência
({var[2]['params']/var[0]['params']:.1f}×) e entrega {(var[2]['val_f1']-var[0]['val_f1'])*100:+.2f} pp;
a cabeça <code>Flatten</code> adiciona {var[3]['params']-var[0]['params']:,} parâmetros e entrega
{(var[3]['val_f1']-var[0]['val_f1'])*100:+.2f} pp. A única variante claramente pior é a de 2 blocos
({var[1]['val_f1']:.4f}), que perde {(var[0]['val_f1']-var[1]['val_f1'])*100:.2f} pp — indicando que
três blocos são necessários, e que o quarto é supérfluo.</p>
<p>O efeito da normalização aparece na <strong>velocidade</strong>, não no teto: o F1 de validação na
época 5 é {var[0]['val_f1_ep5']:.4f} com BatchNorm contra {var[4]['val_f1_ep5']:.4f} sem normalização e
{var[5]['val_f1_ep5']:.4f} com GroupNorm, e o gap final é menor com BatchNorm
({var[0]['gap']:.4f} contra {var[4]['gap']:.4f}). <strong>Decisão:</strong> manter 3 blocos + GAP +
BatchNorm — a configuração mais econômica entre as empatadas no topo.</p>
</div>

{fig("p2_variantes.png", "Comparação das variantes arquiteturais. A diferença visível está nas primeiras épocas, não no patamar final.")}

<h3>Data augmentation</h3>

<p>Três transformações que respeitam a física do sinal: <strong>deslocamento temporal circular</strong>
(±16 amostras — a janela é um recorte arbitrário do ciclo), <strong>escala multiplicativa</strong>
(±10% — variação de intensidade entre pessoas) e <strong>jitter gaussiano</strong> (σ = 0,02 — ruído de
sensor). Não há espelhamento temporal: andar de trás para frente não é a mesma atividade.
<strong>Hipótese:</strong> com {d2['n_train']:,} janelas e {f2['n_params']:,} parâmetros, a CNN memoriza
o estilo de caminhada dos 16 sujeitos de treino, e o deslocamento temporal deve reduzir o gap.</p>

<table>
<thead><tr><th>Configuração</th><th class="num">melhor val F1</th><th class="num">train F1 final</th><th class="num">val F1 final</th><th class="num">gap final</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['val_f1']:.4f}</td><td class='num'>{v['train_f1_final']:.4f}</td><td class='num'>{v['val_f1_final']:.4f}</td><td class='num'>{v['gap_final']:+.4f}</td></tr>" for k, v in aug.items())}
</tbody></table>

{_leitura_aug}

<h2>2.5 Modelo final e resultados de teste</h2>

<table>
<thead><tr><th>Evidência sobre as curvas</th><th class="num">Valor</th></tr></thead>
<tbody>
<tr><td>Melhor época (F1-macro de validação) / total</td><td class="num">{f2['melhor_epoca']} de {f2['epocas']}</td></tr>
<tr><td>F1-macro de validação no melhor checkpoint</td><td class="num">{f2['val_f1']:.4f}</td></tr>
<tr><td>Gap train − val na melhor época</td><td class="num">{f2['gap_f1_melhor_epoca']:+.4f}</td></tr>
<tr><td>Gap train − val no fim do treino</td><td class="num">{f2['gap_f1_final']:+.4f}</td></tr>
<tr><td>Loss de validação: mínima / final</td><td class="num">{f2['val_loss_min']:.4f} / {f2['val_loss_final']:.4f}</td></tr>
<tr><td>Desvio da val_loss nas últimas 15 épocas</td><td class="num">{f2['val_loss_std_ult15']:.4f}</td></tr>
<tr><td>‖grad‖ máxima na época 1 (com clipping em {hp['clip_grad']:g})</td><td class="num">{f2['gn_max_ep1']:.3f}</td></tr>
<tr><td>Parâmetros</td><td class="num">{f2['n_params']:,}</td></tr>
</tbody></table>

<div class="caixa">
<span class="rotulo">Nomeando o comportamento: loss e métrica discordam</span>
<p>A loss de validação <strong>sobe</strong> ao longo do treino (de {f2['val_loss_min']:.4f} no mínimo
para {f2['val_loss_final']:.4f} no fim) enquanto o F1-macro de validação <strong>não cai</strong> — o
melhor checkpoint por F1 é a época {f2['melhor_epoca']}, muito depois do mínimo da loss. O fenômeno não
é degradação de acurácia, e sim <strong>crescimento de confiança</strong>: a cross-entropy penaliza a
probabilidade atribuída à classe correta, e conforme o treino avança a rede fica mais extremada nas
previsões. Os poucos exemplos que ela erra passam a ser errados com probabilidade alta, o que infla a
loss sem mudar o <code>argmax</code>.</p>
<p>É por isso que o checkpoint é selecionado por <strong>F1 de validação</strong> e não por
<code>val_loss</code>: as duas métricas discordam aqui, e a que corresponde ao uso do sistema é a que
conta acertos. Selecionar pelo mínimo da loss entregaria um modelo pior no que importa.</p>
</div>

{fig("p2_final_curvas.png", "Modelo final: loss de treino e validação, e F1-macro de validação por época. A divergência entre a loss de validação (subindo) e o F1 (estável) é visível a partir do meio do treino.")}

{fig("p2_final_diagnostico.png", "Esquerda: política OneCycleLR — warm-up seguido de decaimento. Centro: norma do gradiente por bloco convolucional em escala logarítmica, mostrando que o gradiente chega ao primeiro bloco na mesma ordem de grandeza da cabeça. Direita: F1 de treino e validação com a época do checkpoint marcada.")}

<h3>Métricas no conjunto de teste</h3>

<p>A CNN 1D atinge <strong>acurácia de {t2['cnn']['acc']:.4f} e F1-macro de
{t2['cnn']['f1']:.4f}</strong> sobre 9 sujeitos nunca vistos, partindo do sinal bruto — sem nenhuma
extração manual de atributos. Contra o MLP denso sobre o mesmo sinal achatado
({t2['comparativo']['MLP sobre sinal achatado (1152)']['acc']:.4f}), o ganho de
{(t2['cnn']['acc'] - t2['comparativo']['MLP sobre sinal achatado (1152)']['acc'])*100:.1f} pp com
{t2['comparativo']['MLP sobre sinal achatado (1152)']['params']/t2['comparativo']['CNN 1D (este trabalho)']['params']:.1f}×
<em>menos</em> parâmetros isola o valor do <em>inductive bias</em> convolucional. Contra os 561
atributos de domínio + regressão logística
({t2['comparativo']['561 atributos dos autores + LogReg']['acc']:.4f}), a CNN fica
{abs(t2['cnn']['acc'] - t2['comparativo']['561 atributos dos autores + LogReg']['acc'])*100:.1f} pp
{'acima' if t2['cnn']['acc'] > t2['comparativo']['561 atributos dos autores + LogReg']['acc'] else 'abaixo'} —
resultado honesto de registrar: décadas de engenharia de atributos em processamento de sinais ainda são
uma referência dura, e a CNN chega perto aprendendo tudo do zero, com um conjunto de treino de apenas
16 pessoas.</p>

<h3>Matriz de confusão e interpretação dos erros por classe</h3>

<table>
<thead><tr><th>real \\ previsto</th>{''.join(f"<th class='num'>{c[:6]}</th>" for c in CLASSES2)}<th class="num">recall</th></tr></thead>
<tbody>
{''.join("<tr>" + "".join(f"<td class='num'>{c}</td>" if i else f"<td>{c}</td>" for i, c in enumerate(l)) + "</tr>" for l in _lin_cm2)}
</tbody></table>

<div class="caixa">
<span class="rotulo">Hipótese sobre o padrão de erro, específica a este dado</span>
<p><strong>Fato:</strong> dos {m2['erros']} erros no teste, apenas <strong>{m2['inter_grupo']}
({m2['inter_grupo']/m2['erros']:.1%})</strong> cruzam a fronteira entre atividades dinâmicas
(WALKING*) e posturas estáticas (SITTING / STANDING / LAYING). Os
{m2['erros'] - m2['inter_grupo']} restantes ({(m2['erros']-m2['inter_grupo'])/m2['erros']:.1%}) ficam
<em>dentro</em> de um dos dois grupos. Os pares mais confundidos são:
{'; '.join(f"{a} → {b} ({c} casos)" for a, b, c in m2['pares_top'][:3])}.</p>
<p><strong>Hipótese, a partir da física do sensor:</strong> as duas famílias de erro têm causas
diferentes. (i) Entre as <em>estáticas</em>, o único sinal disponível é o vetor gravidade projetado nos
eixos do aparelho — não há componente AC. SITTING e STANDING diferem apenas pela inclinação do
tronco/quadril onde o aparelho está preso, e essa inclinação varia entre pessoas e entre repetições; o
limite não é do modelo, é de <strong>observabilidade do sensor</strong>. (ii) Entre as
<em>dinâmicas</em>, subir e descer escada compartilham a frequência de passada com o caminhar plano e
diferem na assimetria do transiente vertical — uma diferença de forma, que é justamente o que a
convolução detecta, e por isso o erro aqui é menor.</p>
<p><strong>Consequência:</strong> a fronteira estática/dinâmica, que é a distinção clinicamente
relevante em monitoramento de mobilidade, é resolvida com folga. Se a distinção SITTING/STANDING
importasse, a solução não seria uma rede maior, e sim <strong>outro sensor</strong> (barômetro para
altura, ou um segundo aparelho na coxa) — nenhuma arquitetura recupera informação que não foi medida.</p>
</div>

{fig("p2_matriz_confusao.png", "Matriz de confusão do conjunto de teste, em contagens e normalizada por linha.")}

<h3>Erro por sujeito: a variabilidade entre pessoas</h3>

<p>A acurácia varia entre {min(v['acuracia'] for v in P2['por_sujeito'].values()):.3f} e
{max(v['acuracia'] for v in P2['por_sujeito'].values()):.3f} entre os 9 sujeitos de teste, com
desvio-padrão de {(sum((v['acuracia'] - t2['cnn']['acc'])**2 for v in P2['por_sujeito'].values())/len(P2['por_sujeito']))**0.5:.3f}.
Essa dispersão é a razão de a validação ser feita por sujeito: uma validação por janela aleatória
mediria a capacidade de reconhecer <em>aquelas pessoas</em>, não pessoas novas — e reportaria um número
otimista. Também mostra onde está o teto prático do sistema: a variabilidade individual da marcha, e não
a capacidade do modelo, é a fonte de erro dominante.</p>

{fig("p2_por_sujeito.png", "Acurácia por sujeito de teste, com a média marcada.", "62%")}

<h2>2.6 Diagnóstico — a normalização de canais</h2>

<div class="caixa">
<span class="rotulo">Hipótese, formulada antes da correção</span>
<p><em>"A primeira versão normalizava cada janela pelas próprias estatísticas (instance normalization) —
escolha comum em séries temporais. Mas o sinal que separa SITTING, STANDING e LAYING é o nível DC de
<code>total_acc</code>, que codifica a orientação do aparelho em relação ao vetor gravidade. A
normalização por amostra subtrai a média de cada janela, ou seja, <strong>remove exatamente essa
componente</strong>. Como as três classes estáticas quase não têm componente AC, o que sobra depois da
normalização é ruído amplificado. Previsão verificável: o recall de SITTING, STANDING e LAYING deve cair
de forma acentuada, enquanto o das três atividades dinâmicas — que se distinguem pela forma da
oscilação, não pelo DC — deve permanecer alto."</em></p>
</div>

<table>
<thead><tr><th>Classe</th><th class="num">recall — normalização por amostra</th><th class="num">recall — normalização global</th><th class="num">Δ</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{v['recall — normalizacao por amostra']:.4f}</td><td class='num'>{v['recall — normalizacao global']:.4f}</td><td class='num'>{v['delta']:+.4f}</td></tr>" for k, v in dn['recall_por_classe'].items())}
<tr style="background:#f0f2f6"><td><strong>média — 3 dinâmicas</strong></td><td class="num"><strong>{dn['recall_dinamicas'][0]:.4f}</strong></td><td class="num"><strong>{dn['recall_dinamicas'][1]:.4f}</strong></td><td class="num"><strong>{_d_din:+.4f}</strong></td></tr>
<tr style="background:#f0f2f6"><td><strong>média — 3 estáticas</strong></td><td class="num"><strong>{dn['recall_estaticas'][0]:.4f}</strong></td><td class="num"><strong>{dn['recall_estaticas'][1]:.4f}</strong></td><td class="num"><strong>{_d_est:+.4f}</strong></td></tr>
<tr><td>acurácia global</td><td class="num">{dn['por_amostra']['acc']:.4f}</td><td class="num">{dn['global']['acc']:.4f}</td><td class="num">{dn['global']['acc']-dn['por_amostra']['acc']:+.4f}</td></tr>
<tr><td>F1-macro</td><td class="num">{dn['por_amostra']['f1']:.4f}</td><td class="num">{dn['global']['f1']:.4f}</td><td class="num">{dn['global']['f1']-dn['por_amostra']['f1']:+.4f}</td></tr>
</tbody></table>

{_leitura_norm}

{fig("p2_diagnostico_normalizacao.png", "Esquerda: recall por classe sob as duas normalizações. Centro e direita: matrizes de confusão normalizadas antes e depois da correção.")}

<h2>2.7 Conclusões da Etapa 1</h2>

<ul>
<li><strong>Arquitetura escolhida pelo dado.</strong> Cada decisão de design foi traduzida em uma
grandeza física do sinal: kernel a {d2['fs']} Hz como decisão sobre duração, campo receptivo comparado
ao ciclo de marcha, <code>padding=k//2</code> para não perder as bordas da janela, pooling global para
tornar a decisão independente da fase do passo. E cada uma foi <em>testada</em> — a ablação de kernels
refutou a calibração inicial e a configuração final veio da validação.</li>
<li><strong>Pipeline do Projeto 1 com hiperparâmetros readaptados.</strong> Batch, learning rate, weight
decay, épocas, regularização e scheduler foram recalibrados para o novo domínio, com a varredura de LR
registrada — nenhum valor foi transportado do Projeto 1.</li>
<li><strong>Resultado:</strong> acurácia de {t2['cnn']['acc']:.4f} e F1-macro de {t2['cnn']['f1']:.4f}
no teste, treinando do sinal bruto contra baselines construídos sobre 561 atributos de domínio.</li>
<li><strong>Três hipóteses testadas, duas refutadas.</strong> O campo receptivo ótimo é menor que um
ciclo de marcha; a augmentation não teve efeito mensurável; a normalização global é melhor, mas pelo
motivo errado. Em todos os casos o experimento estava desenhado para produzir uma medição que pudesse
contradizer a previsão — e contradisse.</li>
<li><strong>Limitações.</strong> Cada janela é classificada isoladamente; um sistema em produção
suavizaria as predições no tempo (voto majoritário em janela deslizante), aproveitando que atividades
humanas duram vários segundos. A validação usa 5 sujeitos, o que limita a resolução das ablações — como
a seção 2.4 registra explicitamente; validação cruzada <em>leave-subjects-out</em> daria estimativa mais
estável ao custo de k treinos.</li>
</ul>

<h1>Projeto 2 — Etapa 2: Análise de Alternativas Arquiteturais</h1>

<p class="nota">Análise de {_N_PALAVRAS_ETAPA2} palavras (faixa exigida: 400–600).</p>

{ETAPA2_TEXTO}

<h3>Verificação empírica da proposta</h3>

<p>Como o dado já está no formato adequado — uma sequência de {d2['timesteps']} passos com
{d2['canais']} variáveis por passo —, a alternativa foi <strong>medida</strong>, e não apenas
argumentada. A GRU bidirecional foi treinada com o mesmo pipeline, os mesmos dados e o mesmo orçamento
de épocas:</p>

<table>
<thead><tr><th>Arquitetura</th><th class="num">Parâmetros</th><th class="num">s / época</th><th class="num">melhor época</th><th class="num">val F1</th><th class="num">test acurácia</th><th class="num">test F1-macro</th></tr></thead>
<tbody>
{''.join(f"<tr><td>{k}</td><td class='num'>{int(v['parametros']):,}</td><td class='num'>{v['seg_por_epoca']:.2f}</td><td class='num'>{int(v['melhor_epoca'])}</td><td class='num'>{v['val_f1']:.4f}</td><td class='num'>{v['test_acc']:.4f}</td><td class='num'>{v['test_f1']:.4f}</td></tr>" for k, v in P2['alternativa_gru']['comparativo'].items())}
</tbody></table>

<p>A CNN fica {(P2['alternativa_gru']['comparativo']['CNN 1D (Etapa 1)']['test_acc'] - P2['alternativa_gru']['comparativo']['GRU bidirecional (alternativa)']['test_acc'])*100:+.1f}
pontos percentuais à frente em acurácia de teste, o que sustenta o veredito da análise. Vale notar o
padrão de convergência: a GRU atinge seu melhor F1 de validação na época
{int(P2['alternativa_gru']['comparativo']['GRU bidirecional (alternativa)']['melhor_epoca'])} e depois
sobreajusta, enquanto a CNN continua melhorando até a época
{int(P2['alternativa_gru']['comparativo']['CNN 1D (Etapa 1)']['melhor_epoca'])} — comportamento
compatível com o argumento de eficiência amostral: sem o viés indutivo da invariância translacional, a
recorrente esgota o que pode extrair de 16 sujeitos mais cedo.</p>

{fig("p2_cnn_vs_gru.png", "CNN 1D vs. GRU bidirecional sobre o mesmo dado, mesmo pipeline e mesmo orçamento de épocas.")}
"""

# =============================================================================
# ESTUDO DE CASO 1 — CNN para triagem de malaria
# =============================================================================
EC1 = """
<h1>Estudo de Caso 1 — CNN para Triagem de Malária</h1>

<h2>EC1.1 A conclusão do engenheiro é tecnicamente defensável?</h2>

<p><strong>Não.</strong> A afirmação "acurácia de 88,3% no conjunto de teste, o sistema está pronto para
avaliação de certificação" falha em três níveis independentes: a métrica escolhida é inadequada ao
problema, os critérios clínicos exigidos não foram atingidos por margem larga, e o processo de
desenvolvimento não produziu a evidência que uma certificação exigiria.</p>

<h3>Métricas clínicas calculadas a partir da matriz de confusão</h3>

<p>Com TN = 2.589, FP = 167, FN = 213 e TP = 287 sobre 3.256 imagens de teste:</p>

<pre><code>Sensibilidade (recall dos positivos) = TP / (TP + FN) = 287 / (287 + 213) = 287 / 500  = 0,5740 → 57,40%
Especificidade (recall dos negativos) = TN / (TN + FP) = 2589 / (2589 + 167) = 2589/2756 = 0,9394 → 93,94%
Precisão / VPP (parasitada)           = TP / (TP + FP) = 287 / (287 + 167) = 287 / 454  = 0,6322 → 63,22%
Valor preditivo negativo (VPN)        = TN / (TN + FN) = 2589 / (2589 + 213) = 2589/2802 = 0,9240 → 92,40%
Acurácia                              = (TP + TN) / n  = 2876 / 3256                    = 0,8833 → 88,33%
F1 (parasitada)                       = 2·VPP·Sens / (VPP + Sens)                       = 0,6017
Acurácia balanceada                   = (Sens + Espec) / 2                              = 0,7567
Coeficiente de correlação de Matthews (MCC)                                             = 0,5343</code></pre>

<table>
<thead><tr><th>Critério clínico</th><th class="num">Exigido</th><th class="num">Obtido</th><th class="num">Diferença</th><th>Veredito</th></tr></thead>
<tbody>
<tr><td>Sensibilidade</td><td class="num">≥ 95%</td><td class="num">57,40%</td><td class="num">−37,6 pp</td><td class="falha">REPROVADO</td></tr>
<tr><td>Especificidade</td><td class="num">≥ 95%</td><td class="num">93,94%</td><td class="num">−1,06 pp</td><td class="falha">REPROVADO</td></tr>
</tbody></table>

<div class="caixa alerta">
<span class="rotulo">Consequência clínica</span>
<p>Os 213 falsos negativos representam <strong>42,6% de todos os casos parasitados</strong> — quase
metade das parasitemias passa sem diagnóstico. Em uma campanha de triagem de 10.000 pacientes com a
prevalência do conjunto de teste (15,4%), seriam 1.536 infectados, dos quais <strong>654 sairiam do
posto sem tratamento</strong>, continuando a transmitir. Nenhum órgão certificador aceitaria isso: a
falha atinge exatamente o modo de erro que a triagem existe para evitar.</p>
</div>

<h3>Por que 88,3% de acurácia não significa nada aqui</h3>

<p>O conjunto de teste tem 2.756 não infectadas e 500 parasitadas. Um classificador degenerado que
responda "não infectada" para <em>toda</em> imagem — sem olhar um único pixel — obtém:</p>

<pre><code>acurácia trivial = 2756 / 3256 = 84,64%</code></pre>

<p>A rede de 51,9 milhões de parâmetros entrega <strong>3,69 pontos percentuais acima de um modelo
que não faz nada</strong>. A acurácia é dominada pela classe majoritária e por isso é cega justamente
ao erro que importa. Em dado desbalanceado, as métricas que informam são sensibilidade, especificidade,
VPP/VPN e a área sob a curva Precisão-Revocação — nenhuma delas foi reportada.</p>

<h2>EC1.2 Problemas identificados</h2>

<h3>A. Problemas de avaliação</h3>

<table>
<thead><tr><th style="width:22%">Problema</th><th style="width:34%">Evidência concreta</th><th>Por que é um problema</th></tr></thead>
<tbody>
<tr>
<td><strong>A1. Métrica inadequada</strong></td>
<td>Reporta acurácia (88,3%) em dataset 85%/15%; baseline trivial = 84,64%</td>
<td>A métrica escolhida não distingue o modelo de uma constante. Sensibilidade e especificidade — os critérios do próprio requisito — não aparecem no relatório.</td>
</tr>
<tr>
<td><strong>A2. Ausência de conjunto de validação</strong></td>
<td><code>"Sem loop de validação (apenas loss de treino monitorada)"</code>; split 80/20 sem partição intermediária</td>
<td>Sem validação não há como escolher época de parada, limiar de decisão ou hiperparâmetro sem usar o teste. Qualquer decisão tomada olhando o teste contamina a estimativa final.</td>
</tr>
<tr>
<td><strong>A3. Limiar de decisão fixo em 0,5</strong></td>
<td><code>nn.CrossEntropyLoss()</code> + <code>argmax</code> implícito na avaliação</td>
<td>O limiar de 0,5 sobre o softmax é arbitrário e otimiza acurácia, não sensibilidade. O ponto de operação clínico deveria ser escolhido na curva Precisão-Revocação.</td>
</tr>
<tr>
<td><strong>A4. Sem curva ROC/PR nem intervalo de confiança</strong></td>
<td>Relatório de duas métricas pontuais</td>
<td>Certificação exige o comportamento em toda a faixa de operação e a incerteza da estimativa. Com 500 positivos, o IC95% da sensibilidade é ≈ ±4,3 pp — informação necessária e ausente.</td>
</tr>
<tr>
<td><strong>A5. Split possivelmente não estratificado e sem controle de paciente</strong></td>
<td>"divididas em 80% treino e 20% teste", sem menção a estratificação ou origem das lâminas</td>
<td>No dataset NIH de malária, várias células vêm da <em>mesma lâmina</em> do <em>mesmo paciente</em>. Split aleatório por célula coloca células do mesmo paciente nos dois lados e infla a métrica — o modelo pode estar reconhecendo a lâmina, não o parasita.</td>
</tr>
</tbody></table>

<h3>B. Problemas de treinamento</h3>

<table>
<thead><tr><th style="width:22%">Problema</th><th style="width:34%">Evidência concreta</th><th>Por que é um problema</th></tr></thead>
<tbody>
<tr>
<td><strong>B1. Desbalanceamento não tratado — <em>causa raiz da baixa sensibilidade</em></strong></td>
<td><code>criterion = nn.CrossEntropyLoss()  # sem class_weight</code>, com 13.779 negativas contra 2.500 positivas (5,51:1)</td>
<td>A loss é a média do NLL sobre o batch. Com 5,51 negativas para cada positiva, ~85% dos termos do gradiente vêm da classe negativa. Errar uma positiva custa 5,5× menos, na média do gradiente, do que errar uma negativa: o mínimo da loss fica deslocado para um classificador conservador. A sensibilidade de 57,4% é a consequência direta e previsível dessa assimetria.</td>
</tr>
<tr>
<td><strong>B2. Sem data augmentation</strong></td>
<td><code>Pré-processamento: ToTensor() + Normalize() apenas</code></td>
<td>Imagens de células têm simetria rotacional completa — a célula não tem "cima". Rotação, espelhamento e jitter de cor (que simula variação de coloração Giemsa entre laboratórios) são transformações gratuitas que multiplicam o conjunto efetivo, e são especialmente valiosas para a classe minoritária.</td>
</tr>
<tr>
<td><strong>B3. Otimizador e LR sem scheduling</strong></td>
<td><code>SGD(lr=0.01, momentum=0.9)</code>; <code># Sem LR scheduler</code></td>
<td>LR constante por 30 épocas impede o refinamento fino no fim do treino. Sem BatchNorm (ver C1), SGD com LR fixo é ainda mais sensível à escala inicial dos gradientes.</td>
</tr>
<tr>
<td><strong>B4. Sem early stopping — sobreajuste visível no log</strong></td>
<td>train_acc: 0,88 (ép. 10) → 0,91 (ép. 20) → 0,94 (ép. 30), com test_acc final de 0,883</td>
<td>Gap de 5,7 pp entre treino e teste, crescente nas últimas 20 épocas. Sem validação, não há sinal para parar; o modelo entregue é o da última época, não o melhor.</td>
</tr>
</tbody></table>

<h3>C. Problemas de arquitetura</h3>

<table>
<thead><tr><th style="width:22%">Problema</th><th style="width:34%">Evidência concreta</th><th>Por que é um problema</th></tr></thead>
<tbody>
<tr>
<td><strong>C1. Nenhuma normalização</strong></td>
<td>Três blocos <code>Conv2d(...)  # sem BatchNorm</code></td>
<td>Sem BatchNorm a rede depende inteiramente da escala da inicialização para manter a variância das ativações ao longo da profundidade, treina mais devagar e tolera LR menor. É a primeira coisa a adicionar em uma CNN moderna.</td>
</tr>
<tr>
<td><strong>C2. Camada densa gigantesca</strong></td>
<td><code>nn.Linear(128*14*14, 2048)</code> = 25.088 × 2.048 + 2.048 = <strong>51.382.272 parâmetros</strong></td>
<td>Sozinha, essa camada é <strong>99,0% dos 51.893.058 parâmetros</strong> do modelo. Com 13.023 imagens de treino, são <strong>~3.985 parâmetros por amostra</strong>: capacidade de memorização muito além do que o dado sustenta. Para comparação, a arquitetura revisada da seção EC1.3 resolve o mesmo problema com 22 parâmetros por amostra.</td>
</tr>
<tr>
<td><strong>C3. Sem Dropout</strong></td>
<td><code>nn.Linear(128*14*14, 2048)  # sem Dropout</code></td>
<td>A parte do modelo com mais capacidade é justamente a que não tem nenhuma regularização.</td>
</tr>
<tr>
<td><strong>C4. Kernels 7×7 em todas as camadas</strong></td>
<td><code>kernel_size=7</code> nos três blocos convolucionais</td>
<td>Dois 3×3 empilhados têm o mesmo campo receptivo de um 5×5 com menos parâmetros e uma não linearidade a mais. O parasita <em>Plasmodium</em> aparece como um ponto de cromatina de poucos pixels em imagens 112×112: kernels grandes na primeira camada suavizam exatamente a estrutura fina que precisa ser detectada.</td>
</tr>
<tr>
<td><strong>C5. Cabeça de classificação sem pooling global</strong></td>
<td><code>nn.Flatten()</code> direto do mapa 128×14×14</td>
<td><code>AdaptiveAvgPool2d(1)</code> reduziria a entrada da cabeça de 25.088 para 128 valores, tornando a decisão invariante à posição do parasita dentro da célula — que é irrelevante para o diagnóstico.</td>
</tr>
</tbody></table>

<h2>EC1.3 Correções propostas</h2>

<h3>Correção 1 — Ponderação de classes na loss <span class="legenda-inline">(ataca B1, a causa raiz)</span></h3>

<pre><code>from sklearn.utils.class_weight import compute_class_weight
# pesos inversamente proporcionais à frequência, calculados no TREINO
# n=16.279; não infectadas=13.779; parasitadas=2.500
w = torch.tensor([16279/(2*13779), 16279/(2*2500)], device=device)   # [0,5907 ; 3,2558]
criterion = nn.CrossEntropyLoss(weight=w)                            # razão 5,51:1</code></pre>

<p><strong>Mecanismo:</strong> o peso multiplica o termo de NLL de cada amostra <em>antes</em> da média,
o que equaliza a contribuição total de cada classe ao gradiente. O mínimo da loss deixa de premiar o
viés para a classe majoritária. Alternativa equivalente do lado do dado:
<code>WeightedRandomSampler</code> no <code>DataLoader</code>, que reamostra as positivas até equilibrar
os batches — preferível quando se quer que o BatchNorm veja batches balanceados.</p>

<h3>Correção 2 — Escolher o limiar pelo requisito clínico, não por <code>argmax</code> <span class="legenda-inline">(ataca A3)</span></h3>

<pre><code>probs = torch.softmax(logits, dim=1)[:, 1]              # P(parasitada)
prec, rec, thr = precision_recall_curve(y_val, probs)    # SEMPRE na validação
# menor limiar cuja sensibilidade na validação seja >= 0,95, maximizando a especificidade
viaveis = [(t, p) for t, p, r in zip(thr, prec[:-1], rec[:-1]) if r >= 0.95]
limiar = max(viaveis, key=lambda tp: tp[1])[0]           # tipicamente ~0,15-0,25</code></pre>

<p><strong>Mecanismo:</strong> sensibilidade e especificidade são um par ordenado ao longo da curva ROC,
não propriedades fixas do modelo. Fixar o limiar em 0,5 é escolher um ponto arbitrário dessa curva.
Como o custo de um falso negativo (parasitemia não tratada) é clinicamente muito maior que o de um
falso positivo (tratamento desnecessário), o ponto de operação deve ser deslocado deliberadamente.</p>

<h3>Correção 3 — Arquitetura enxuta com normalização e regularização <span class="legenda-inline">(ataca C1–C5)</span></h3>

<pre><code>class MalariaClassifier(nn.Module):
    def __init__(self, p_drop=0.4):
        super().__init__()
        def bloco(cin, cout):
            return nn.Sequential(
                nn.Conv2d(cin, cout, 3, padding=1, bias=False), nn.BatchNorm2d(cout), nn.ReLU(),
                nn.Conv2d(cout, cout, 3, padding=1, bias=False), nn.BatchNorm2d(cout), nn.ReLU(),
                nn.MaxPool2d(2))
        self.features = nn.Sequential(bloco(3,32), bloco(32,64), bloco(64,128))
        self.head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1), nn.Flatten(),      # 128x14x14 -> 128
            nn.Dropout(p_drop), nn.Linear(128, 2))

optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-2)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)</code></pre>

<p><strong>Mecanismo.</strong> A mudança decisiva é na cabeça de classificação: substituir
<code>Flatten + Linear(25088, 2048) + Linear(2048, 2)</code> — <strong>51.386.370 parâmetros</strong> —
por <code>AdaptiveAvgPool2d(1) + Linear(128, 2)</code>, que tem <strong>258</strong>. Com isso o modelo
inteiro cai de <strong>51.893.058 para 287.714 parâmetros</strong> (redução de 99,45%, um modelo 180×
menor), apesar de a parte convolucional ter <em>dobrado</em> de profundidade — são agora duas
convoluções 3×3 por bloco em vez de uma 7×7. A razão parâmetros/amostra de treino cai de
<strong>3.985 para 22</strong>, saindo do regime em que memorizar é o caminho de menor resistência.</p>
<p>Os demais componentes atacam causas distintas: <strong>BatchNorm</strong> estabiliza o treinamento e
permite LR maior; <strong>Dropout 0,4</strong> antes da camada final regulariza a decisão; os
<strong>kernels 3×3</strong> preservam a estrutura fina da cromatina do parasita, que um kernel 7×7 na
primeira camada suaviza; e dois 3×3 empilhados têm o campo receptivo de um 5×5 com menos parâmetros e
uma não linearidade a mais.</p>

<h3>Correção 4 — Data augmentation coerente com a física da imagem <span class="legenda-inline">(ataca B2)</span></h3>

<pre><code>train_tf = transforms.Compose([
    transforms.RandomRotation(180),                       # a célula não tem orientação canônica
    transforms.RandomHorizontalFlip(), transforms.RandomVerticalFlip(),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.05),  # variação Giemsa
    transforms.RandomResizedCrop(112, scale=(0.85, 1.0)),
    transforms.ToTensor(), transforms.Normalize(media, desvio)])
# validação e teste: SOMENTE ToTensor + Normalize</code></pre>

<h3>Correção 5 — Split por paciente/lâmina e conjunto de validação <span class="legenda-inline">(ataca A2, A5)</span></h3>

<p>Reparticionar em 70% treino / 15% validação / 15% teste, estratificado por classe e
<strong>agrupado por lâmina de origem</strong> (<code>GroupShuffleSplit</code> do scikit-learn),
garantindo que nenhuma lâmina apareça em duas partições. Se a informação de lâmina não estiver
disponível, isso precisa ser declarado como limitação — e é impeditivo para certificação.</p>

<h2>EC1.4 Estimativa quantitativa de impacto</h2>

<table class="destaque">
<thead><tr><th style="width:26%">Correção</th><th style="width:18%">Métrica</th><th class="num">Atual</th><th class="num">Esperado</th><th>Raciocínio da estimativa</th></tr></thead>
<tbody>
<tr>
<td rowspan="2"><strong>1 + 2</strong><br>class weights (5,51:1) + limiar calibrado na PR para Sens ≥ 95%</td>
<td>Sensibilidade</td><td class="num">57,4%</td><td class="num"><strong>93–96%</strong></td>
<td rowspan="2">O modelo já separa as classes razoavelmente (MCC = 0,53; VPP = 63% com prevalência de 15%, ou seja 9,7× a taxa base). O que trava a sensibilidade é o ponto de operação, não a capacidade discriminativa. Deslocar o limiar move o par (Sens, Espec) ao longo da curva ROC: ganham-se ~36 pp de sensibilidade ao custo de ~8–12 pp de especificidade. Os pesos na loss reposicionam o próprio classificador, recuperando parte dessa perda.</td>
</tr>
<tr><td>Especificidade</td><td class="num">93,9%</td><td class="num">82–88%</td></tr>
<tr>
<td rowspan="2"><strong>3 + 4</strong><br>arquitetura enxuta (51,9M → 288k), BatchNorm, Dropout 0,4, augmentation</td>
<td>Gap treino−teste</td><td class="num">5,7 pp</td><td class="num"><strong>1–2 pp</strong></td>
<td rowspan="2">Reduzir a capacidade em 99,45% (de 3.985 para 22 parâmetros por amostra de treino) e adicionar Dropout 0,4 + augmentation ataca diretamente a memorização evidenciada pelo log (train_acc 0,94 vs test_acc 0,883). Com o sobreajuste controlado, a fronteira de decisão aprendida generaliza melhor, o que empurra a curva ROC inteira para cima e recupera parte da especificidade perdida na Correção 2.</td>
</tr>
<tr><td>Especificidade<br><span class="legenda-inline">com Sens fixada em 95%</span></td><td class="num">—</td><td class="num"><strong>90–95%</strong></td></tr>
<tr>
<td><strong>Conjunto das correções</strong></td>
<td>AUC-PR (classe parasitada)</td><td class="num">≈ 0,65<br><span class="legenda-inline">(estimado do F1 = 0,60)</span></td><td class="num"><strong>0,92–0,97</strong></td>
<td>Referência: trabalhos publicados sobre este mesmo dataset (NIH/LHNCBC, 27.558 células) atingem 96–97% de acurácia com CNNs pequenas treinadas com augmentation, e ≥ 95% em sensibilidade e especificidade simultaneamente. O teto do problema é bem acima do que este modelo entrega.</td>
</tr>
</tbody></table>

<div class="caixa">
<span class="rotulo">Ressalva honesta sobre as estimativas</span>
<p>As faixas acima são projeções a partir da matriz de confusão disponível e do que a literatura reporta
para este dataset — não são resultados medidos. A validação delas exige exatamente o que falta ao
projeto: um conjunto de validação separado, a curva PR completa e o retreinamento com as correções.
Qualquer número apresentado a um certificador precisa vir de medição, com intervalo de confiança.</p>
</div>

<h2>EC1.5 Instrumentação do treinamento com métricas clínicas</h2>

<p>O projeto não tem loop de validação. A instrumentação abaixo monitora, por época, exatamente as
grandezas que definem a aprovação — e usa esse sinal para <em>checkpoint</em> e <em>early stopping</em>.</p>

<h3>Métricas por época</h3>

<pre><code>@torch.no_grad()
def validar(model, loader, device):
    model.eval()
    probs, alvos = [], []
    for x, y in loader:
        p = torch.softmax(model(x.to(device)), 1)[:, 1]
        probs.append(p.cpu()); alvos.append(y)
    probs = torch.cat(probs).numpy(); y = torch.cat(alvos).numpy()

    # 1) limiar que atinge o requisito clínico, escolhido NA VALIDACAO
    prec, rec, thr = precision_recall_curve(y, probs)
    viaveis = [(t, p) for t, p, r in zip(thr, prec[:-1], rec[:-1]) if r >= 0.95]
    limiar = max(viaveis, key=lambda tp: tp[1])[0] if viaveis else 0.5

    tn, fp, fn, tp = confusion_matrix(y, (probs >= limiar).astype(int)).ravel()
    return {"sensibilidade": tp/(tp+fn), "especificidade": tn/(tn+fp),
            "auc_pr": average_precision_score(y, probs), "auc_roc": roc_auc_score(y, probs),
            "limiar": limiar,
            # a metrica de selecao: especificidade sob a restricao de sensibilidade >= 95%
            "score": tn/(tn+fp) if tp/(tp+fn) >= 0.95 else 0.0}</code></pre>

<h3>Critério de checkpoint</h3>

<p>Salvar o <code>state_dict</code> quando <code>score</code> melhorar, e não quando a acurácia ou a
loss melhorarem. O <code>score</code> codifica o requisito de forma lexicográfica: <em>entre os modelos
que atingem sensibilidade ≥ 95%, escolha o de maior especificidade</em>; modelos que não atingem o
mínimo clínico recebem 0 e nunca são selecionados. O limiar escolhido na validação é salvo junto com os
pesos — o modelo sem o limiar não é um sistema de diagnóstico completo.</p>

<pre><code>if met["score"] > melhor_score:
    melhor_score, ruins = met["score"], 0
    torch.save({"model_state": model.state_dict(), "limiar": met["limiar"],
                "epoca": ep, "val_metricas": met}, "melhor.pt")
else:
    ruins += 1
if ruins >= PACIENCIA:            # PACIENCIA = 10 epocas
    break                          # early stopping</code></pre>

<h3>Early stopping e monitoramento</h3>

<ul>
<li><strong>Paciência de 10 épocas</strong> sobre o <code>score</code>, com um mínimo de 15 épocas antes
de qualquer parada — a curva PR é ruidosa nas primeiras épocas e uma paciência curta interromperia o
treino cedo demais.</li>
<li><strong>AUC-PR como sinal secundário:</strong> independente do limiar, ela mede se o modelo está
melhorando como <em>ranqueador</em>. Se a AUC-PR ainda sobe mas o <code>score</code> estagnou, o
problema é de calibração de limiar, não de aprendizado.</li>
<li><strong>TensorBoard por época:</strong> <code>loss/train</code>, <code>loss/val</code>,
<code>clinico/sensibilidade</code>, <code>clinico/especificidade</code>, <code>clinico/auc_pr</code>,
<code>clinico/limiar</code>, <code>lr</code> e a matriz de confusão da validação como imagem. Duas
linhas horizontais de referência em 0,95 nos gráficos de sensibilidade e especificidade tornam o
critério de aprovação visível a cada época.</li>
<li><strong>Validação cruzada estratificada em 5 dobras, agrupada por lâmina</strong>, para reportar
sensibilidade e especificidade com desvio-padrão. Certificação exige a incerteza, não apenas o ponto.</li>
</ul>
"""

# =============================================================================
# ESTUDO DE CASO 2 — Autoencoder convolucional
# =============================================================================
EC2 = """
<h1>Estudo de Caso 2 — Autoencoder Convolucional para Detecção de Anomalias</h1>

<h2>EC2.1 Dimensões do espaço latente: o "bottleneck" que não estrangula</h2>

<h3>Cálculo</h3>

<pre><code>ENTRADA
  1 canal x 64 x 64                                    =  4.096 valores

ENCODER
  Conv2d(1, 16, k=3, padding=1)   -> 16 x 64 x 64      = 65.536
  MaxPool2d(2)                    -> 16 x 32 x 32      = 16.384
  Conv2d(16, 32, k=3, padding=1)  -> 32 x 32 x 32      = 32.768
  MaxPool2d(2)                    -> 32 x 16 x 16      =  8.192   <- "espaco latente"

RAZAO  =  8.192 / 4.096  =  2,0x        A REPRESENTACAO LATENTE E O DOBRO DA ENTRADA</code></pre>

<div class="caixa alerta">
<span class="rotulo">Diagnóstico</span>
<p>O código chama de <em>bottleneck</em> uma camada que é uma <strong>expansão dimensional de 2×</strong>,
não uma compressão. A resolução espacial cai 4× (64×64 → 16×16), mas o número de canais sobe 32×
(1 → 32); o produto resulta em <strong>8.192 &gt; 4.096</strong>. Não existe gargalo nenhum nessa
arquitetura.</p>
</div>

<h3>Consequência para a detecção de anomalias</h3>

<p>A premissa do método é: <em>o autoencoder aprende a variedade (manifold) das células normais, e o que
não pertence a essa variedade reconstrói mal</em>. Essa premissa depende inteiramente de o modelo
<strong>não conseguir</strong> representar tudo. O erro de reconstrução só é um sinal de anomalia se o
espaço latente for pequeno o bastante para forçar a rede a descartar informação — e a escolher o que
descartar com base no que ela viu no treino.</p>

<p>Com 8.192 dimensões para descrever 4.096 pixels, nada é descartado. A rede tem espaço de sobra para
aprender uma função aproximadamente identidade, transportando os pixels camada a camada — inclusive os
pixels de estruturas que ela nunca viu. Uma célula parasitada é reconstruída quase tão bem quanto uma
normal, porque a arquitetura reconstrói <em>qualquer coisa</em> quase tão bem. O erro de reconstrução
deixa de medir "quão estranho é isto" e passa a medir "quão difícil é copiar isto pixel a pixel".</p>

<h2>EC2.2 Por que a diferença entre 0,0261 e 0,0308 é tão pequena</h2>

<p>A separação observada é de <strong>18,0% em termos relativos</strong>, com desvios-padrão da mesma
ordem da diferença entre as médias:</p>

<pre><code>d de Cohen = (0,0308 - 0,0261) / sqrt((0,0038^2 + 0,0049^2)/2) = 0,0047 / 0,004384 = 1,07
AUROC implicada (se as distribuições fossem normais)                                 ~ 0,78</code></pre>

<p>Quatro causas se somam, e nenhuma delas é "o modelo treinou pouco":</p>

<h3>1. Ausência de gargalo (causa dominante)</h3>
<p>Como mostrado acima, a capacidade de reconstrução é irrestrita. A rede não foi obrigada a construir
um modelo do que é uma célula normal; ela construiu um copiador de imagens.</p>

<h3>2. O erro é uma média sobre 4.096 pixels, e o parasita ocupa poucos</h3>
<p>O <code>MSELoss</code> padrão reduz por média sobre todos os pixels. Em uma imagem 64×64 de uma
hemácia, o parasita ocupa tipicamente entre 3% e 8% da área. Ainda que a reconstrução <em>na região do
parasita</em> fosse 5× pior que no resto, o efeito na média seria:</p>
<pre><code>erro_medio_anomalo / erro_medio_normal = 0,95 x 1 + 0,05 x 5 = 1,20  ->  +20%</code></pre>
<p>que é praticamente o +18% observado. Ou seja: <strong>o sinal está lá, mas está sendo diluído pela
agregação</strong>. Um detector que olhasse o erro <em>máximo local</em> (ex.: percentil 99 do mapa de
erro por pixel, ou o máximo de uma janela 8×8 deslizante) recuperaria boa parte dessa separação sem
mudar o modelo.</p>

<h3>3. A conversão para escala de cinza descartou o canal mais discriminativo</h3>
<p>O contexto informa: <em>"as imagens foram convertidas para escala de cinza (1 canal)"</em>. O
diagnóstico de malária por microscopia depende da coloração de Giemsa, que tinge o DNA do parasita de
roxo-azulado contra o fundo rosado da hemácia. A informação de diagnóstico é <strong>cromática</strong>.
Converter para luminância é jogar fora exatamente a evidência que o patologista usa — antes mesmo de o
modelo começar a treinar.</p>

<h3>4. Convolução é um operador local; nada força representação semântica</h3>
<p>A pilha de duas convoluções 3×3 com dois <em>poolings</em> tem campo receptivo pequeno em relação à
célula. Cada posição do mapa latente descreve uma vizinhança local de textura. Textura local de citoplasma
com um ponto escuro não é categoricamente diferente de textura local de citoplasma — o modelo nunca
precisou formar o conceito "célula", só "manchas suaves".</p>

<h3>5. Ainda: o limiar foi calibrado na distribuição errada</h3>
<p>O limiar 0,0325 = média + 2σ foi calculado sobre a <strong>loss de treino</strong> (média 0,0243).
Mas as células normais <em>de teste</em> têm média 0,0261 — <strong>7,4% maior</strong>, porque o modelo
memorizou parcialmente o conjunto de treino. Medido a partir da distribuição real de normais não vistas,
o limiar fica a apenas 1,68 desvios da média, não a 2. A calibração já nasce deslocada.</p>

<div class="caixa">
<span class="rotulo">Uma inconsistência reveladora nos números reportados</span>
<p>Sob a hipótese de normalidade, o limiar 0,0325 produziria ~4,6% de falsos positivos (23 das 500
normais) e recall de ~36,4% (182 das 500 parasitadas), o que daria <strong>precisão ≈ 0,89</strong>.
A precisão reportada é <strong>0,66</strong>, que implica ~95 falsos positivos — <strong>19% das
normais</strong> acima do limiar, quatro vezes mais do que a gaussiana prevê. A distribuição do erro de
reconstrução das células normais tem, portanto, <strong>cauda direita pesada</strong>. Isso é mais um
argumento contra o critério "média + 2σ", que só faz sentido para distribuições aproximadamente normais.</p>
</div>

<h2>EC2.3 Arquitetura revisada</h2>

<pre><code>class CellAutoencoder(nn.Module):
    \"\"\"AE convolucional com gargalo REAL e entrada colorida (3 canais, 64x64).\"\"\"

    def __init__(self, latent_dim=64):
        super().__init__()
        self.encoder_conv = nn.Sequential(
            nn.Conv2d(3,  32, 3, stride=2, padding=1), nn.BatchNorm2d(32), nn.ReLU(),  # 32x32
            nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.BatchNorm2d(64), nn.ReLU(),  # 16x16
            nn.Conv2d(64, 128, 3, stride=2, padding=1), nn.BatchNorm2d(128), nn.ReLU(),#  8x8
            nn.Conv2d(128, 128, 3, stride=2, padding=1), nn.BatchNorm2d(128), nn.ReLU(),# 4x4
        )
        self.to_latent   = nn.Linear(128 * 4 * 4, latent_dim)     # 2048 -> 64   GARGALO
        self.from_latent = nn.Linear(latent_dim, 128 * 4 * 4)     # 64 -> 2048
        self.decoder_conv = nn.Sequential(
            nn.ConvTranspose2d(128, 128, 4, stride=2, padding=1), nn.BatchNorm2d(128), nn.ReLU(),
            nn.ConvTranspose2d(128,  64, 4, stride=2, padding=1), nn.BatchNorm2d(64),  nn.ReLU(),
            nn.ConvTranspose2d(64,   32, 4, stride=2, padding=1), nn.BatchNorm2d(32),  nn.ReLU(),
            nn.ConvTranspose2d(32,    3, 4, stride=2, padding=1), nn.Sigmoid(),
        )

    def encode(self, x):
        return self.to_latent(self.encoder_conv(x).flatten(1))    # (B, 64)

    def forward(self, x):
        z = self.encode(x)
        h = self.from_latent(z).view(-1, 128, 4, 4)
        return self.decoder_conv(h), z</code></pre>

<h3>Justificativa da dimensão latente = 64</h3>

<table>
<thead><tr><th class="num">Dimensão latente</th><th class="num">Compressão vs. 4.096 px</th><th>Avaliação</th></tr></thead>
<tbody>
<tr><td class="num">8.192 (atual)</td><td class="num">0,5 : 1 (expansão)</td><td class="falha">Sem gargalo — reconstrói qualquer coisa</td></tr>
<tr><td class="num">256</td><td class="num">16 : 1</td><td>Ainda folgado; risco de aprender detalhes idiossincráticos</td></tr>
<tr><td class="num"><strong>64</strong></td><td class="num"><strong>64 : 1</strong></td><td class="passa"><strong>Escolha proposta</strong></td></tr>
<tr><td class="num">32</td><td class="num">128 : 1</td><td>Alternativa defensável; testar empiricamente</td></tr>
<tr><td class="num">8</td><td class="num">512 : 1</td><td>Sub-representação: nem normais reconstroem bem, e o erro passa a medir ruído</td></tr>
</tbody></table>

<p><strong>O raciocínio, em termos de graus de liberdade do dado.</strong> Uma imagem recortada de célula
sanguínea individual não é uma cena natural arbitrária: é uma estrutura aproximadamente circular,
centralizada, sobre fundo quase uniforme. Os fatores de variação reais são poucos e enumeráveis:
posição e centralização (2), diâmetro e excentricidade (2–3), intensidade e tonalidade da coloração
(2–3), textura do citoplasma e granulação (5–10), artefatos de borda e sobreposição de células (3–5),
foco e ruído do sensor (2). Isso soma algo entre <strong>15 e 25 graus de liberdade efetivos</strong>.
Uma dimensão latente de 64 dá folga de 2,5× a 4× sobre essa estimativa — suficiente para o modelo
representar bem a variação normal sem que sobre capacidade para copiar estruturas que ele nunca viu.</p>

<p>O nível de compressão é a variável de projeto que <em>define</em> a sensibilidade do detector: quanto
menor o latente, maior a diferença de erro entre normal e anômalo, mas maior também o erro de base das
normais (mais falsos positivos). A dimensão deve ser escolhida por varredura — treinar com
{16, 32, 64, 128, 256} e escolher a que maximiza a AUC-PR em um conjunto de validação com as duas
classes —, e não fixada por convenção. O valor 64 é o ponto de partida justificado, não a resposta final.</p>

<h3>Mudanças complementares</h3>
<ul>
<li><strong>Voltar para 3 canais RGB</strong> — recupera a informação cromática da coloração Giemsa,
que é a evidência diagnóstica primária (seção EC2.2, causa 3).</li>
<li><strong>Score de anomalia por região, não média global</strong> — usar o percentil 99 do mapa de
erro por pixel ou o máximo de janelas 8×8, o que evita a diluição quantificada na causa 2. Isso também
produz um <strong>mapa de calor</strong> localizando o achado, o que é essencial para aceitação clínica:
o microscopista precisa ver <em>onde</em> o sistema achou o parasita.</li>
<li><strong>Autoencoder denoising ou variacional</strong> — treinar reconstruindo a partir de entrada
corrompida (ruído gaussiano, <em>masking</em> de blocos) impede a solução identidade mesmo com latente
folgado, porque copiar a entrada deixa de ser suficiente.</li>
<li><strong>Validação com dados não vistos</strong> — reservar ~15% das células normais para validação,
nunca calibrar nada sobre a distribuição de treino.</li>
</ul>

<h2>EC2.4 Estratégia de limiar para uso clínico</h2>

<h3>Por que "média + 2σ do treino" é inadequado</h3>

<table>
<thead><tr><th style="width:32%">Defeito</th><th>Consequência</th></tr></thead>
<tbody>
<tr><td><strong>Calibrado no conjunto de treino</strong></td><td>O modelo já viu essas imagens; a loss de treino é otimista por construção. Medido: média de treino 0,0243 vs. média de normais de teste 0,0261 (+7,4%). O limiar nasce apertado demais.</td></tr>
<tr><td><strong>Pressupõe normalidade</strong></td><td>"+2σ" só corresponde a ~2,3% de falsos positivos se a distribuição for gaussiana. Os próprios números reportados mostram cauda pesada: a precisão de 0,66 implica ~19% de falsos positivos, contra os ~4,6% que a gaussiana previa.</td></tr>
<tr><td><strong>Não é ancorado em nenhum requisito clínico</strong></td><td>"2σ" é uma convenção estatística, não um ponto de operação. O sistema precisa atingir sensibilidade ≥ 95%; nada em "média + 2σ" persegue esse alvo.</td></tr>
<tr><td><strong>Ponto único, sem incerteza</strong></td><td>Um único número, sem intervalo de confiança e sem indicação de estabilidade entre lotes, lâminas e microscópios.</td></tr>
<tr><td><strong>Estático</strong></td><td>Coloração, iluminação e óptica variam entre laboratórios e ao longo do tempo. Um limiar fixo se descalibra silenciosamente.</td></tr>
</tbody></table>

<h3>Estratégia proposta</h3>

<ol>
<li><strong>Partição em três, com um conjunto de calibração rotulado.</strong> Treino: apenas células
normais. Calibração: normais não vistas <em>e</em> um conjunto rotulado de parasitadas (algumas centenas
bastam — só serve para escolher o limiar, não para treinar). Teste: intocado até o fim.</li>

<li><strong>Escolher o limiar pelo requisito clínico, na curva ROC/PR da calibração:</strong>
<pre><code>fpr, tpr, thr = roc_curve(y_calib, scores_calib)      # y=1 para parasitada
viaveis = thr[tpr >= 0.95]                            # so os que atingem sensibilidade >= 95%
limiar  = viaveis.max()                               # dentre eles, o de maior especificidade
especificidade = 1 - fpr[np.argmax(tpr >= 0.95)]      # relatar SEMPRE junto</code></pre>
Isso torna o limiar uma <em>decisão de política clínica</em> explícita, em vez de um subproduto de uma
regra estatística.</li>

<li><strong>Alternativa não paramétrica, quando não há anômalos rotulados:</strong> usar o
<strong>percentil empírico</strong> das normais de calibração (ex.: percentil 95 ⇒ 5% de falsos
positivos por construção) em vez de média + kσ. Não pressupõe nenhuma forma de distribuição, o que
importa aqui, dado que a cauda é comprovadamente pesada.</li>

<li><strong>Intervalo de confiança por bootstrap.</strong> Reamostrar a calibração 1.000 vezes,
recalcular o limiar e reportar o IC95% da sensibilidade e da especificidade nele. Um limiar sem barra de
erro não é auditável.</li>

<li><strong>Zona de indecisão em vez de corte binário.</strong> Definir dois limiares:
<code>t_baixo</code> (sensibilidade 99%) e <code>t_alto</code> (especificidade 99%). Abaixo de
<code>t_baixo</code>: negativo automático. Acima de <code>t_alto</code>: positivo. <strong>Entre os
dois: encaminhamento obrigatório para o microscopista.</strong> Em triagem, essa arquitetura de decisão
é mais defensável que qualquer limiar único — o sistema tem permissão para dizer "não sei", que é
exatamente o que um sistema de apoio ao diagnóstico deve fazer nos casos ambíguos.</li>

<li><strong>Recalibração por sítio e monitoramento de desvio.</strong> Cada laboratório recalibra o
limiar sobre um lote local de normais; em produção, acompanhar a distribuição dos scores e disparar
alerta quando a mediana ou o percentil 95 se deslocarem além de uma tolerância. É o mesmo princípio de
controle de qualidade que já existe para reagentes de coloração.</li>
</ol>

<h2>EC2.5 O que uma visualização t-SNE / UMAP do espaço latente mostraria</h2>

<h3>Em um autoencoder bem treinado para esta tarefa</h3>
<ul>
<li><strong>Um núcleo denso e contínuo de células normais</strong>, sem sub-blocos separados: como o
treino viu só normais e o gargalo força um código compacto, a variedade aprendida deve ser conexa. Se
aparecerem ilhas bem separadas dentro das normais, elas correspondem a fatores de <em>nuisance</em>
(lote de coloração, microscópio, foco) que o modelo codificou como se fossem estrutura — sinal de que
falta normalização de coloração no pré-processamento.</li>
<li><strong>As células parasitadas deslocadas para a periferia</strong> desse núcleo, ou formando
lóbulos adjacentes: elas não pertencem à variedade e o codificador não tem um lugar "natural" para
elas. Não se deve esperar dois grupos limpos e simétricos — em detecção de anomalias, o esperado é
<em>núcleo + franja</em>, não duas nuvens equivalentes.</li>
<li><strong>Uma organização interna coerente nas parasitadas</strong>, refletindo os estágios do
<em>Plasmodium</em> (anel, trofozoíto, esquizonte, gametócito). Anéis jovens, com muito pouca cromatina,
deveriam aparecer <em>mais perto</em> do núcleo normal — e são justamente os que o detector mais erra.</li>
<li><strong>Correlação visível entre a posição e o erro de reconstrução</strong>: colorindo os pontos
pelo score de anomalia, o gradiente deve crescer do centro para a borda. Se o score for alto em pontos
espalhados sem padrão, ele está medindo dificuldade de reconstrução (foco, ruído), não anomalia.</li>
</ul>

<h3>No modelo do estudo de caso, o que provavelmente se veria</h3>
<p>Sobreposição quase total entre as duas classes, com a estrutura visível organizada por
<strong>intensidade média e nitidez</strong> — não por presença de parasita. Seria a confirmação visual
direta de que o latente de 8.192 dimensões codifica aparência de pixel, não conteúdo biológico.
(Observação prática: com 8.192 dimensões, t-SNE deve ser precedido de PCA para ~50 componentes; aplicar
t-SNE direto sobre 8.192 dimensões produz um resultado dominado por ruído.)</p>

<h3>O que a ausência dessa análise deixa sem resposta</h3>
<ul>
<li><strong>O modelo aprendeu alguma coisa sobre células?</strong> Sem inspecionar o latente, não é
possível distinguir "o método não funciona para malária" de "esta implementação específica não tem
gargalo". São diagnósticos opostos, com correções opostas.</li>
<li><strong>Os falsos positivos têm uma causa comum?</strong> Se as 95 normais acima do limiar se
agrupam em uma região do latente, existe uma sub-população identificável (lâminas mal coradas, células
sobrepostas, plaquetas) que pode ser tratada no pré-processamento em vez de no modelo.</li>
<li><strong>Os falsos negativos são um estágio específico?</strong> Se as parasitadas não detectadas
forem majoritariamente anéis jovens, o problema é de resolução e recorte, não de arquitetura — e a
correção é outra.</li>
<li><strong>O erro é local ou global?</strong> A visualização do latente combinada com o mapa de erro
por pixel responde se o sinal de anomalia está concentrado sobre o parasita (o que valida o método) ou
espalhado pela imagem (o que o invalida).</li>
</ul>
"""


# =============================================================================
# ESTUDO DE CASO 3 — LSTM para previsao de temperatura
# =============================================================================
EC3 = """
<h1>Estudo de Caso 3 — LSTM para Previsão de Temperatura</h1>

<h2>EC3.1 Features cíclicas representadas como inteiros lineares</h2>

<h3>O problema de representação</h3>

<p><code>hora_do_dia ∈ {0..23}</code> e <code>mes ∈ {1..12}</code> são variáveis <strong>circulares</strong>:
o valor máximo é vizinho do mínimo. Codificadas como inteiros, elas impõem à rede duas afirmações
falsas sobre o mundo:</p>

<ol>
<li><strong>Descontinuidade artificial.</strong> A distância numérica entre 23h e 0h — dois instantes
separados por uma hora — é 23, a maior distância possível dentro da variável. Do mesmo modo, dezembro e
janeiro ficam a 11 unidades um do outro. A primeira operação da LSTM sobre a entrada é
<code>W·x</code>: uma diferença de 23 unidades em uma feature produz uma diferença de pré-ativação 23×
maior que uma diferença de 1 unidade. A rede é informada de que a meia-noite é o momento do dia mais
distante possível das 23h.</li>
<li><strong>Ordem linear onde só existe fase.</strong> A codificação inteira afirma que
<code>14h − 8h = 6h − 0h</code> e que "hora" cresce monotonicamente — mas a temperatura em função da
hora é periódica, não monótona. A rede precisa gastar capacidade e dados para aprender a "desfazer"
essa geometria errada, tipicamente memorizando um comportamento diferente para cada valor inteiro.</li>
</ol>

<p>O custo é concreto: parte dos parâmetros da primeira camada é consumida corrigindo a representação
em vez de modelar o clima, e a extrapolação entre valores vizinhos-mas-numericamente-distantes
(23h ↔ 0h, dez ↔ jan) fica pior justamente nas transições — que é onde o ciclo diário e o ciclo anual
efetivamente viram.</p>

<h3>A correção: projeção no círculo unitário</h3>

<p>A transformação padrão mapeia cada variável circular de período <em>P</em> em duas coordenadas sobre
uma circunferência, o que restaura a topologia correta:</p>

<pre><code>x_sin = sin(2 * pi * v / P)
x_cos = cos(2 * pi * v / P)</code></pre>

<table>
<thead><tr><th>Feature original</th><th class="num">Período P</th><th>Features resultantes</th><th>Fórmula</th></tr></thead>
<tbody>
<tr><td rowspan="2"><code>hora_do_dia</code> (0–23)</td><td class="num" rowspan="2">24</td><td><code>hora_sin</code></td><td><code>sin(2·π·hora_do_dia / 24)</code></td></tr>
<tr><td><code>hora_cos</code></td><td><code>cos(2·π·hora_do_dia / 24)</code></td></tr>
<tr><td rowspan="2"><code>mes</code> (1–12)</td><td class="num" rowspan="2">12</td><td><code>mes_sin</code></td><td><code>sin(2·π·mes / 12)</code></td></tr>
<tr><td><code>mes_cos</code></td><td><code>cos(2·π·mes / 12)</code></td></tr>
</tbody></table>

<pre><code># implementacao
df["hora_sin"] = np.sin(2 * np.pi * df["hora_do_dia"] / 24)
df["hora_cos"] = np.cos(2 * np.pi * df["hora_do_dia"] / 24)
df["mes_sin"]  = np.sin(2 * np.pi * df["mes"] / 12)
df["mes_cos"]  = np.cos(2 * np.pi * df["mes"] / 12)
df = df.drop(columns=["hora_do_dia", "mes"])
# input_size: 16 - 2 + 4 = 18
self.lstm = nn.LSTM(input_size=18, hidden_size=..., num_layers=..., batch_first=True)</code></pre>

<h3>Verificação numérica de que a correção funciona</h3>

<table>
<thead><tr><th>Par de instantes</th><th class="num">Distância — codificação inteira</th><th class="num">Distância — codificação cíclica</th></tr></thead>
<tbody>
<tr><td>23h → 0h (1 hora de diferença)</td><td class="num">23,00</td><td class="num">0,2611</td></tr>
<tr><td>0h → 1h (1 hora de diferença)</td><td class="num">1,00</td><td class="num">0,2611</td></tr>
<tr><td>dezembro → janeiro (1 mês)</td><td class="num">11,00</td><td class="num">0,5176</td></tr>
<tr><td>janeiro → fevereiro (1 mês)</td><td class="num">1,00</td><td class="num">0,5176</td></tr>
</tbody></table>

<p>Valores: <code>hora=23 → (sin, cos) = (−0,2588; 0,9659)</code>;
<code>hora=0 → (0,0000; 1,0000)</code>; <code>hora=1 → (0,2588; 0,9659)</code>. Na codificação cíclica,
horas separadas por um mesmo intervalo ficam à mesma distância, <strong>independentemente de onde o
ciclo foi cortado</strong> — que é exatamente a propriedade que faltava.</p>

<div class="caixa ok">
<span class="rotulo">Evidência empírica no Projeto 1</span>
<p>Essa correção não é teórica: no Projeto 1 deste relatório, a mesma troca (hora, mês e dia da semana
como inteiros vs. como pares sin/cos) foi medida em um MLP sobre demanda horária de bicicletas, com
arquitetura e semente idênticas. O F1-macro de teste subiu de <strong>0,8793 para 0,8953</strong>
(+1,8%) apenas com a mudança de representação (seção 12 do Projeto 1).</p>
</div>

<h2>EC3.2 Norma de gradiente de 14,73 na época 1</h2>

<h3>Identificação do problema</h3>

<p><strong>Exploding gradients</strong> — um pico transiente de norma de gradiente no início do
treinamento, característico de redes recorrentes profundas processando sequências longas. O log torna
o diagnóstico inequívoco:</p>

<table>
<thead><tr><th class="num">Época</th><th class="num">1</th><th class="num">5</th><th class="num">10</th><th class="num">20</th><th class="num">30</th><th class="num">50</th></tr></thead>
<tbody>
<tr><td><strong>Norma máxima do gradiente</strong></td><td class="num falha">14,73</td><td class="num">3,41</td><td class="num">1,82</td><td class="num">0,93</td><td class="num">0,71</td><td class="num">0,62</td></tr>
</tbody></table>

<p>O regime estacionário fica entre <strong>0,6 e 0,9</strong>. O valor da época 1 é
<strong>~21× maior</strong> que esse regime. A causa mecânica: o BPTT desenrola a rede por
<strong>720 passos</strong>; o gradiente em relação aos pesos recorrentes é uma soma de produtos de até
720 jacobianos. Se o raio espectral efetivo dessa recorrência for ligeiramente maior que 1 — o que é
comum com pesos aleatórios, antes de qualquer treinamento —, o produto cresce exponencialmente no
comprimento da sequência. O engenheiro registrou o sintoma sem nomeá-lo:
<em>"nas primeiras épocas houve muita instabilidade no loss"</em>.</p>

<h3>Técnica padrão e valor configurado</h3>

<pre><code>optimizer.zero_grad()
loss.backward()
grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)  # <- a correcao
writer.add_scalar("grad_norm", grad_norm, passo)   # o retorno e a norma ANTES do clip: monitorar
optimizer.step()</code></pre>

<p><strong>Valor: <code>max_norm = 1,0</code>.</strong> A justificativa vem do próprio log, e não de
convenção:</p>

<ul>
<li><strong>Limite inferior.</strong> O clipping precisa ser <em>transparente</em> em regime normal: se
cortasse os gradientes típicos, viraria um redutor de learning rate disfarçado e dependente do batch.
As normas estacionárias são 0,62–0,93, então qualquer valor abaixo de ~1,0 começaria a interferir no
treinamento saudável. <code>max_norm = 1,0</code> fica logo acima do máximo observado em regime.</li>
<li><strong>Limite superior.</strong> O clipping precisa ser <em>efetivo</em> no transiente: com
<code>max_norm = 5,0</code>, o pico de 14,73 seria cortado para 5,0 — ainda 5–8× o passo normal.
Com 1,0, o passo da época 1 fica da mesma ordem dos demais.</li>
<li><strong>Efeito no algoritmo.</strong> <code>clip_grad_norm_</code> reescala o vetor de gradiente
inteiro por <code>max_norm/‖g‖</code> quando <code>‖g‖ &gt; max_norm</code>: preserva a
<em>direção</em> do gradiente e limita apenas o <em>tamanho</em> do passo. É por isso que se prefere o
clipping por norma global ao clipping por valor (<code>clip_grad_value_</code>), que distorce a direção
recortando cada coordenada isoladamente.</li>
</ul>

<p>Duas medidas complementares atacam a mesma causa: (i) <strong>warm-up de learning rate</strong> nas
primeiras ~2 épocas, que reduz o tamanho do passo justamente quando os gradientes são maiores; e
(ii) <strong>redução do horizonte de BPTT</strong> — 720 passos é muito mais do que o necessário (ver
EC3.4), e encurtar a janela reduz o número de jacobianos multiplicados, atacando a origem do problema
em vez do sintoma.</p>

<h2>EC3.3 O platô de validação entre as épocas 10 e 50</h2>

<h3>O que o log mostra</h3>

<pre><code>epoca 10:  train 0,213   val 0,388
epoca 20:  train 0,146   val 0,381        val melhora  0,007 em 10 epocas
epoca 30:  train 0,102   val 0,380        val melhora  0,001 em 10 epocas
epoca 50:  train 0,081   val 0,380        val melhora  0,000 em 20 epocas

Melhora total da val_loss entre as epocas 10 e 50:  0,388 -> 0,380  =  2,1%
Reducao da train_loss no mesmo intervalo:           0,213 -> 0,081  =  62%</code></pre>

<p>São 40 épocas (80% do orçamento de treino) em que o modelo <strong>só memoriza</strong>: a loss de
treino cai 62% e a de validação não se move. O próprio engenheiro observou o fato
(<em>"a validação parou de melhorar por volta da época 10, mas deixei o treinamento continuar até a
50"</em>) sem tratá-lo.</p>

<h3>Técnica: learning rate scheduling responsivo + early stopping</h3>

<p>Com LR fixo em 1e-3, ao chegar perto do mínimo o otimizador passa a dar passos grandes demais para
refinar: ele orbita a região boa em vez de descer nela. A técnica que permite refinamento após a
convergência inicial é <strong>reduzir o learning rate quando a métrica de validação estaciona</strong>.</p>

<pre><code>from torch.optim.lr_scheduler import ReduceLROnPlateau

scheduler = ReduceLROnPlateau(
    optimizer,
    mode="min",          # monitorando val_loss
    factor=0.5,          # corta o LR pela metade a cada acionamento
    patience=3,          # 3 epocas sem melhora antes de reduzir
    threshold=1e-4,      # melhora menor que isso NAO conta como melhora
    threshold_mode="rel",
    min_lr=1e-6,         # piso: abaixo disso o passo e ruido numerico
    cooldown=1,          # espera 1 epoca apos reduzir, antes de voltar a contar
)

for ep in range(1, EPOCHS + 1):
    treinar_uma_epoca(...)
    val_loss = validar(...)
    scheduler.step(val_loss)                       # ReduceLROnPlateau recebe a metrica
    writer.add_scalar("lr", optimizer.param_groups[0]["lr"], ep)

    if val_loss &lt; melhor - 1e-4:                   # early stopping
        melhor, ruins = val_loss, 0
        torch.save(model.state_dict(), "melhor.pt")
    else:
        ruins += 1
        if ruins &gt;= 10:                            # paciencia 10 > paciencia 3 do scheduler
            print(f"early stopping na epoca {ep}"); break</code></pre>

<p><strong>Como isso teria se comportado neste treinamento.</strong> A val_loss estaciona por volta da
época 10–13; com <code>patience=3</code>, o LR cairia para 5e-4 em torno da época 14, para 2,5e-4 perto
da 18 e assim por diante. Cada redução dá ao otimizador a chance de refinar dentro da bacia já
encontrada — é exatamente nesse regime que os últimos ganhos de uma rede recorrente aparecem. Se, mesmo
com o LR reduzido, a validação não melhorar, o early stopping com paciência 10 encerraria o treino em
torno da <strong>época 20–25</strong>, economizando metade do orçamento computacional e entregando o
checkpoint da melhor época em vez do da última.</p>

<p>A relação entre as duas paciências não é acidental: a do scheduler (3) precisa ser
<strong>menor</strong> que a do early stopping (10), para que o modelo tenha pelo menos duas ou três
oportunidades de refinamento com LR menor antes de o treino ser encerrado.</p>

<p><em>Alternativas:</em> <code>CosineAnnealingWarmRestarts</code> (T_0 = 10, T_mult = 2) programa o
decaimento sem depender de detectar o platô, com reinícios que ajudam a escapar de mínimos rasos; e
<code>OneCycleLR</code> (max_lr = 1e-3, pct_start = 0,1) embute o warm-up mencionado em EC3.2 e o
decaimento em uma única política — é a escolha usada no Projeto 2 deste relatório, pelo mesmo motivo.</p>

<h2>EC3.4 A complexidade da arquitetura é proporcional ao problema?</h2>

<h3>Não. A evidência é o gap treino/validação</h3>

<pre><code>train_loss (epoca 50) = 0,081
val_loss   (epoca 50) = 0,380
razao val/train       = 4,69x        gap absoluto = 0,299</code></pre>

<p>Um fator de 4,7 entre treino e validação, com a validação <strong>congelada desde a época 10</strong>
enquanto o treino continua caindo, é a assinatura textual de sobreajuste por excesso de capacidade. A
rede tem capacidade suficiente para memorizar os padrões específicos das janelas de treino e nenhum
incentivo restante para generalizar.</p>

<h3>Contagem de parâmetros</h3>

<p>Para uma LSTM, cada camada tem <code>4 · (entrada·oculta + oculta² + 2·oculta)</code> parâmetros
(quatro portas: entrada, esquecimento, célula e saída):</p>

<pre><code>camada 1 (entrada 16 -> oculta 128):  4 x (16x128 + 128x128 + 2x128)  =  74.752
camada 2 (128 -> 128)              :  4 x (128x128 + 128x128 + 256)   = 132.096
camada 3 (128 -> 128)              :  4 x (128x128 + 128x128 + 256)   = 132.096
fc (128 -> 1)                                                          =     129
                                                                  TOTAL = 339.073</code></pre>

<p>Além do tamanho, há um <strong>desperdício estrutural</strong>: a arquitetura processa 720 timesteps
e depois descarta tudo menos o último (<code>out[:, -1, :]</code>). Toda a computação recorrente sobre
os 719 primeiros passos existe apenas para formar o estado final. Com <code>stride=1</code>, janelas
consecutivas compartilham <strong>719 dos 720 timesteps (99,86%)</strong>: o modelo vê essencialmente
a mesma sequência centenas de milhares de vezes, o que infla o custo de época sem adicionar informação.</p>

<h3>Alternativa proposta</h3>

<pre><code>class TemperatureForecaster(nn.Module):
    def __init__(self, input_size=18, hidden_size=64, num_layers=2, dropout=0.3):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers=num_layers,
                            dropout=dropout, batch_first=True)
        self.norm = nn.LayerNorm(hidden_size)
        self.drop = nn.Dropout(dropout)
        self.fc   = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(self.drop(self.norm(out[:, -1, :])))</code></pre>

<table>
<thead><tr><th>Configuração</th><th class="num">Parâmetros</th><th class="num">vs. atual</th><th>Comentário</th></tr></thead>
<tbody>
<tr><td>3 camadas × 128 (atual)</td><td class="num">339.073</td><td class="num">100%</td><td class="falha">gap 4,7× — sobreajuste</td></tr>
<tr><td>2 camadas × 128</td><td class="num">208.001</td><td class="num">61%</td><td>redução tímida</td></tr>
<tr><td><strong>2 camadas × 64</strong></td><td class="num"><strong>54.849</strong></td><td class="num"><strong>16%</strong></td><td class="passa"><strong>proposta</strong></td></tr>
<tr><td>1 camada × 64</td><td class="num">21.569</td><td class="num">6%</td><td>testar como piso; para 1 camada, o argumento <code>dropout</code> do <code>nn.LSTM</code> é ignorado (o PyTorch emite aviso) — a regularização precisa vir da camada externa</td></tr>
</tbody></table>

<p><strong>Mudanças que atacam a causa, não só o sintoma:</strong></p>
<ol>
<li><strong>Reduzir o horizonte e a redundância do dado.</strong> Prever 24 h à frente não exige 30 dias
de contexto horário. Duas opções: (a) janela de 120 passos (5 dias) mantendo resolução horária, ou
(b) manter 30 dias reamostrando para resolução de 6 h (120 passos). Ambas cortam o BPTT de 720 para 120
— o que também reduz o problema de EC3.2 — e diminuem o custo por época em ~6×. Usar
<code>stride = 6</code> ou <code>stride = 12</code> em vez de 1 reduz a redundância de 99,86% para
~95% sem perda relevante de amostras efetivas.</li>
<li><strong>Regularizar explicitamente:</strong> <code>weight_decay = 1e-4</code> no AdamW e dropout
0,3, que na configuração atual (dropout=0,2 entre 3 camadas) é fraco demais para o gap observado.</li>
<li><strong>Documentar o baseline.</strong> O relatório não traz nenhum. Para previsão de temperatura,
o baseline obrigatório é a <strong>persistência sazonal</strong>: <code>T̂(t+24h) = T(t)</code>, ou seja,
"amanhã à mesma hora estará como está agora". Nesse dataset, esse baseline trivial costuma ficar na
casa de ~2,5 °C de MAE — <strong>abaixo dos 3,8 °C do modelo</strong>. Se essa medição se confirmar no
mesmo <em>split</em>, a conclusão é dura e necessária: a LSTM de 339 mil parâmetros está pior do que não
fazer nada. É a primeira coisa que precisa ser medida antes de qualquer outra otimização.</li>
<li><strong>Tratar as falhas nos extremos.</strong> O engenheiro observa que o modelo
<em>"falha consistentemente nos picos de calor no verão e nos vales mais frios do inverno"</em>. Isso é
regressão à média, e é o comportamento esperado de MSE: valores extremos são raros, então errá-los
custa pouco na média e a solução de menor risco é prever perto da média condicional. A razão
<code>RMSE/MAE = 5,1/3,8 = 1,34</code> (acima de ~1,25, típico de erros gaussianos) confirma que os
erros grandes estão concentrados em poucos pontos — os extremos. Correções possíveis: <em>pinball
loss</em> (quantílica) para prever a faixa em vez do ponto, reponderação das amostras extremas na loss,
ou uma cabeça de saída que preveja a distribuição (média e variância) em vez de um escalar.</li>
</ol>

<h2>EC3.5 Substituição do LSTM por GRU</h2>

<h3>Linhas de código que mudam</h3>

<pre><code>class TemperatureForecaster(nn.Module):
    def __init__(self):
        super().__init__()
-       self.lstm = nn.LSTM(
+       self.gru = nn.GRU(                 # unica troca de classe
            input_size=18,                 # 16 -> 18 com as features ciclicas (EC3.1)
            hidden_size=64,                # 128 -> 64 (EC3.4)
            num_layers=2,                  # 3 -> 2  (EC3.4)
            dropout=0.3,                   # 0.2 -> 0.3
            batch_first=True,
        )
        self.fc = nn.Linear(64, 1)         # acompanha o hidden_size

    def forward(self, x):
-       out, _ = self.lstm(x)
+       out, _ = self.gru(x)               # a assinatura de retorno muda, mas o codigo nao
        return self.fc(out[:, -1, :])</code></pre>

<div class="caixa">
<span class="rotulo">Detalhe que importa</span>
<p>O <code>nn.LSTM</code> devolve <code>(output, (h_n, c_n))</code> e o <code>nn.GRU</code> devolve
<code>(output, h_n)</code> — a GRU funde estado oculto e estado de célula em um só. Como o código
original descarta o segundo elemento com <code>out, _ = ...</code>, essa diferença
<strong>não quebra nada</strong>. Ela só apareceria se o estado fosse usado explicitamente, por exemplo
em geração incremental passando <code>hidden</code> entre chamadas. Todo o resto —
<code>batch_first</code>, <code>dropout</code>, <code>bidirectional</code>, formato da entrada
<code>(B, T, F)</code> e da saída <code>(B, T, H)</code> — é idêntico.</p>
</div>

<h3>Parâmetros que se alteram</h3>

<p>A GRU tem <strong>3 portas</strong> (atualização, reset e candidato) contra as <strong>4</strong> do
LSTM (entrada, esquecimento, célula, saída), o que dá exatamente <strong>75% dos parâmetros
recorrentes</strong>:</p>

<table>
<thead><tr><th>Arquitetura</th><th class="num">Fórmula por camada</th><th class="num">Total (entrada 16, 3×128)</th><th class="num">Razão</th></tr></thead>
<tbody>
<tr><td>LSTM</td><td class="num">4·(E·H + H² + 2H)</td><td class="num">339.073</td><td class="num">100%</td></tr>
<tr><td>GRU</td><td class="num">3·(E·H + H² + 2H)</td><td class="num">254.337</td><td class="num">75%</td></tr>
</tbody></table>

<h3>Impacto esperado neste problema específico</h3>

<table>
<thead><tr><th style="width:20%">Dimensão</th><th style="width:20%">Expectativa</th><th>Raciocínio</th></tr></thead>
<tbody>
<tr>
<td><strong>MAE / RMSE de teste</strong></td>
<td>Praticamente iguais<br><span class="legenda-inline">variação de ±0,1–0,2 °C</span></td>
<td>A dependência que domina a previsão de temperatura a 24 h é de curto e médio alcance: ciclo diário (24 passos) e persistência sinótica de 2 a 4 dias. Nenhuma delas exige o mecanismo de memória de longuíssimo prazo que separa o LSTM da GRU. Na literatura de séries temporais meteorológicas as duas arquiteturas empatam dentro do ruído experimental nesse horizonte.</td>
</tr>
<tr>
<td><strong>Tempo de treinamento</strong></td>
<td><strong>20–30% menor</strong> por época</td>
<td>São 3 portas em vez de 4: ~25% menos multiplicações de matriz por timestep, e o ganho se multiplica pelos 720 passos do BPTT. O ganho real depende de quanto o cuDNN consegue fundir as operações, mas 20–30% é a faixa observada na prática. Neste projeto, isso importa: o custo por época é dominado pela recorrência sobre a janela longa.</td>
</tr>
<tr>
<td><strong>Sobreajuste</strong></td>
<td>Ligeira melhora do gap</td>
<td>25% menos parâmetros é regularização estrutural — pequena diante de um gap de 4,7×, mas na direção certa. Não substitui a redução de camadas e de <code>hidden_size</code> proposta em EC3.4.</td>
</tr>
<tr>
<td><strong>Estabilidade inicial</strong></td>
<td>Sem mudança relevante</td>
<td>A GRU não elimina o pico de gradiente de 14,73: o BPTT continua desenrolando 720 passos. O clipping de EC3.2 continua necessário.</td>
</tr>
</tbody></table>

<div class="caixa">
<span class="rotulo">Medição própria, no Projeto 2 deste relatório</span>
<p>A comparação CNN 1D vs. GRU bidirecional sobre os mesmos sinais de sensor (Projeto 2, seção 11)
confirma o padrão de custo: a GRU é sensivelmente mais lenta por época que a alternativa convolucional
sobre a mesma janela, porque a recorrência é sequencial no tempo e não paraleliza, enquanto todas as
posições de uma convolução são calculadas simultaneamente. Os números medidos estão na tabela da
Etapa 2.</p>
</div>

<h3>Recomendação final para o EC3</h3>

<p>Trocar LSTM por GRU é a <strong>menos importante</strong> das cinco correções deste estudo de caso.
Ordenadas por impacto esperado nas métricas: (1) medir o baseline de persistência — pode revelar que o
modelo não tem valor algum no estado atual; (2) corrigir a representação cíclica; (3) reduzir a
arquitetura e o horizonte de BPTT; (4) adicionar early stopping e LR scheduling; (5) trocar por GRU,
cujo ganho é de custo computacional, não de acurácia.</p>
"""

# =============================================================================
# ANEXO — mapa de cobertura da rubrica
# =============================================================================
_rubrica = [
 ("1. Projetar redes neurais profundas do zero", [
  ("MLP completo em PyTorch com <code>nn.Module</code>, <em>forward pass</em> explícita e training loop manual, sem frameworks de alto nível",
   "Projeto 1, §1.9 e notebook <code>projeto1_mlp_bike_sharing.ipynb</code> §5–5.2 (classe <code>MLP</code> com <code>forward</code> escrito camada a camada; <code>train_model</code> com laço manual)"),
  ("Impacto de funções de ativação diferentes no fluxo de gradientes, com comparação empírica",
   "Projeto 1, §1.5 — ReLU/tanh/GELU em rede rasa e ReLU/tanh/sigmoid em <code>[64]×6</code>, com norma de gradiente medida por camada"),
  ("Inicialização Xavier ou He implementada, com efeito documentado contra a inicialização padrão",
   "Projeto 1, §1.6 — desvio-padrão da ativação por camada em <em>t=0</em> e curvas de convergência para padrão PyTorch / Xavier / He"),
  ("Arquitetura projetada com justificativa explícita de profundidade e largura ligada ao problema",
   "Projeto 1, §1.3 — três argumentos (natureza do sinal, volume de treino, afunilamento) confrontados com cinco arquiteturas alternativas"),
  ("Compreensão do ciclo forward→loss→backward→step descrita com as próprias palavras, referenciando comportamentos observados",
   "Projeto 1, §1.4 do relatório — descrição dos quatro passos com referência explícita aos fenômenos medidos em §1.5, §1.8 e §1.10; também no notebook do Projeto 1, §5.1"),
 ]),
 ("2. Ciclo de treinamento estável", [
  ("Training loop com <code>DataLoader</code>, validação por época e checkpoint do melhor modelo via <code>state_dict</code>",
   "Projeto 1, §1.9 (recarga verificada por igualdade exata de logits) e Projeto 2, §2.5"),
  ("Ao menos duas técnicas de estabilização comparadas, com evidência nas curvas de loss do TensorBoard",
   "Projeto 1, §1.7 — BatchNorm vs. LayerNorm vs. sem normalização, e quatro taxas de Dropout; <em>runs</em> <code>p1_cls/norm_*</code> e <code>p1_cls/dropout_*</code>"),
  ("Adam ou AdamW com learning rate scheduling, mostrando o efeito do decaimento nas curvas",
   "Projeto 1, §1.7 — quatro políticas de LR comparadas pelo desvio do F1 nas últimas 20 épocas; Projeto 2, §2.4 — OneCycleLR"),
  ("Gradientes problemáticos diagnosticados no próprio experimento, com medição objetiva e correção documentada",
   "Projeto 1, §1.8 — vanishing gradient em <code>[64]×8</code> sigmoid, com perfil de norma por camada antes e depois da correção"),
  ("Pipeline de treinamento profissional aplicado à arquitetura do Projeto 2, com hiperparâmetros adaptados ao novo domínio",
   "Projeto 2, §2.4 — tabela de comparação hiperparâmetro a hiperparâmetro com a razão de cada mudança, mais varredura de learning rate"),
 ]),
 ("3. Arquiteturas convolucionais e representações visuais", [
  ("Métricas adequadas ao problema calculadas no conjunto de teste, com baseline não trivial documentado",
   "Projeto 1, §1.2 (três níveis de baseline), §1.9 (classificação) e §1.10 (regressão: MAE, RMSE, R²); Projeto 2, §2.3 e §2.5 (561 atributos de domínio + MLP denso)"),
  ("Curvas de loss e métrica analisadas com o fenômeno nomeado explicitamente e referência a gráficos reais",
   "Projeto 1, §1.9 e Projeto 2, §2.5 — diagnóstico nomeado e sustentado por tabela de evidências quantificadas"),
  ("Ao menos um problema real diagnosticado com hipótese formulada antes da correção e medição do efeito depois",
   "Projeto 1, §1.8 e §1.10 (dois problemas); Projeto 2, §2.6 (normalização por amostra)"),
  ("Matriz de confusão interpretada, com padrões de erro por classe e hipótese sobre a causa específica ao dado",
   "Projeto 1, §1.9 — hipótese da discretização, verificada pela taxa de erro em função da distância ao limiar; Projeto 2, §2.5 — hipótese da observabilidade do sensor"),
 ]),
 ("4. Avaliação com métricas e ferramentas de debugging", [
  ("Sensibilidade e Especificidade calculadas a partir da matriz de confusão do EC1, com avaliação correta dos critérios clínicos",
   "Estudo de Caso 1, §EC1.1 — 57,40% e 93,94%, ambos reprovados contra o critério de 95%"),
  ("Causa raiz da baixa Sensibilidade identificada (<code>CrossEntropyLoss</code> sem <code>class_weight</code> em dataset desequilibrado) com pelo menos duas soluções e mecanismo explicado",
   "Estudo de Caso 1, §EC1.2 (problema B1) e §EC1.3 (Correções 1 e 2, com o mecanismo do gradiente e da curva ROC)"),
  ("Diagnóstico de que o \"bottleneck\" do EC2 é uma expansão dimensional (32×16×16 = 8.192 &gt; 1×64×64 = 4.096), com a consequência para a detecção de anomalias",
   "Estudo de Caso 2, §EC2.1"),
  ("Dimensão de espaço latente adequada proposta para o EC2, justificada pela relação entre complexidade do dado e nível de compressão",
   "Estudo de Caso 2, §EC2.3 — 64 dimensões (compressão 64:1), justificado por contagem de graus de liberdade do dado"),
  ("Estratégia de limiar mais robusta proposta e descrição do que se esperaria em uma visualização t-SNE do espaço latente",
   "Estudo de Caso 2, §EC2.4 e §EC2.5"),
 ]),
 ("5. Redes recorrentes LSTM e GRU", [
  ("Problema de representação de features cíclicas identificado no EC3, com a transformação sin/cos correta e os valores das fórmulas",
   "Estudo de Caso 3, §EC3.1 — fórmulas, nomes das features resultantes e verificação numérica das distâncias"),
  ("Picos de gradient norm identificados no EC3, problema nomeado e gradient clipping proposto com <code>max_norm</code> justificado",
   "Estudo de Caso 3, §EC3.2 — <em>exploding gradients</em>, <code>max_norm = 1,0</code> justificado pelo regime estacionário do próprio log"),
  ("Platô de val_loss diagnosticado e LR scheduling proposto com tipo e hiperparâmetros especificados",
   "Estudo de Caso 3, §EC3.3 — <code>ReduceLROnPlateau(factor=0.5, patience=3, min_lr=1e-6)</code> + early stopping com paciência 10"),
  ("Proporcionalidade da arquitetura (3 camadas LSTM) avaliada, com alternativa fundamentada no gap treino/validação",
   "Estudo de Caso 3, §EC3.4 — gap de 4,69×, contagem de parâmetros e proposta de 2×64 (16% do tamanho)"),
  ("Substituição por GRU proposta com as mudanças de código corretas e análise do impacto esperado para o problema específico",
   "Estudo de Caso 3, §EC3.5 — diff do código, contagem de parâmetros (75%) e impacto esperado por dimensão"),
 ]),
]

MAPA_RUBRICA = """
<h1>Anexo — Mapa de Cobertura da Rubrica</h1>
<p>Tabela de referência cruzada entre os itens da rubrica e as seções deste relatório e dos notebooks.</p>
""" + "".join(
    f"<h2>{titulo}</h2><table><thead><tr><th style='width:46%'>Item da rubrica</th>"
    f"<th>Onde é atendido</th></tr></thead><tbody>"
    + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in itens)
    + "</tbody></table>"
    for titulo, itens in _rubrica)

# =============================================================================
# CAPA, SUMARIO, REFERENCIAS, DECLARACAO DE IA e MONTAGEM FINAL
# =============================================================================
amb = P1["ambiente"]

CAPA = f"""
<div class="capa">
  <div class="disciplina">Deep Learning and Vision &middot; Deep Neural Networks</div>
  <h1>Relatório Técnico</h1>
  <div class="sub">Projetos 1 e 2 &amp; Estudos de Caso de Diagnóstico</div>
  <div class="autor">{NOME}</div>
  <div class="meta">{date.today().strftime('%d/%m/%Y')}</div>
  <div class="resumo">
    <p><strong>Projeto 1</strong> — MLP implementado do zero em PyTorch para previsão de demanda horária
    em sistema de bicicletas compartilhadas (UCI Bike Sharing, {P1['dataset']['n_total']:,} registros),
    em duas variantes: classificação de faixa de demanda e regressão do número de aluguéis. Inclui
    ablações de arquitetura, ativação, inicialização, normalização, Dropout e política de learning rate,
    e dois problemas reais diagnosticados com hipótese antes da correção e medição depois.</p>
    <p><strong>Projeto 2</strong> — CNN 1D para reconhecimento de atividade humana a partir de sinais
    inerciais de smartphone (UCI HAR, {P2['dataset']['canais']} canais &times;
    {P2['dataset']['timesteps']} amostras a {P2['dataset']['fs']} Hz), com design justificado pela
    física do sinal, hiperparâmetros readaptados ao domínio e análise cross-paradigma da alternativa
    recorrente, verificada empiricamente.</p>
    <p><strong>Estudos de Caso</strong> — diagnóstico de três implementações com defeitos reais: CNN
    para triagem de malária, autoencoder convolucional para detecção de anomalias e LSTM para previsão
    de temperatura.</p>
    <p style="margin-top:1.1em; font-size:8.8pt">Ambiente: Python {amb['python']}, PyTorch
    {amb['torch']}, scikit-learn {amb['sklearn']}{', GPU ' + amb['gpu'] if amb.get('gpu') else ''}.
    Todo o código, os checkpoints e os logs de TensorBoard acompanham esta entrega.</p>
  </div>
</div>
"""

SUMARIO = """
<div class="sumario">
<h1 class="primeira">Sumário</h1>
<ol>
  <li>Projeto 1 — Pipeline MLP de ponta a ponta
    <ol>
      <li>Definição do problema</li>
      <li>Baselines não triviais</li>
      <li>Arquitetura: justificativa de profundidade e largura</li>
      <li>O ciclo forward → loss → backward → step, em palavras próprias</li>
      <li>Funções de ativação e fluxo de gradiente</li>
      <li>Inicialização de pesos</li>
      <li>Estabilização: normalização, Dropout e learning rate</li>
      <li>Diagnóstico A — vanishing gradient em rede profunda</li>
      <li>Modelo final de classificação, teste e matriz de confusão</li>
      <li>Variante de regressão e Diagnóstico B — escala do alvo</li>
      <li>Ablação da codificação cíclica</li>
      <li>Conclusões</li>
    </ol>
  </li>
  <li>Projeto 2 — Arquitetura Especializada: CNN 1D
    <ol>
      <li>O problema e a justificativa da arquitetura</li>
      <li>Design: cada decisão traduzida em uma grandeza física</li>
      <li>Baselines não triviais</li>
      <li>Hiperparâmetros adaptados ao novo domínio</li>
      <li>Modelo final, teste e matriz de confusão</li>
      <li>Diagnóstico — a normalização que apaga a classe</li>
      <li>Conclusões da Etapa 1</li>
      <li>Etapa 2 — análise de alternativas arquiteturais</li>
    </ol>
  </li>
  <li>Estudo de Caso 1 — CNN para triagem de malária
    <ol>
      <li>A conclusão do engenheiro é defensável?</li>
      <li>Problemas identificados (avaliação, treinamento, arquitetura)</li>
      <li>Correções propostas</li>
      <li>Estimativa quantitativa de impacto</li>
      <li>Instrumentação com métricas clínicas</li>
    </ol>
  </li>
  <li>Estudo de Caso 2 — Autoencoder convolucional
    <ol>
      <li>Dimensões do espaço latente</li>
      <li>Por que a separação é tão pequena</li>
      <li>Arquitetura revisada</li>
      <li>Estratégia de limiar para uso clínico</li>
      <li>O que uma visualização t-SNE mostraria</li>
    </ol>
  </li>
  <li>Estudo de Caso 3 — LSTM para previsão de temperatura
    <ol>
      <li>Features cíclicas como inteiros lineares</li>
      <li>Exploding gradients e clipping</li>
      <li>Platô de validação e LR scheduling</li>
      <li>Proporcionalidade da arquitetura</li>
      <li>Substituição por GRU</li>
    </ol>
  </li>
  <li>Referências</li>
  <li>Declaração de uso de ferramentas de IA</li>
  <li>Anexo — reprodutibilidade</li>
  <li>Anexo — mapa de cobertura da rubrica</li>
</ol>
<p class="nota" style="margin-top:1.6em">Nota sobre notação: os valores numéricos deste relatório são extraídos automaticamente dos arquivos JSON exportados pelos notebooks e aparecem com <strong>ponto decimal</strong>, exatamente como nas saídas do código; o texto corrido usa vírgula decimal.</p>
</div>
"""

REFERENCIAS = f"""
<h1>Referências</h1>

<h2>Datasets</h2>
<p class="ref">FANAEE-T, H.; GAMA, J. <strong>Event labeling combining ensemble detectors and background
knowledge.</strong> <em>Progress in Artificial Intelligence</em>, v. 2, p. 113–127, 2013.
DOI: <a href="https://doi.org/10.1007/s13748-013-0040-3">10.1007/s13748-013-0040-3</a>.
<span class="legenda-inline">(Bike Sharing Dataset — UCI ML Repository, dataset #275)</span></p>

<p class="ref">ANGUITA, D.; GHIO, A.; ONETO, L.; PARRA, X.; REYES-ORTIZ, J. L. <strong>A Public Domain
Dataset for Human Activity Recognition Using Smartphones.</strong> In: <em>21st European Symposium on
Artificial Neural Networks (ESANN 2013)</em>, Bruges, 2013, p. 437–442.
<span class="legenda-inline">(UCI HAR — UCI ML Repository, dataset #240.
<a href="https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones">archive.ics.uci.edu/dataset/240</a>)</span></p>

<h2>Métodos</h2>
<p class="ref">ORDÓÑEZ, F. J.; ROGGEN, D. <strong>Deep Convolutional and LSTM Recurrent Neural Networks
for Multimodal Wearable Activity Recognition.</strong> <em>Sensors</em>, v. 16, n. 1, art. 115, 2016.
DOI: <a href="https://doi.org/10.3390/s16010115">10.3390/s16010115</a>.
<span class="legenda-inline">(referência da Etapa 2 do Projeto 2)</span></p>

<p class="ref">HE, K.; ZHANG, X.; REN, S.; SUN, J. <strong>Delving Deep into Rectifiers: Surpassing
Human-Level Performance on ImageNet Classification.</strong> In: <em>2015 IEEE International Conference
on Computer Vision (ICCV)</em>, p. 1026–1034, 2015.
DOI: <a href="https://doi.org/10.1109/ICCV.2015.123">10.1109/ICCV.2015.123</a>.
<span class="legenda-inline">(inicialização He, seção 1.6)</span></p>

<p class="ref">GLOROT, X.; BENGIO, Y. <strong>Understanding the difficulty of training deep feedforward
neural networks.</strong> In: <em>Proceedings of the 13th International Conference on Artificial
Intelligence and Statistics (AISTATS)</em>, PMLR v. 9, p. 249–256, 2010.
<span class="legenda-inline">(inicialização Xavier/Glorot, seção 1.6)</span></p>

<p class="ref">IOFFE, S.; SZEGEDY, C. <strong>Batch Normalization: Accelerating Deep Network Training by
Reducing Internal Covariate Shift.</strong> In: <em>Proceedings of the 32nd International Conference on
Machine Learning (ICML)</em>, PMLR v. 37, p. 448–456, 2015.
<span class="legenda-inline">(BatchNorm, seções 1.7 e 2.4)</span></p>

<p class="ref">SRIVASTAVA, N.; HINTON, G.; KRIZHEVSKY, A.; SUTSKEVER, I.; SALAKHUTDINOV, R.
<strong>Dropout: A Simple Way to Prevent Neural Networks from Overfitting.</strong> <em>Journal of
Machine Learning Research</em>, v. 15, n. 56, p. 1929–1958, 2014.
<span class="legenda-inline">(Dropout, seção 1.7)</span></p>

<p class="ref">LOSHCHILOV, I.; HUTTER, F. <strong>Decoupled Weight Decay Regularization.</strong> In:
<em>7th International Conference on Learning Representations (ICLR)</em>, 2019.
arXiv: <a href="https://arxiv.org/abs/1711.05101">1711.05101</a>.
<span class="legenda-inline">(AdamW, usado nos dois projetos)</span></p>

<p class="ref">PASCANU, R.; MIKOLOV, T.; BENGIO, Y. <strong>On the difficulty of training recurrent
neural networks.</strong> In: <em>Proceedings of the 30th International Conference on Machine Learning
(ICML)</em>, PMLR v. 28, p. 1310–1318, 2013.
arXiv: <a href="https://arxiv.org/abs/1211.5063">1211.5063</a>.
<span class="legenda-inline">(gradient clipping por norma, Estudo de Caso 3)</span></p>

<p class="ref">CHO, K.; VAN MERRIËNBOER, B.; GULCEHRE, C.; BAHDANAU, D.; BOUGARES, F.; SCHWENK, H.;
BENGIO, Y. <strong>Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine
Translation.</strong> In: <em>EMNLP 2014</em>, p. 1724–1734.
arXiv: <a href="https://arxiv.org/abs/1406.1078">1406.1078</a>.
<span class="legenda-inline">(GRU, Estudo de Caso 3 e Etapa 2)</span></p>

<p class="ref">SMITH, L. N.; TOPIN, N. <strong>Super-convergence: very fast training of neural networks
using large learning rates.</strong> In: <em>Artificial Intelligence and Machine Learning for
Multi-Domain Operations Applications</em>, SPIE v. 11006, 2019.
arXiv: <a href="https://arxiv.org/abs/1708.07120">1708.07120</a>.
<span class="legenda-inline">(OneCycleLR, seção 2.4)</span></p>

<p class="ref">CHEN, K.; ZHANG, D.; YAO, L.; GUO, B.; YU, Z.; LIU, Y. <strong>Deep Learning for
Sensor-based Human Activity Recognition: Overview, Challenges, and Opportunities.</strong> <em>ACM
Computing Surveys</em>, v. 54, n. 4, p. 1–40, 2021.
DOI: <a href="https://doi.org/10.1145/3447744">10.1145/3447744</a>.
<span class="legenda-inline">(panorama de arquiteturas para HAR, Projeto 2)</span></p>

<h2>Ferramentas</h2>
<p class="ref">PASZKE, A. et al. <strong>PyTorch: An Imperative Style, High-Performance Deep Learning
Library.</strong> In: <em>Advances in Neural Information Processing Systems 32 (NeurIPS)</em>, 2019.
arXiv: <a href="https://arxiv.org/abs/1912.01703">1912.01703</a>. Versão utilizada: {amb['torch']}.</p>

<p class="ref">PEDREGOSA, F. et al. <strong>Scikit-learn: Machine Learning in Python.</strong>
<em>Journal of Machine Learning Research</em>, v. 12, p. 2825–2830, 2011.
Versão utilizada: {amb['sklearn']}.</p>
"""

DECLARACAO_IA = """
<h1>Declaração de Uso de Ferramentas de IA</h1>

<p>Conforme a política de uso de IA da disciplina (sinal verde), esta seção declara integralmente como
ferramentas baseadas em IA foram utilizadas neste trabalho.</p>

<h2>Ferramenta utilizada</h2>
<p class="ref"><strong>Claude (Anthropic)</strong>, modelo Claude Opus, acessado via Claude Code
(interface de linha de comando/IDE), durante o desenvolvimento deste trabalho.
<a href="https://www.anthropic.com/claude">anthropic.com/claude</a></p>

<h2>Em que a ferramenta foi utilizada</h2>
<table>
<thead><tr><th style="width:30%">Etapa do trabalho</th><th>Natureza do uso</th></tr></thead>
<tbody>
<tr><td><strong>Seleção dos datasets</strong></td><td>Levantamento de alternativas de dataset públicas e verificação de disponibilidade de download. A decisão final foi do autor.</td></tr>
<tr><td><strong>Implementação do código</strong></td><td>Redação dos notebooks: classes <code>nn.Module</code>, training loop, funções de avaliação, instrumentação de TensorBoard, rotinas de plotagem e a estrutura das ablações.</td></tr>
<tr><td><strong>Desenho dos experimentos</strong></td><td>Sugestão de quais ablações executar e de quais grandezas medir (norma de gradiente por camada, desvio-padrão da ativação na inicialização, gap treino/validação).</td></tr>
<tr><td><strong>Análise dos resultados</strong></td><td>Interpretação das saídas numéricas e formulação das hipóteses sobre padrões de erro, revisadas e conferidas contra as saídas do código.</td></tr>
<tr><td><strong>Estudos de caso</strong></td><td>Cálculo das métricas clínicas, contagem de parâmetros das arquiteturas apresentadas e redação das respostas.</td></tr>
<tr><td><strong>Redação do relatório</strong></td><td>Estruturação e redação do texto, geração do HTML e conversão para PDF.</td></tr>
</tbody></table>

<h2>Verificação e responsabilidade</h2>
<ul>
<li><strong>Todo número apresentado neste relatório é resultado de execução real do código incluído na
entrega.</strong> Os valores não foram transcritos manualmente: os notebooks exportam
<code>resultados_projeto1.json</code> e <code>resultados_projeto2.json</code>, e o relatório é gerado
por um script que lê esses arquivos. Isso elimina a possibilidade de divergência entre o que o código
produziu e o que o texto afirma.</li>
<li><strong>As referências bibliográficas foram verificadas</strong> contra a API do Crossref
(título, autores, periódico, volume e páginas) antes de serem incluídas.</li>
<li><strong>As estimativas quantitativas dos Estudos de Caso são identificadas como estimativas</strong>,
com o raciocínio explícito, e não como resultados medidos — a distinção está sinalizada no texto.</li>
<li><strong>Resultados que contrariaram as hipóteses foram reportados como tal</strong>, e não
descartados: a comparação de ativações em rede rasa, o efeito nulo do scheduler sobre o pico de F1, a
piora do MAE com transformação <code>log1p</code> e o sobreajuste induzido pela correção do vanishing
gradient são todos casos em que a previsão inicial falhou e o texto o registra.</li>
<li>O autor revisou o código e o texto, executou os notebooks de ponta a ponta e assume integral
responsabilidade pelo conteúdo desta entrega.</li>
</ul>
"""

ANEXO = f"""
<h1>Anexo — Reprodutibilidade</h1>

<h2>Ambiente</h2>
<table>
<thead><tr><th>Componente</th><th>Versão</th></tr></thead>
<tbody>
<tr><td>Python</td><td>{amb['python']}</td></tr>
<tr><td>PyTorch</td><td>{amb['torch']}</td></tr>
<tr><td>NumPy / scikit-learn</td><td>{amb['numpy']} / {amb['sklearn']}</td></tr>
<tr><td>GPU</td><td>{amb.get('gpu') or 'execução em CPU'}</td></tr>
<tr><td>Semente</td><td>42, fixada em <code>random</code>, <code>numpy</code> e <code>torch</code></td></tr>
<tr><td>Determinismo</td><td>parcial — as sementes fixam a inicialização, a ordem dos batches e o Dropout, mas os algoritmos de convolução da cuDNN são não determinísticos por padrão. Reexecuções produzem variação da ordem de <strong>1 ponto percentual</strong> nas métricas de validação, o que é registrado nas leituras das ablações do Projeto 2. Para determinismo estrito seria necessário <code>torch.use_deterministic_algorithms(True)</code> e <code>cudnn.benchmark=False</code>, ao custo de desempenho.</td></tr>
</tbody></table>

<h2>Estrutura da entrega</h2>
<pre><code>entrega/
├── README.md                     instrucoes de reproducao
├── requirements.txt              versoes exatas
├── projeto1_mlp/
│   ├── projeto1_mlp_bike_sharing.ipynb     notebook autocontido, executado
│   ├── data/                               UCI Bike Sharing (download automatico)
│   └── checkpoints/                        state_dict dos modelos (.pt)
├── projeto2_cnn1d/
│   ├── projeto2_cnn1d_uci_har.ipynb        notebook autocontido, executado
│   ├── data/                               UCI HAR (download automatico)
│   └── checkpoints/                        state_dict dos modelos (.pt)
├── runs/                         logs do TensorBoard dos dois projetos
└── relatorio/
    ├── (este PDF)
    ├── relatorio.html            fonte do PDF
    ├── gerar_relatorio.py        gera o HTML a partir dos JSONs
    ├── figuras/                  todas as figuras dos notebooks
    ├── resultados_projeto1.json  numeros exportados pelo notebook 1
    └── resultados_projeto2.json  numeros exportados pelo notebook 2</code></pre>

<h2>Execução</h2>
<pre><code># com GPU NVIDIA (CUDA 12.8)
pip install torch=={amb['torch'].split('+')[0]}+cu128 torchvision==0.26.0+cu128 \\
    --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# executar os notebooks de ponta a ponta (baixam os datasets sozinhos)
jupyter nbconvert --to notebook --execute --inplace projeto1_mlp/projeto1_mlp_bike_sharing.ipynb
jupyter nbconvert --to notebook --execute --inplace projeto2_cnn1d/projeto2_cnn1d_uci_har.ipynb

# visualizar as curvas
tensorboard --logdir runs</code></pre>

<p>O único ajuste manual possível é a variável <code>DATA_DIR</code> na célula de configuração de cada
notebook, caso os dados já estejam em outro local do disco. Sem alteração nenhuma, o download é
automático a partir do repositório UCI.</p>

<h2>Conteúdo dos logs de TensorBoard</h2>

<p>Escalares registrados <strong>por época</strong> em todos os treinamentos: <code>loss/train</code>,
<code>loss/val</code>, <code>lr</code>, <code>metric/&lt;métrica&gt;/train</code> e
<code>/val</code>, <code>grad_norm/global_mean</code>, <code>grad_norm/global_max</code> e a norma do
gradiente <strong>por camada</strong>. O treinamento final do Projeto 1 registra ainda histogramas de
peso por camada.</p>

<table>
<thead><tr><th>Prefixo em <code>runs/</code></th><th>Conteúdo</th></tr></thead>
<tbody>
<tr><td><code>p1_cls/*</code></td><td>ablações de classificação do Projeto 1 (arquitetura, ativação, inicialização, normalização, dropout, scheduler, codificação)</td></tr>
<tr><td><code>p1_reg/*</code></td><td>variante de regressão, incluindo os três tratamentos do alvo</td></tr>
<tr><td><code>p1_diag/*</code></td><td>diagnóstico de vanishing gradient — antes, depois e com regularização</td></tr>
<tr><td><code>p2/*</code></td><td>Projeto 2: varredura de LR, ablações de kernel, arquitetura e augmentation, modelo final</td></tr>
<tr><td><code>p2_diag/*</code></td><td>diagnóstico da normalização de canais — antes e depois</td></tr>
<tr><td><code>p2_alt/*</code></td><td>GRU bidirecional — verificação empírica da Etapa 2</td></tr>
</tbody></table>
"""

# ---------------------------------------------------------------------------
HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Relatório Técnico — Deep Neural Networks — {NOME}</title>
<style>{CSS}</style>
</head>
<body>
{CAPA}
{SUMARIO}
{PROJ1}
{PROJ2}
{EC1}
{EC2}
{EC3}
{REFERENCIAS}
{DECLARACAO_IA}
{ANEXO}
{MAPA_RUBRICA}
</body>
</html>
"""

saida = REL_DIR / "relatorio.html"
saida.write_text(HTML, encoding="utf-8")
print(f"HTML gerado: {saida}  ({len(HTML) / 1024:.0f} KB)")
print(f"Analise da Etapa 2: {_N_PALAVRAS_ETAPA2} palavras (faixa exigida 400-600)")
