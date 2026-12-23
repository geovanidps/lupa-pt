# Fontes, APIs e dados abertos — lupa-pt

Consulta realizada em 22/12/2026. Só fontes públicas oficiais confirmadas abaixo;
o que não foi confirmado está marcado. Cruzamentos geram apenas **sinal de
revisão / anomalia estatística** — nunca afirmação de sonegação, fraude ou
crime contra pessoa/empresa identificada. Sem dados fiscais pessoais, sem
scraping contra termos, RGPD e anti-homonímia sempre.

## Inspiração: ALICE (Brasil)
ALICE (Analisador de Licitações, Contratos e Editais), da CGU, analisa compras
públicas de forma automatizada para identificar inconsistências e riscos,
cruzando bases e fazendo análise textual de editais com IA, com atuação
preventiva dos órgãos de controle. Fonte oficial:
https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/alice/alice-para-estados-e-municipios
O lupa-pt adapta a ideia a dados abertos de Portugal, sem acesso a bases restritas.

## 1. Portal BASE / dados.gov.pt — contratos públicos
- **Dataset oficial (IMPIC)**: "Contratos Públicos - Portal Base - IMPIC -
  Contratos de 2012 a 2026", registos de 2012 a 2026 do Portal BASE.
  https://dados.gov.pt/pt/datasets/66d72d488ca4b7cb2de28712/
- Datasets irmãos confirmados na listagem do dados.gov.pt: Anúncios de 2012 a
  2026 (ficheiros anuais JSON/XLSX, ex. `anuncios2026.json`), Modificações
  Contratuais de 2012 a 2026 (`modcontrats2026.json`) e Entidades.
  https://dados.gov.pt/pt/datasets/66d72fbc58cd7a63dae28712/
  https://dados.gov.pt/pt/datasets/668d65dbcb1b953e80198435
- **OCDS**: dataset "OCDS - Portal BASE" no dados.gov.pt (formato aberto OCDS).
  https://dados.gov.pt/pt/datasets/5ddfab79454ae30a543925b3
- **API REST oficial do Portal BASE**: documentação em
  https://www.base.gov.pt/APIBase2 — exige token no header `_AcessToken`.
  Endpoints confirmados na documentação: `GET /GetInfoContrato`
  (idContrato, IdProcedimento, nifEntidade, nAnuncio, numAcordoQuadro,
  numDias máx. 90, Ano), `GET /GetInfoAnuncio`, `GET /GetInfoModContrat`,
  `GET /GetInfoEntidades`. Campos confirmados no exemplo oficial:
  idContrato, tipoprocedimento, objectoContrato, adjudicante/adjudicatarios
  ("identificador - Nome", formato da fonte), dataCelebracaoContrato (DD/MM/AAAA), precoContratual,
  precoBaseProcedimento, cpv, prazoExecucao. Adaptador implementado:
  `lupa_pt.ingestion.base_api.normalize_base_record` (só mapeamento, sem
  chamada de rede nem token embutido).
- **Limites**: token obrigatório na API; extração agregada pode ser condicionada
  pelo IMPIC se afetar o portal (Portaria n.º 57/2018, art. 6.º). Preferir os
  ficheiros anuais do dados.gov.pt para carga em massa.
- **Não confirmado**: limites de taxa (rate limit) da API; esquema completo
  dos ficheiros anuais sem descarregar e inspecionar uma amostra real.

## 2. Diário da República — nomeações/exonerações
- Fonte oficial: https://diariodarepublica.pt — 2.ª série traz nomeações,
  exonerações e anúncios; URLs de detalhe `/dr/detalhe/...` são estáveis e
  citáveis (confirmado em resultados de pesquisa e nos links de despacho da
  página de nomeações do Governo).
- **API pública oficial: NÃO confirmada** nesta consulta. Não inventar endpoint:
  ingestão por documento oficial individual + extrator LLM JSON estrito
  (fallback mock offline), respeitando termos do site, sem scraping em massa.

## 3. Portal Mais Transparência
- https://transparencia.gov.pt/pt/ — temas confirmados: Fundos Europeus
  (Portugal 2030, PRR, Portugal 2020), Orçamento do Estado (definição,
  previsão, execução, balanço) e emprego público; projetos/beneficiários com
  ficha por projeto e ligação a contratos no Base.Gov.
- **API pública documentada: NÃO confirmada** nesta consulta. Uso previsto:
  descarregar dados abertos oferecidos pelo portal/dados.gov.pt quando
  disponíveis, sem scraping contra termos.

## 4. Nomeações do XXV Governo Constitucional
- Página oficial por gabinete, ex. Primeiro-Ministro:
  https://portugal.gov.pt/gc25/governo/nomeacoes/primeiro-ministro
  Tabela confirmada: Função, Nome, rendimento bruto/líquido, data de nomeação
  e publicação em DRE (referência do despacho com link). Para o lupa-pt,
  minimização RGPD: guardar nome público, cargo, gabinete, data, diploma e rendimento bruto/líquido
  publicado oficialmente (a pedido do Geovane em 22/12/2026); nenhum
  identificador fiscal pessoal é recolhido dessa página, registar como “não publicado na fonte”, nunca inventar.
- **API: não confirmada**; é página HTML oficial, leitura pontual e citável.

## Mapa de cruzamentos possíveis (sinal gerado)
| Cruzamento | Chave | Sinal de revisão |
|---|---|---|
| Contratos × contratos (BASE) | NIPC adjudicante + adjudicatário, janela 90d | Fracionamento/repetição perto do limite CCP (regra 1) |
| Contratos × contratos | NIPC adjudicatário | Concentração >70% / fornecedor novo com valor alto (regra 2) |
| Contratos × modificações | idContrato | Aditivo acima do percentil 95 do CPV (regra 3) |
| Contratos × anúncios | IdProcedimento/nAnuncio | Objeto do anúncio vs contrato divergente; prazos curtos repetidos |
| Nomeações × nomeações (DR/gov.pt) | cargo + gabinete; nome com anti-homonímia | Rotatividade, lote em transição (regra 4) |
| Nomeações × contratos | órgão/gabinete ↔ entidade adjudicante; datas | Pico de adjudicações ao mesmo fornecedor logo após mudança de gabinete — sinal temporal, sem imputar conduta a pessoa |
| Contratos × execução orçamental/fundos (Mais Transparência) | NIPC beneficiário ↔ adjudicatário; projeto | Beneficiário PRR/Portugal 2030 também adjudicatário recorrente da mesma entidade; execução vs valor contratado divergente |
| Objeto × objeto (TF-IDF) | texto do objeto | Descrições genéricas/cópias entre fornecedores distintos |

## Regras de uso
- Citar sempre URL oficial e data de consulta em cada alerta.
- Pessoa singular: só nome público, cargo, gabinete, datas, diploma.
- Homônimo não funde sem coincidência de cargo/órgão/data/diploma.
- Antes de qualquer recolha externa nova ou publicação: aprovação do Geovane.

## Fontes adicionais confirmadas em 22/12/2026

| Fonte | Acesso confirmado | URL oficial consultada | Uso no lupa-pt / limite |
|---|---|---|---|
| dados.gov.pt — API do catálogo | API REST confirmada na documentação oficial AMA (leitura pública; escrita com chave) | https://github.com/amagovpt/docs.dados.gov.pt/blob/HEAD/manual/gestaoconteudosAPI.md | Descobrir datasets; não substitui a fonte primária |
| Tribunal de Contas | Relatórios/comunicados oficiais; API pública **não confirmada** | https://www.tcontas.pt/pt-pt/MenuSecundario/comunicados-de-imprensa/Documents/2025/COMUNICADO_DE_IMPRENSA_N32_2025.pdf | Fiscalização e avaliação de risco de contratos com IA; documento citável |
| IGF | Relatórios e sínteses oficiais; API **não confirmada** | https://igf.gov.pt/sinteses-de-resultados?page=27 | Auditorias; cruzar entidade/tema, sem imputar conduta |
| ASAE | Estatísticas oficiais em página; API **não confirmada** | https://www.asae.gov.pt/reclamacoes-e-denuncias/livro-de-reclamacoes-dados-estatisticos.aspx | Fiscalização económica agregada |
| Segurança Social | Estatísticas agregadas oficiais; sem API de dados individuais | https://www.seg-social.pt/ptss/pssd/estatisticas | Benefícios só em agregado; nunca identificar beneficiário |
| INE | **API JSON oficial confirmada**, pública e gratuita | https://www.ine.pt/xportal/xmain?xlang=pt&xpgid=ine_api_db&xpid=INE | Indicadores/proteção social agregada e contexto |
| Banco de Portugal BPstat | **API oficial confirmada** JSON-stat | https://bpstat.bportugal.pt/data/docs | Estatísticas financeiras/empresas agregadas |
| RCBE | Consulta oficial restrita; **não é API pública aberta** | https://rcbe.justica.gov.pt:443/ | Só consulta legítima pontual; sem recolha em massa/publicação pessoal |
| Mais Transparência PRR | Página oficial de beneficiários; API **não confirmada** | https://transparencia.gov.pt/pt/fundos-europeus/prr/beneficiarios-projetos/beneficiario/600086992/ | Beneficiário/projeto PRR por NIPC coletivo |
| Portugal 2030 | Página oficial de projetos aprovados; API **não confirmada** | https://pis.portugal2030.pt/projetos-aprovados/ | Operações/promotores/financiamento |

Benefícios irregulares e fraude: não há fonte pública oficial com dados
individuais utilizável para este fim. O lupa-pt usa apenas estatística
agregada (Segurança Social/INE) e sinais em contratos/fundos; qualquer
suspeita individual cabe às autoridades competentes, nunca ao painel.

## Recorte real usado na homologação (22/12/2026)
36 contratos do ficheiro `contratos2026.zip` do dataset IMPIC acima e 10
nomeações da página oficial do Gabinete do Primeiro-Ministro. Critério,
limites e correlações em `data/real/PROVENIENCIA.md`; extração reprodutível
em `tools/extract_real.py`. Só fornecedores pessoa coletiva; sem identificador fiscal pessoal.
