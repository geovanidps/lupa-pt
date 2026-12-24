# lupa-pt

Sistema em Python para detectar **indícios estatísticos de risco** (sinais de revisão,
nunca prova de fraude, crime ou ilegalidade) em contratações públicas e nomeações
de gabinetes em Portugal, usando apenas dados públicos oficiais.

Fontes a suportar: Portal BASE / dados.gov.pt (OCDS), Diário da República,
Portal Mais Transparência e página de Nomeações do XXV Governo Constitucional.
Nenhuma URL de API ou campo não confirmado é inventado: os adaptadores são
desacoplados e `data/samples/` traz dados sintéticos para rodar offline.

## Uso (recorte real oficial; amostras sintéticas para testes)

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m lupa_pt.cli --samples data/real --config config/thresholds.yaml
.venv/bin/pytest
```

Painel local (opcional): `.venv/bin/pip install -e ".[panel]"` e
`lupa_pt.reporting.panel.create_app(alertas)` com FastAPI + HTML.

## RGPD
Minimização: NIPC para pessoas coletivas; pessoas singulares apenas com nome
público, cargo, gabinete, datas e link do diploma oficial. Homônimos nunca são
fundidos sem coincidência confirmada de cargo, órgão, data ou diploma.

## Privacidade — RGPD (Portugal/UE)
Finalidade: auditoria assistida/transparência com revisão humana, só com dados
públicos oficiais. Minimização: NIPC para coletivas; singulares só nome
público, cargo, gabinete, datas e diploma. Rendimentos só quando publicados oficialmente para o cargo; nenhum identificador fiscal pessoal é recolhido ou exibido; sem contactos,
documentos ou dados sensíveis. Anti-homonímia obrigatória. Retenção mínima e
revisão periódica em uso real. Direitos de acesso, retificação, oposição e
apagamento quando aplicáveis (RGPD arts. 15–21), com
correção na fonte oficial. Painel de homologação offline, sem cookies/rastreio.
Responsável pelo tratamento: Geovane Oliveira. Fundamento: interesses
legítimos de transparência e liberdade de expressão e informação (RGPD
art. 6.º, n.º 1, al. f), e art. 85.º; Lei n.º 58/2019, art. 24.º), só com
dados já publicados oficialmente. Aviso completo (categorias, fontes,
conservação, destinatários/alojamento GitHub Pages, direitos e reclamação
à CNPD) na secção "Privacidade e proteção de dados" do painel e em
`docs/conformidade-rgpd-leis-pt.md`. Contato e pedidos RGPD (acesso,
retificação, oposição ou apagamento, quando aplicáveis): pelas **Issues do
repositório `geovanidps/lupa-pt` no GitHub** — canal público, não incluir
documentos de identificação nem dados sensíveis. Pedido fundamentado remove
o registo do lupa-pt e mantém apenas referência genérica à fonte oficial.

## Alertas e regras — o que cada um significa e como funciona

Um **alerta** é um sinal de revisão: um padrão estatístico nos dados públicos
oficiais que merece conferência humana nos documentos da fonte. Alerta **não é**
prova de fraude, crime, sonegação, favorecimento ou irregularidade, nem imputa
conduta a pessoa ou empresa. Cada alerta mostra a regra, o limiar configurado
(`config/thresholds.yaml`), o valor observado, a comparação, o passo a passo, as
evidências com links oficiais, o que verificar e o que o sinal **não** significa.
Correlação com funcionário/nomeado ou empresa terceira só é afirmada com
evidência oficial checada; sem ela, o alerta diz "sem correlação direta
confirmada nesta fonte". Os limiares são configuráveis e devem ser confirmados
na fonte oficial vigente antes de uso real.

### Regra 1 — Fracionamento (`regra1_fracionamento`)
**O que procura:** vários contratos por ajuste direto ou consulta prévia da
mesma entidade adjudicante ao mesmo fornecedor (mesmo NIPC), num período curto,
somando valor próximo ou acima do limite configurável do procedimento.
**Como funciona:** agrupa por entidade + fornecedor + procedimento; em janela
móvel de 90 dias, dispara com 3 ou mais contratos cuja soma atinge 80% do
limite configurado (ajuste direto 20.000 EUR; consulta prévia 75.000 EUR).
**O que verificar:** se os objetos são a mesma necessidade ou necessidades
distintas/imprevisíveis, a fundamentação de cada ajuste e se, somados,
exigiriam procedimento mais concorrencial. Necessidades recorrentes legítimas
também disparam o sinal.

### Regra 2 — Concentração de fornecedor (`regra2_concentracao`)
**O que procura:** fornecedor com valor relevante no recorte concentrado numa
única entidade pública.
**Como funciona:** soma o valor do fornecedor por entidade; dispara quando mais
de 70% do total está numa só entidade e o total passa de 50.000 EUR no recorte.
**O que verificar:** se na base completa do Portal BASE o fornecedor tem
contratos com outras entidades (o recorte pequeno pode inflar a concentração),
se o procedimento foi concorrencial e se o objeto é especializado/urgente.

### Regra 3 — Aditivos anômalos (`regra3_aditivos`)
**O que procura:** modificações contratuais que aumentaram muito o valor ou o
prazo em comparação com contratos do mesmo CPV.
**Como funciona:** calcula o crescimento (valor final e prazo extra) de cada
contrato, agrupa por CPV (mínimo de 4) e dispara quando o crescimento atinge o
percentil 95 do grupo e fica acima da mediana.
**O que verificar:** fundamentação oficial de cada modificação, limites do CCP
e se o aumento era imprevisível ou já cabia no objeto inicial.

### Regra 4 — Nomeações de gabinetes (`regra4_*`)
Três sinais sobre nomeações publicadas oficialmente, sem inferir ligação com
empresas ou contratos:
- **Rotatividade (`regra4_rotatividade`):** mesmo cargo unipessoal (chefe,
  diretor, presidente etc.) no mesmo gabinete/órgão com 3 ou mais nomeados
  distintos em 3 ou mais datas distintas. Cargos com vários titulares
  simultâneos (assessores, adjuntos) não contam. Verificar exonerações e se é
  cargo de confiança política, onde rotatividade pode ser esperada.
- **Nomeações em lote (`regra4_lote_transicao`):** 3 ou mais nomeações no mesmo
  gabinete em 60 dias. É padrão típico de transição de governo/gabinete;
  sinalizado só para priorizar a conferência dos diplomas, cargos e datas.
- **Reaparecimento (`regra4_reaparecimento`):** mesmo nome público nomeado em 2
  ou mais órgãos. Homônimos nunca são fundidos sem coincidência de cargo,
  órgão, data ou diploma — pode ser a mesma pessoa ou um homônimo. Verificar
  acumulação ou transição legítima.

### Similaridade de objetos — TF-IDF (`similaridade_tfidf`)
**O que procura:** descrições de objeto quase idênticas em contratos de
fornecedores diferentes.
**Como funciona:** vetoriza os textos dos objetos (TF-IDF) e compara pares por
similaridade de cosseno; dispara com similaridade de 0,85 ou mais entre
fornecedores com NIPC distintos.
**O que verificar:** se o objeto é padronizado/genérico (explicação comum) ou
texto copiado, e se preços, prazos e procedimentos são comparáveis. A
correlação afirmada é só textual, entre os dois contratos.

### Anomalia estatística — Isolation Forest (`isolation_forest`)
**O que procura:** contrato muito diferente dos pares do mesmo procedimento e
CPV na combinação preço contratual, prazo e preço em relação ao preço base.
**Como funciona:** em grupos com 8 ou mais contratos, um modelo de anomalia não
supervisionada (Isolation Forest, contamination 0,1) marca os outliers.
**O que verificar:** é o sinal mais fraco — só diz "diferente dos pares".
Conferir justificação de preço/prazo no objeto e na fundamentação oficial e
comparar com pares do mesmo CPV fora do recorte.


### Regra 5 — Repetição fornecedor–entidade (`regra5_repeticao_fornecedor_entidade`)
5 ou mais contratos do mesmo par entidade–fornecedor no recorte. Correlação
direta confirmada apenas contratual (mesmos NIPC oficiais); sem correlação
confirmada com funcionário/nomeado, parentes ou amigos.

### Regra 6 — Peso de procedimentos não concorrenciais (`regra6_nao_concorrencial`)
Entidade com 80% ou mais dos contratos do recorte por ajuste direto/consulta
prévia e acima da mediana dos pares. Contexto oficial: o Tribunal de Contas
reportou 87,1% de procedimentos não concorrenciais nos contratos das Medidas
Especiais (Lei n.º 30/2021) — subconjunto específico, não média geral nem
limiar legal. Ver `docs/fontes-tribunal-de-contas.md`.

### Regra 7 — Logo abaixo do limite (`regra7_logo_abaixo_limite`)
3 ou mais contratos do mesmo par com preço entre 80% e 100% do limite
configurável do procedimento — aglomeração junto ao limiar a rever.

### Níveis de evidência das correlações
Direta confirmada (mesmo identificador oficial em registos citados), indireta
documentada (vínculo publicado em fonte oficial pública, com link) ou sem
correlação confirmada. Parentesco/amizade nunca são inferidos por sobrenome
ou coincidência; não há fonte oficial pública que os declare (RCBE restrito).

## Custos e gastos por gabinete

Secção do painel (`custos-gabinetes`) com a soma dos rendimentos brutos/líquidos
mensais **publicados oficialmente** nas páginas de nomeações do XXV Governo
(portugal.gov.pt), só dos nomeados do recorte (12 primeiras linhas oficiais de
cada um dos 9 gabinetes — não o gabinete completo). Cobertura declarada por
gabinete (103/108 nomeados com rendimento publicado; soma bruta mensal publicada
444 787,17 €); quem não tem rendimento publicado nunca é estimado. A coluna
anual é referência aritmética (12 × mensal), não custo anual oficial. Não é o
custo total do gabinete (exclui restantes membros, encargos patronais,
instalações, viaturas e ajudas de custo). Contratos públicos são gasto da
entidade adjudicante, não do gabinete: no recorte de 120 contratos
(Portal BASE/IMPIC) nenhum tem como adjudicante um destes ministérios/gabinetes
(recorte de saúde e municípios). Detalhe e fontes em `docs/custos-gabinetes.md`.
Custo publicado não é sinal de irregularidade nem prova de desvio.

## Detalhe de cada alerta
Cada alerta traz `detalhe` legível: regra, limiar configurado, valor observado,
comparação, passo a passo de como foi sinalizado, fatores, evidências com
IDs/links oficiais, o que verificar na revisão humana, o que o sinal NÃO
significa e a correlação com funcionários públicos/nomeados e empresas
terceiras — só afirmada com evidência oficial checada; sem ela, o painel diz
explicitamente "sem correlação direta confirmada nesta fonte".

Ambiente web de homologação: `homologacao/index.html` (dashboard offline com
recorte real público oficial, detalhe por contrato, filtros, gráficos, tabelas e exportação).

## Painel expansível e testes DevOps
Homologação web modular (`window.LUPA_MODULES`): teia de relações com fonte
oficial em cada aresta, donos só com fonte pública confirmada (RCBE restrito;
sem ela, NIPC + "titulares: sem fonte pública confirmada"). Expandir: novo
adaptador em `ingestion/`, nova regra em `detection/`, novo tipo de nó na
teia — sempre com teste. Ciclo DevOps: testar → corrigir → retestar até
passar (`pytest` + `tests/test_painel.py` + `node --check`), evidência
registrada, nunca declarar concluído sem verificação.

## Dados reais da homologação
`data/real/` traz 120 contratos oficiais Portal BASE/IMPIC (inclui 48 municipais de 34 municípios) e 108 nomeações
oficiais de 9 gabinetes/ministérios do XXV Governo, extraídos em 22/12/2026.
Proveniência e critério em `data/real/PROVENIENCIA.md`; regenerar painel com
`.venv/bin/python tools/build_panel.py`. Estes dados são públicos e o
lupa-pt apenas correlaciona dados públicos; sinal de revisão não é prova de
irregularidade. `data/samples/` continua sintético e rotulado, só para testes.

## Licença
Proprietária — © 2026 Geovane Oliveira, todos os direitos reservados.
Uso, cópia, modificação ou distribuição só com autorização prévia e expressa,
por escrito, do titular. Ver `LICENSE`. Os dados públicos oficiais mantêm as
condições das respetivas fontes.
