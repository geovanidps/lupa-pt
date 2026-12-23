# lupa-pt

MVP em Python para detectar **indícios estatísticos de risco** (sinais de revisão,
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
Contato e pedidos RGPD (acesso, retificação, oposição ou apagamento, quando
aplicáveis): pelas **Issues do repositório `geovanidps/lupa-pt` no GitHub**.
Pedido fundamentado remove o registo do lupa-pt e mantém apenas a referência
ao diploma/fonte oficial.

## Detalhe de cada alerta
Cada alerta traz `detalhe` legível: regra, limiar configurado, valor observado,
comparação, passo a passo de como foi sinalizado, fatores, evidências com
IDs/links oficiais, o que verificar na revisão humana, o que o sinal NÃO
significa e a correlação com funcionários públicos/nomeados e empresas
terceiras — só afirmada com evidência oficial checada; sem ela, o painel diz
explicitamente "sem correlação direta confirmada nesta fonte".

Dashboard: `index.html` na raiz (GitHub Pages) — dashboard offline com
recorte real público oficial, detalhe por contrato, filtros, gráficos, tabelas e exportação.

## Painel expansível e testes DevOps
Homologação web modular (`window.LUPA_MODULES`): teia de relações com fonte
oficial em cada aresta, donos só com fonte pública confirmada (RCBE restrito;
sem ela, NIPC + "titulares: sem fonte pública confirmada"). Expandir: novo
adaptador em `ingestion/`, nova regra em `detection/`, novo tipo de nó na
teia — sempre com teste. Ciclo DevOps: testar → corrigir → retestar até
passar (`pytest` + `tests/test_painel.py` + `node --check`), evidência
registrada, nunca declarar concluído sem verificação.

## Dados reais da homologação
`data/real/` traz 72 contratos oficiais Portal BASE/IMPIC e 108 nomeações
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
