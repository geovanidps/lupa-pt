# Tribunal de Contas de Portugal — fontes públicas verificadas

Consulta e verificação de URLs em 24/12/2026. Só dados públicos oficiais;
alerta é sinal de revisão, nunca prova de irregularidade, fraude ou desvio.

## O que o Tribunal de Contas disponibiliza publicamente (confirmado)

- **Decisões do Tribunal de Contas** (fiscalização prévia/vistos, acórdãos,
  responsabilidade financeira) — página oficial verificada (HTTP 200):
  https://www.tcontas.pt/pt-pt/ProdutosTC/Decisoes/Pages/Decisoes-do-Tribunal-de-Contas.aspx
- **Produtos/relatórios do Tribunal** (relatórios de auditoria, verificação
  interna de contas, apuramento de responsabilidades, por ano) — página
  oficial verificada (HTTP 200):
  https://www.tcontas.pt/pt-pt/ProdutosTC/Pages/Produtos-do-Tribunal.aspx
  - Relatórios de Verificação Interna de Contas, por ano:
    https://www.tcontas.pt/pt-pt/ProdutosTC/Relatorios/RelatoriosVerificacaoInternaContas/Pages/Anos.aspx
  - Relatórios de Apuramento de Responsabilidades Financeiras, por ano:
    https://www.tcontas.pt/pt-pt/ProdutosTC/Relatorios/RelatoriosApuramentoResponsabilidades/Pages/Anos.aspx
- **Relatório de Acompanhamento da Contratação Pública abrangida pelas
  Medidas Especiais (Lei n.º 30/2021)** — estatística oficial de referência:
  87,1% dos contratos MECP analisados (1.582 contratos, 20/06/2021–30/06/2024)
  foram celebrados por procedimentos não concorrenciais. É um subconjunto
  específico (medidas especiais), **não** é a média geral da contratação
  pública nem um limiar legal; o lupa-pt usa-o apenas como contexto na
  regra 6, declarado no detalhe do alerta.

## O que NÃO foi confirmado como dado aberto reutilizável

- **API/dataset aberto do TdC com contratos visados ou contas municipais
  linha a linha:** não confirmado. Pesquisa na API oficial do dados.gov.pt
  (`https://dados.gov.pt/api/1/datasets/?q=tribunal%20de%20contas`, verificada
  em 24/12/2026) não devolveu dataset do Tribunal de Contas com contratos ou
  contas; os resultados eram de outras entidades. Sem confirmação, o sistema
  não inventa endpoint nem ingere dados do TdC em massa: usa os relatórios e
  decisões publicados como referência e contexto, com link oficial.
- **eContas / prestação de contas das entidades:** plataforma de submissão das
  entidades ao TdC; acesso público linha a linha não confirmado nesta
  consulta. Não usado.
- **Titulares/donos de empresas, parentesco e amizade:** o Registo Central do
  Beneficiário Efetivo (RCBE) é de acesso restrito. Não existe fonte oficial
  pública geral que declare parentesco ou amizade entre nomeados,
  funcionários e titulares de fornecedores. O sistema **não infere**
  parentesco/amizade por sobrenome ou coincidência e declara
  "sem correlação direta confirmada" quando não há evidência oficial.

## Bases econômicas/estatísticas oficiais usadas como referência

- **Portal BASE / IMPIC via dados.gov.pt** — dataset oficial "Contratos
  Públicos - Portal Base - IMPIC - Contratos de 2012 a 2026", ficheiro
  `contratos2026.zip`: https://dados.gov.pt/pt/datasets/66d72d488ca4b7cb2de28712/
  (inclui contratos municipais; recorte ampliado em 24/12/2026 com 48
  contratos de 34 municípios, ver `data/real/PROVENIENCIA.md`).
- **dados.gov.pt** — catálogo nacional de dados abertos, API pública sem chave
  verificada: https://dados.gov.pt/api/1/datasets/
- **Nomeações do XXV Governo** — portugal.gov.pt (cargos, datas, diploma e
  rendimento publicado oficialmente).

## Como isto entra nas regras

- Regra 6 compara a quota de ajuste direto/consulta prévia de cada entidade
  com a mediana dos pares do recorte e cita a estatística MECP do TdC como
  contexto, sem a transformar em limiar.
- Correlações têm nível de evidência explícito (direta confirmada / indireta
  documentada / sem correlação confirmada); ver
  `src/lupa_pt/detection/correlation.py`.
