# Comparação de preços — contratual vs referência oficial (versão pública)

Gerado por `tools/build_panel.py` a partir de `data/real/contracts.json`
(Portal BASE/IMPIC via dados.gov.pt, recorte real oficial de 120
contratos). Versão pública publicada com autorização do autor. Alerta é sinal de revisão, nunca
prova de irregularidade, sobrepreço ou poupança. Só RGPD; nenhum
identificador fiscal pessoal; estes dados são públicos e apenas
correlacionamos dados públicos oficiais.

## Metodologia honesta

- Referência de mercado pública e verificável: **preço base do procedimento**
  (campo oficial `precoBaseProcedimento`), estimativa/teto oficial do
  procedimento — **não é preço de varejo**.
- O dataset extraído não traz quantidade, unidade nem preço unitário:
  **nenhum contrato do recorte é comparável externamente** com varejo de
  forma inequívoca (produto + quantidade/unidade + fonte citável); nenhum
  preço externo foi inventado. Mercado real exige caderno de encargos
  (quantidades/especificações) ou catálogos oficiais (SPMS/INFARMED)
  contrato a contrato.
- 7 contratos com preço base zero/não publicado na fonte foram
  excluídos da média (nunca estimados): 12499327, 12500179, 12500754, 12502470, 12502814, 12504722, 12669149.
- Lotes do mesmo procedimento repetem o preço base total em cada contrato:
  22 contratos em 7 grupos (mesma
  entidade + mesmo preço base + mesmo objeto normalizado) colapsados em
  98 unidades (soma contratual vs base uma única vez).
  Pares por objeto/CPV são esses lotes; valor por lote não é preço unitário.

## Resultado principal (unidades colapsadas)

**Média de diferença (contratual − preço base oficial): -139 168,74 €
por unidade**; mediana -118,50 €; total -13 638 536,20 €
sobre base total 31 801 737,95 € (ponderada -42,89%);
% médio -27,46%, % mediano -1,72%;
acima/igual/abaixo 0/34/64 — nenhum
acima da base, esperado se a base é teto; não prova poupança nem regularidade.

A média é distorcida pelos acordos-quadro (base = teto/estimativa global,
adjudicação parcial). Sem acordo-quadro: média -13 252,75 €,
mediana -0,64 €, ponderada -7,42%.
Só acordo-quadro: média -376 187,06 €, mediana
-12 563,10 €, ponderada -62,77%.

Leitura bruta por contrato (duplica base nos lotes, só transparência):
113 contratos, média -137 964,72 €, mediana
-900,00 €, total -15 590 013,26 €, % médio
-37,09%, % mediano -10,87%.

## Por procedimento

| Procedimento | Unidades | Média | Mediana | Total | Ponderada | % médio | % mediano | Acima/igual/abaixo |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Ajuste Direto Regime Geral | 35 | -106,45 € | 0,00 € | -3 725,88 € | -0,06% | -3,89% | 0,00% | 0/23/12 |
| Ao abrigo de acordo-quadro (art.º 258.º) | 5 | -13 045,79 € | -8 707,37 € | -65 228,96 € | -81,62% | -72,37% | -93,61% | 0/0/5 |
| Ao abrigo de acordo-quadro (art.º 259.º) | 29 | -438 797,62 € | -14 850,00 € | -12 725 131,10 € | -62,70% | -52,52% | -79,26% | 0/5/24 |
| Concurso público | 11 | -68 947,17 € | -41 736,57 € | -758 418,88 € | -16,96% | -25,77% | -23,00% | 0/3/8 |
| Consulta Prévia | 18 | -4 779,52 € | -940,25 € | -86 031,38 € | -18,12% | -21,46% | -6,98% | 0/3/15 |

## Por CPV (≥3 unidades)

| CPV | Unidades | Média | Mediana | Total | Ponderada | % médio | % mediano | Acima/igual/abaixo |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 09310000-5 Electricidade | 5 | -287 782,10 € | -373 314,04 € | -1 438 910,49 € | -25,61% | -61,10% | -79,26% | 0/1/4 |
| 30192000-1 Material de escritório | 3 | -525,06 € | -460,18 € | -1 575,18 € | -14,53% | -11,29% | -16,48% | 0/1/2 |
| 33000000-0 Equipamento médico, medicamentos e produtos para cuidados pessoais | 7 | -135,71 € | 0,00 € | -950,00 € | -0,76% | -13,57% | 0,00% | 0/6/1 |
| 33600000-6 Produtos farmacêuticos | 26 | -432 550,25 € | -10 483,96 € | -11 246 306,43 € | -78,19% | -53,68% | -77,24% | 0/6/20 |
| 72000000-5 Serviços de TI: consultoria, desenvolvimento de software, Internet e apoio | 3 | 0,00 € | 0,00 € | 0,00 € | 0,00% | 0,00% | 0,00% | 0/3/0 |

## Maiores desvios face ao preço base (revisar a estimativa, não imputar conduta)

| Contrato(s) | Entidade | Objeto | Procedimento | Preço base | Contratual | Diferença | % | Fonte oficial |
|---|---|---|---|---:|---:|---:|---:|---|
| 12397876 | Instituto Português de Oncologia de Coimbra Francisco Gentil, EPE | AL B) EXCL SPMS (2023_0491) VARIOS | Ao abrigo de acordo-quadro (art.º 259.º) | 4 530 880,28 € | 461 717,34 € | -4 069 162,94 € | -89,81% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12397876 |
| 12712933 | Unidade Local de Saúde do Alentejo Central, EPE | Convite à apresentação de propostas ao abrigo do(s) acordo(s)-quadro 2024/1047 - Contracet | Ao abrigo de acordo-quadro (art.º 259.º) | 3 561 984,04 € | 992,58 € | -3 560 991,46 € | -99,97% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12712933 |
| 12584197 | Unidade Local de Saúde de Gaia/Espinho, EPE | Aquisição do Sistema Nervoso Central AQ2024/436 | Ao abrigo de acordo-quadro (art.º 259.º) | 2 477 320,04 € | 6 895,33 € | -2 470 424,71 € | -99,72% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12584197 |
| 12462655 | Município de Vila de Rei | Fornecimento de Eletricidade para instalações municipais (BTN), ao abrigo do Acordo Quadro | Ao abrigo de acordo-quadro (art.º 259.º) | 471 000,00 € | 86 923,21 € | -384 076,79 € | -81,54% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12462655 |
| 12462168 | Município de Vila de Rei | Fornecimento de Eletricidade para instalações municipais (BTN-IP, BTN, BTE e MT), ao abrig | Ao abrigo de acordo-quadro (art.º 259.º) | 471 000,00 € | 92 590,34 € | -378 409,66 € | -80,34% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12462168 |
| 12463123 | Município de Vila de Rei | Fornecimento de Eletricidade para instalações municipais (BTE), ao abrigo do Acordo Quadro | Ao abrigo de acordo-quadro (art.º 259.º) | 471 000,00 € | 97 685,96 € | -373 314,04 € | -79,26% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12463123 |
| 12567629 | Unidade Local de Saúde de São José, E. P. E. | Aquisição de Medicação antialérgica, vitaminas e sais minerais | Ao abrigo de acordo-quadro (art.º 259.º) | 352 288,51 € | 10 599,40 € | -341 689,11 € | -96,99% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12567629 |
| 12428832 | Município de Cascais | Empreitada de Conceção - Construção de Obra de Edifício de Habitação Municipal na Rua Cabo | Concurso público | 2 120 000,00 € | 1 788 145,37 € | -331 854,63 € | -15,65% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12428832 |
| 12668355 | Unidade Local de Saúde de São José, E. P. E. | AQUISIÇÃO DE MEDICAMENTOS DO GRUPO 4; SANGUE - AQ 2023/304 | Ao abrigo de acordo-quadro (art.º 259.º) | 321 392,47 € | 3 572,97 € | -317 819,50 € | -98,89% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12668355 |
| 12463820 | Município de Vila de Rei | Fornecimento de Eletricidade para instalações municipais (MT), ao abrigo do Acordo Quadro  | Ao abrigo de acordo-quadro (art.º 259.º) | 471 000,00 € | 167 890,00 € | -303 110,00 € | -64,35% | https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12463820 |

## Limitações

- Preço base é estimativa/teto do procedimento, não preço de mercado/varejo;
  desconto face à base não é poupança provada e ausência de desconto não é
  sobrepreço provado.
- Sem quantidades/unidades/especificações não há preço unitário comparável;
  objetos genéricos ("VARIOS", "Produtos de limpeza") impedem pareamento
  externo inequívoco neste recorte.
- **Risco da ausência de valor unitário:** sem quantidade, unidade,
  especificação e preço unitário publicados, não é possível verificar se
  cada item foi comprado acima do preço de mercado, comparar fornecedores
  item a item, nem detetar redução de quantidade ou de
  qualidade/especificação mantendo o valor total. Um contrato abaixo do
  preço base pode, mesmo assim, esconder sobrepreço unitário; e um total
  aparentemente baixo pode resultar de menos itens entregues. É um risco
  de transparência e de auditoria — sinal de revisão que exige caderno de
  encargos, proposta vencedora e faturas/entregas para confirmar —, não
  prova de irregularidade.
- Colapso de lotes usa proxy (entidade + base + objeto idênticos), pois o
  recorte não traz ID de procedimento; lotes com objeto ligeiramente
  diferente (ex.: eletricidade BTN/BTE/MT com a mesma base) não foram
  colapsados, por conservadorismo — a média principal pode ainda conter
  alguma duplicação de base nesses casos.
- Recorte parcial (120 contratos), não a base completa do Portal BASE.
- Licença proprietária de Geovane Oliveira; contacto/remoção RGPD pelas
  Issues de geovanidps/lupa-pt.
