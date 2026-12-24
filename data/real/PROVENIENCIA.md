# Proveniência do recorte real (homologação)

Consulta/extração em 22/12/2026. Apenas dados públicos oficiais; apenas
correlacionamos dados públicos. Alerta = sinal de revisão, nunca prova de
irregularidade, fraude, crime ou sonegação.

## Contratos (120; recorte inicial de 72 ampliado em 24/12/2026)
- Fonte: dataset oficial IMPIC "Contratos Públicos - Portal Base - IMPIC -
  Contratos de 2012 a 2026", ficheiro `contratos2026.zip` (licença other-pd),
  https://dados.gov.pt/pt/datasets/66d72d488ca4b7cb2de28712/
- Critério reprodutível (`tools/extract_real.py`): 48 contratos do Instituto
  Português de Oncologia de Coimbra Francisco Gentil, EPE (NIPC 506361438),
  quotas ajuste direto 20, consulta prévia 8, concurso público 8,
  acordo-quadro 12, primeiros registos encontrados no ficheiro; mais 24
  contratos do mesmo fornecedor (NIPC 508107997) com outras 11 entidades,
  para correlação entre entidades apenas pelo mesmo NIPC oficial.
- Só fornecedores pessoa coletiva (NIPC iniciado por 5). Nenhuma pessoa
  singular, nenhum identificador fiscal pessoal recolhido ou exibido.
  Cada contrato tem URL oficial do Portal BASE.
- Modificações: o registo de contratos extraído não traz modificações;
  confirmar no dataset oficial de modificações contratuais antes de concluir.
- Alertas são calculados só sobre este recorte, não sobre a base completa:
  concentração/novidade referem-se ao recorte analisado.

## Nomeações (108, 9 gabinetes/ministérios)
- Fontes: páginas oficiais de nomeações do XXV Governo Constitucional em
  portugal.gov.pt/gc25/governo/nomeacoes/ — Primeiro-Ministro,
  Educação/Ciência/Inovação, Negócios Estrangeiros, Presidência,
  Administração Interna, Defesa Nacional, Ambiente e Energia, Justiça e
  Infraestruturas e Habitação (URL completa em cada registo).
- Critério: 12 primeiras linhas da tabela oficial do gabinete do
  ministro/Primeiro-Ministro em cada página, na ordem oficial.
- Nome, cargo, data, despacho e rendimento bruto/líquido são os publicados
  oficialmente (rendimento é valor de referência da página; 5 linhas trazem
  travessão na fonte e ficam sem rendimento, nunca inventado).
- Nenhum identificador fiscal pessoal é recolhido ou exibido.

## Correlações
- Contrato ↔ entidade/fornecedor: mesmo registo oficial do Portal BASE.
- Entidade ↔ entidade via fornecedor: apenas mesmo NIPC oficial do fornecedor.
- Nomeado ↔ gabinete/diploma: página oficial de nomeações.
- Donos/titulares de empresa: sem fonte pública oficial confirmada (RCBE
  restrito); nenhuma relação societária é afirmada.
- Homônimos nunca são fundidos sem coincidência de cargo/órgão/data/diploma.
- Ampliação municipal (24/12/2026, `tools/extract_municipal.py`): +48
  contratos do mesmo ficheiro oficial `contratos2026.zip`, entidade
  adjudicante com nome oficial iniciado por "Município"/"Câmara Municipal"
  (34 municípios), quotas ajuste direto 16, consulta prévia 12, concurso
  público 12, acordo-quadro 8, máximo de 6 por município, fornecedor pessoa
  coletiva (NIPC iniciado por 5). Total: 120 contratos.
- Tribunal de Contas: fontes públicas verificadas e limites (sem API/dataset
  aberto confirmado) em `docs/fontes-tribunal-de-contas.md`.
