# Custos e gastos — contratos e nomeações (versão pública)

Gerado por `tools/build_panel.py` a partir de `data/real/contracts.json`
(Portal BASE/IMPIC via dados.gov.pt) e `data/real/appointments.json`
(páginas oficiais de nomeações do XXV Governo). Versão pública publicada com autorização do autor.
Recorte parcial: 120 contratos e 108 nomeações.
Só RGPD; nenhum identificador fiscal pessoal; dados públicos, apenas
correlacionados. Concentração de gasto é sinal de revisão quando sinalizada,
nunca prova de irregularidade.

## Contratos — comprometido vs efetivamente pago

- Total preço contratual (compromisso registado, não prova de pagamento):
  **18 221 836,73 €** em 120 contratos.
- Total preço base publicado (soma bruta): 33 753 215,01 €
  (113/120 com base > 0; lotes duplicam a base).
  Base colapsada comparável: 31 801 737,95 € (98 unidades).
- Preço total efetivo publicado: 200 023,21 €, apenas
  9 de 120 contratos
  (7,50% de cobertura);
  111 com zero/não publicado — completude baixa,
  não permite concluir o total efetivamente pago; zero nunca é estimado
  nem lido como "não pago".
- Custo médio por contrato: 151 848,64 €; mediano:
  9 871,00 €; maior contrato: 6 034 158,19 €
  (33,11% do total).
- Sem quantidade/valor unitário publicados não há preço por item
  comparável com o mercado: risco de transparência e de auditoria já
  sinalizado na comparação de preços.

## Maiores gastos — Entidade adjudicante (top 10 por preço contratual)

| Entidade adjudicante | Contratos | Total contratual | % do total | Média/contrato |
|---|---:|---:|---:|---:|
| Município do Seixal (NIPC 506173968) | 1 | 6 034 158,19 € | 33,11% | 6 034 158,19 € |
| Município de Vila Nova de Gaia (NIPC 505335018) | 1 | 3 734 491,96 € | 20,49% | 3 734 491,96 € |
| Instituto Português de Oncologia de Coimbra Francisco Gentil, EPE (NIPC 506361438) | 48 | 3 353 387,91 € | 18,40% | 69 862,25 € |
| Município de Cascais (NIPC 505187531) | 2 | 1 793 504,32 € | 9,84% | 896 752,16 € |
| Município de Vila Real (NIPC 506359670) | 2 | 1 277 196,97 € | 7,01% | 638 598,48 € |
| Município de Vila de Rei (NIPC 506932273) | 4 | 445 089,51 € | 2,44% | 111 272,38 € |
| Município de Montalegre (NIPC 506149811) | 2 | 207 918,50 € | 1,14% | 103 959,25 € |
| Município de Porto de Mós (NIPC 505586401) | 1 | 149 598,96 € | 0,82% | 149 598,96 € |
| Município da Covilhã (NIPC 505330768) | 1 | 134 286,34 € | 0,74% | 134 286,34 € |
| Município de Vila Nova da Barquinha (NIPC 506899250) | 2 | 132 140,78 € | 0,73% | 66 070,39 € |

## Maiores gastos — Fornecedor (top 10 por preço contratual)

| Fornecedor | Contratos | Total contratual | % do total | Média/contrato |
|---|---:|---:|---:|---:|
| THAMES Lda (NIPC 508199050) | 1 | 6 034 158,19 € | 33,11% | 6 034 158,19 € |
| Iberdrola Clientes Portugal Unipessoal (NIPC 502124083) | 1 | 3 734 491,96 € | 20,49% | 3 734 491,96 € |
| Baião Pereira & Fernandes, Soc. Const. Lda. (NIPC 501159150) | 1 | 1 788 145,37 € | 9,81% | 1 788 145,37 € |
| NOVARTIS FARMA-PROD.FARMACÊUTICOS,SA. (NIPC 500063524) | 2 | 1 250 599,10 € | 6,86% | 625 299,55 € |
| GENERALI SEGUROS, SA (NIPC 500940231) | 1 | 1 185 332,97 € | 6,51% | 1 185 332,97 € |
| DAIICHI SANKYO PORTUGAL (NIPC 501509860) | 1 | 960 000,00 € | 5,27% | 960 000,00 € |
| JANSSEN CILAG FARMACEUTICA, LDA (NIPC 500189412) | 1 | 461 717,34 € | 2,53% | 461 717,34 € |
| Alfa Energia Lda (NIPC 514362650) | 3 | 352 499,17 € | 1,93% | 117 499,72 € |
| IPSEN PORTUGAL-PRODUTOS FARMACÊUTICOS SA. (NIPC 502609800) | 1 | 232 964,25 € | 1,28% | 232 964,25 € |
| PETROGAL, S.A. (NIPC 500697370) | 1 | 197 118,50 € | 1,08% | 197 118,50 € |

## Maiores gastos — Procedimento (top 10 por preço contratual)

| Procedimento | Contratos | Total contratual | % do total | Média/contrato |
|---|---:|---:|---:|---:|
| Ao abrigo de acordo-quadro (art.º 259.º) | 38 | 7 629 778,24 € | 41,87% | 200 783,64 € |
| Ajuste Direto Regime Geral | 37 | 6 476 414,19 € | 35,54% | 175 038,22 € |
| Concurso público | 20 | 3 712 113,67 € | 20,37% | 185 605,68 € |
| Consulta Prévia | 20 | 388 840,59 € | 2,13% | 19 442,03 € |
| Ao abrigo de acordo-quadro (art.º 258.º) | 5 | 14 690,04 € | 0,08% | 2 938,01 € |

## Maiores gastos — CPV/categoria (top 10 por preço contratual)

| CPV/categoria | Contratos | Total contratual | % do total | Média/contrato |
|---|---:|---:|---:|---:|
| 45214200-2 Construção de edifícios escolares | 1 | 6 034 158,19 € | 33,11% | 6 034 158,19 € |
| 09310000-5 Electricidade | 5 | 4 179 581,47 € | 22,94% | 835 916,29 € |
| 33600000-6 Produtos farmacêuticos | 35 | 3 196 029,48 € | 17,54% | 91 315,13 € |
| 45211000-9 Construção de edifícios de vários fogos e de moradias independentes | 1 | 1 788 145,37 € | 9,81% | 1 788 145,37 € |
| 66510000-8 Serviços de seguros | 1 | 1 185 332,97 € | 6,51% | 1 185 332,97 € |
| 90910000-9 Serviços de limpeza | 3 | 222 738,46 € | 1,22% | 74 246,15 € |
| 09130000-9 Petróleo e destilados | 1 | 197 118,50 € | 1,08% | 197 118,50 € |
| 79714000-2 Serviços de vigilância | 1 | 149 598,96 € | 0,82% | 149 598,96 € |
| 45233251-3 Renovação de pavimentos | 1 | 134 286,34 € | 0,74% | 134 286,34 € |
| 15000000-8 Produtos alimentares, bebidas, tabaco e produtos afins | 2 | 132 140,78 € | 0,73% | 66 070,39 € |

## Nomeações — rendimentos oficialmente publicados

Cobertura 103/108 com rendimento publicado;
5 sem rendimento na fonte, nunca estimados.
12 primeiras linhas de cada um dos 9 gabinetes; não é o custo total dos
gabinetes (sem restantes membros, encargos patronais, instalações,
viaturas ou ajudas de custo).

- Soma mensal bruta publicada: **444 787,17 €**; líquida:
  281 344,45 €.
- Média por nomeado publicado: bruto 4 318,32 €,
  líquido 2 731,50 €; mediana: bruto
  4 152,00 €, líquido 2 648,25 €.
- Estimativa anual simples ×12 (aritmética sobre valores de referência,
  não despesa real paga, sem subsídios nem encargos): bruto
  5 337 446,04 €, líquido 3 376 133,40 €.

| Gabinete | Com rendimento | Bruto mensal | Líquido mensal | Estimativa anual bruto ×12 | Estimativa anual líquido ×12 | Fonte |
|---|---:|---:|---:|---:|---:|---|
| Gabinete do Primeiro-Ministro | 12/12 | 62 899,17 € | 38 698,91 € | 754 790,04 € | 464 386,92 € | https://portugal.gov.pt/gc25/governo/nomeacoes/primeiro-ministro |
| Gabinete do Ministro da Educação, Ciência e Inovação | 12/12 | 51 038,00 € | 32 376,94 € | 612 456,00 € | 388 523,28 € | https://portugal.gov.pt/gc25/governo/nomeacoes/educacao-ciencia-e-inovacao |
| Gabinete do Ministro de Estado e de Negócios Estrangeiros | 12/12 | 50 369,00 € | 32 047,12 € | 604 428,00 € | 384 565,44 € | https://portugal.gov.pt/gc25/governo/nomeacoes/negocios-estrangeiros |
| Gabinete do Ministro da Administração Interna | 12/12 | 49 553,00 € | 31 633,95 € | 594 636,00 € | 379 607,40 € | https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-administracao-interna |
| Gabinete da Ministra da Justiça | 12/12 | 49 553,00 € | 31 633,95 € | 594 636,00 € | 379 607,40 € | https://portugal.gov.pt/gc25/governo/nomeacoes/ministra-da-justica |
| Gabinete do Ministro da Presidência | 11/12 | 46 886,00 € | 29 728,69 € | 562 632,00 € | 356 744,28 € | https://portugal.gov.pt/gc25/governo/nomeacoes/presidencia |
| Gabinete da Ministra do Ambiente e Energia | 11/12 | 46 083,00 € | 29 013,70 € | 552 996,00 € | 348 164,40 € | https://portugal.gov.pt/gc25/governo/nomeacoes/ambiente-e-energia |
| Gabinete do Ministro da Defesa Nacional | 11/12 | 45 672,00 € | 29 130,75 € | 548 064,00 € | 349 569,00 € | https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-defesa-nacional |
| Gabinete do Ministro das Infraestruturas e Habitação | 10/12 | 42 734,00 € | 27 080,44 € | 512 808,00 € | 324 965,28 € | https://portugal.gov.pt/gc25/governo/nomeacoes/infraestruturas-e-habitacao |

## Limitações

- Recorte parcial, não a base completa do Portal BASE nem os gabinetes
  completos; percentagens são do recorte.
- Preço contratual ≠ pago; preço total efetivo tem cobertura baixa.
- Sem valor unitário não há comparação de mercado por item.
- Licença proprietária de Geovane Oliveira; contacto/remoção RGPD pelas
  Issues de geovanidps/lupa-pt.
