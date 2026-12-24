# lupa-pt — auditoria de conformidade RGPD e leis portuguesas (24/12/2026)

Âmbito: `homologacao/index.html`, dados embutidos (120 contratos, 108
nomeações), README, LICENSE, docs e artigo/email. Auditoria técnica de
conformidade, **não é parecer jurídico nem garantia absoluta**; para
decisão final sobre pontos assinalados como residuais, consultar advogado
em Portugal / a CNPD.

## Conclusão

**Publicável após as correções feitas nesta auditoria**, com riscos
residuais baixos a médios documentados abaixo. Não foi encontrado dado
pessoal excessivo, identificador fiscal pessoal, categoria especial,
cookie/rastreio próprio, nem imputação de conduta a pessoa ou empresa.
O principal défice era transparência (art. 14.º RGPD): aviso de privacidade
incompleto. Foi corrigido na homologação.

## Matriz de risco

| Tema | Achado verificado | Risco | Estado |
|---|---|---|---|
| Dados de nomeados (nome, cargo, gabinete, data, diploma, rendimento bruto/líquido) | Só campos publicados oficialmente para o cargo; 103/108 com rendimento, 5 sem, nunca estimados | Médio-baixo: republicação é tratamento novo e exige fundamento e ponderação | Fundamento declarado: art. 6.º/1/f + art. 85.º RGPD, art. 24.º Lei 58/2019; minimização mantida |
| Identificador fiscal pessoal | Nenhum. Adjudicantes e fornecedores 120/120 pessoas coletivas, NIPC de 9 dígitos iniciado por 5 (verificado por teste) | Baixo | OK, com teste automático |
| Categorias especiais (art. 9.º), contactos, moradas, documentos | Ausentes dos dados e da página; sem emails/telefones | Baixo | OK |
| Transparência arts. 12.º/14.º | Aviso antigo não identificava responsável, fundamento, categorias/fontes completas, conservação, destinatários, CNPD | Médio | **Corrigido**: aviso completo `id="privacidade-rgpd"` + ligação no rodapé |
| Canal de direitos (Issues GitHub) | Canal público: risco de o titular expor dados ao pedir | Médio-baixo | **Corrigido**: aviso expresso para não incluir identificação/dados sensíveis; prazo de resposta de 1 mês declarado |
| Responsável fora da UE / representante (arts. 3.º/27.º) | Autor reside fora da UE e o tratamento visa titulares em Portugal; exceção do art. 27.º/2 (ocasional, baixo risco) é arguível mas não certa | Médio residual | Não resolvido por código: confirmar com advogado se é necessário representante na UE ou canal privado de contacto |
| Alojamento GitHub Pages | Página estática sem cookies/rastreio próprios; GitHub pode registar IP/dados técnicos e alojar fora da UE | Baixo-médio | Declarado no aviso; sem analytics nem armazenamento no navegador |
| Cookies/ePrivacy (Lei 41/2004, art. 5.º) | Sem cookies, localStorage, sessionStorage, fetch ou beacons próprios (verificado por grep/teste) | Baixo | OK; banner não é necessário para a página em si |
| Alertas/correlações — difamação e honra (CP art. 180.º, CC arts. 70.º/484.º, CRP arts. 26.º/37.º) | Linguagem consistente de sinal de revisão, sem imputação, com fatores, limiar, evidências e links oficiais; correlação só com evidência ou declarada ausente | Baixo-médio residual: mesmo suspeita pode afetar reputação; a defesa assenta em interesse legítimo, verdade dos dados oficiais e contraditório | Manter linguagem atual; nunca nomear pessoa em alerta sem evidência oficial direta |
| Reutilização de dados abertos (Lei 26/2016 art. 19.º; CCP/Portal BASE; Portaria 57/2018 art. 6.º) | Dataset IMPIC via dados.gov.pt com licença other-pd indicada; fontes e data citadas, sentido não desvirtuado, links oficiais por registo | Baixo | OK; atribuição reforçada no aviso |
| Licença proprietária vs dados abertos | LICENSE já ressalva dados oficiais; risco de leitura de que tudo é proprietário | Baixo | Esclarecido no aviso: licença só cobre código/textos originais |
| Direitos de autor de terceiros | Sem imagens/textos de terceiros na página; só dados oficiais e texto original | Baixo | OK |
| Lei de imprensa / profissão jornalística | Projeto de transparência do autor, não órgão de comunicação social; art. 24.º/3 Lei 58/2019 remete fins jornalísticos para legislação da profissão | Baixo-médio se invocado estatuto jornalístico | Não invocar isenções jornalísticas; fundamento é interesse legítimo + liberdade de expressão |
| Acessibilidade (DL 83/2018) | Diploma dirige-se ao setor público; página tem lang=pt, viewport, botões e aria básicos | Baixo | Melhorar contraste/foco quando possível; não é bloqueante |
| Segurança (XSS) | Zero innerHTML, construção via textContent/createElement, links externos https com rel=noopener | Baixo | OK, com testes |
| Artigo e email | Alegações numéricas conferem com dados; linguagem de sinal de revisão e contraditório; sem acusações nominais | Baixo | OK; manter exatamente esse enquadramento ao enviar |

## Correções aplicadas nesta auditoria

1. Aviso de privacidade completo na página (responsável Geovane Oliveira,
   finalidade, fundamento art. 6.º/1/f + art. 85.º RGPD + art. 24.º Lei
   58/2019, categorias e fontes art. 14.º, minimização/exatidão/
   anti-homonímia, conservação e revisão, destinatários e alojamento
   GitHub Pages, direitos arts. 15.º–21.º, reclamação à CNPD, licenças e
   atribuição), gerado de forma idempotente por `tools/build_panel.py`.
2. Rodapé com responsável e ligação para o aviso.
3. Aviso de que as Issues são públicas e não devem conter identificação
   nem dados sensíveis; prazo de resposta declarado.
4. README atualizado com responsável, fundamento e remissão para o aviso.
5. Teste automático novo: aviso completo, NIPC só de coletivas, campos de
   nomeações minimizados, sem armazenamento/rastreio.

## Riscos residuais e recomendações antes/depois de publicar

- **Representante na UE (art. 27.º RGPD):** confirmar com advogado em
  Portugal; em alternativa, disponibilizar canal privado de contacto para
  direitos (email dedicado do projeto) em vez de apenas Issues públicas.
- **Rendimento líquido individual:** é o campo mais intrusivo, embora
  publicado oficialmente. Opção mais conservadora: manter só bruto e
  agregados. Decisão do titular do projeto; risco atual considerado
  baixo-médio pela origem oficial e função pública.
- **Atualidade:** nomeados que saiam de funções e contratos corrigidos na
  fonte devem sair/ser corrigidos na atualização mensal; registar data de
  extração em cada publicação.
- **Contraditório:** responder a pedidos de correção/oposição no prazo e
  registar decisões; não republicar alertas nominais novos sem revisão
  humana dos documentos oficiais.
- Não acrescentar analytics, cookies, formulários ou contas sem nova
  auditoria e, se aplicável, consentimento prévio (Lei 41/2004, art. 5.º).

## Fontes oficiais consultadas (24/12/2026)

- RGPD, Regulamento (UE) 2016/679, EUR-Lex:
  https://eur-lex.europa.eu/PT/legal-content/summary/general-data-protection-regulation-gdpr.html
- Lei n.º 58/2019, Diário da República:
  https://diariodarepublica.pt/dr/analise-juridica/informacoes-gerais/lei/58-2019-123815982
- Lei n.º 26/2016 (acesso e reutilização), Diário da República:
  https://diariodarepublica.pt/dr/analise-juridica/modificacoes/lei/26-2016-75177807
- Lei n.º 41/2004 (privacidade nas comunicações eletrónicas, cookies):
  https://diariodarepublica.pt/dr/detalhe/lei/41-2004-480710
- Portaria n.º 57/2018 (Portal BASE, extração automática de dados):
  https://diariodarepublica.pt/dr/detalhe/portaria/57-2018-114766031
- CNPD, direitos dos titulares:
  https://www.cnpd.pt/cidadaos/direitos/direito-de-oposicao/
- dados.gov.pt, licenças de reutilização:
  https://dados.gov.pt/pt/recursos/como-usar-o-portal/licencas

Licença proprietária de Geovane Oliveira sobre componentes originais;
dados públicos oficiais mantêm as condições das fontes. Contacto e
pedidos RGPD pelas Issues de geovanidps/lupa-pt, sem incluir dados
sensíveis.
