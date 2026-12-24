"""Camada de correlação com níveis de evidência explícitos.

Níveis:
- direta_confirmada: mesmo identificador oficial (NIPC de pessoa coletiva ou
  ID de contrato/diploma) em registos oficiais citados.
- indireta_documentada: vínculo publicado em fonte oficial pública (ex.: ato
  oficial que nomeia a mesma pessoa para órgão e a liga a entidade), sempre
  com link oficial; nunca inferido.
- sem_correlacao_confirmada: nenhuma evidência oficial checada liga os
  registos. É o nível por omissão.

Parentesco e amizade NUNCA são inferidos: mesmo sobrenome, mesmo gabinete ou
coincidência temporal não provam parentesco nem amizade. Não existe fonte
oficial pública geral que declare parentesco/amizade entre nomeados,
funcionários e titulares de empresas (o RCBE é restrito); sem documento
oficial público que o declare expressamente, o sistema afirma apenas que
não há correlação confirmada.
"""
from collections import defaultdict

NIVEL_DIRETA = "direta_confirmada"
NIVEL_INDIRETA = "indireta_documentada"
NIVEL_SEM = "sem_correlacao_confirmada"

SEM_FONTE_PARENTESCO = (
    "Parentesco/amizade: não há fonte oficial pública que declare parentesco "
    "ou amizade neste caso; mesmo sobrenome ou coincidência não prova "
    "parentesco nem amizade e o sistema não infere essa relação.")


def supplier_entity_links(contracts):
    """Terceiro (fornecedor) ↔ entidades: direta confirmada pelo mesmo NIPC
    oficial do fornecedor nos registos do Portal BASE citados."""
    by_supplier = defaultdict(list)
    for c in contracts:
        by_supplier[c.nipc_adjudicatario].append(c)
    links = []
    for nipc, group in sorted(by_supplier.items()):
        entidades = sorted({c.nipc_adjudicante for c in group})
        links.append({
            "tipo": "fornecedor_entidades", "nivel_evidencia": NIVEL_DIRETA,
            "fornecedor_nipc": nipc,
            "fornecedor_nome": group[0].nome_adjudicatario,
            "entidades_nipc": entidades,
            "contratos": sorted(c.id for c in group),
            "valor_total_eur": round(sum(c.preco_contratual for c in group), 2),
            "evidencia": ("Mesmo NIPC oficial do fornecedor nos registos do "
                          "Portal BASE citados; correlação apenas contratual."),
            "links_oficiais": sorted({c.url_oficial for c in group if c.url_oficial}),
            "parentesco_amizade": SEM_FONTE_PARENTESCO})
    return links


def appointee_links(appointments, contracts):
    """Nomeado ↔ contratos/fornecedores: sem fonte oficial pública que ligue
    nomeado a empresa/contrato, o nível é sempre sem_correlacao_confirmada.
    Nomeado ↔ gabinete/diploma: direta confirmada pelo ato oficial citado."""
    links = []
    for a in appointments:
        links.append({
            "tipo": "nomeado_gabinete", "nivel_evidencia": NIVEL_DIRETA,
            "nome": a.nome_completo, "cargo": a.cargo,
            "gabinete_ou_orgao": a.gabinete_ou_orgao,
            "diploma_referencia": a.diploma_referencia,
            "evidencia": "Ato de nomeação publicado na fonte oficial citada.",
            "links_oficiais": [a.url_fonte] if a.url_fonte else []})
    links.append({
        "tipo": "nomeados_contratos_fornecedores",
        "nivel_evidencia": NIVEL_SEM,
        "evidencia": ("Sem correlação direta confirmada nesta fonte: nenhum "
                      "registo oficial analisado liga nomeados/funcionários a "
                      "fornecedores ou contratos do recorte."),
        "parentesco_amizade": SEM_FONTE_PARENTESCO,
        "links_oficiais": []})
    return links


def correlation_summary(contracts, appointments):
    sup = supplier_entity_links(contracts)
    app = appointee_links(appointments, contracts)
    multi = [s for s in sup if len(s["entidades_nipc"]) >= 2]
    return {
        "niveis": {
            NIVEL_DIRETA: "mesmo identificador oficial em registos oficiais citados",
            NIVEL_INDIRETA: "vínculo publicado em fonte oficial pública, com link",
            NIVEL_SEM: "nenhuma evidência oficial checada liga os registos"},
        "fornecedores_com_varias_entidades": len(multi),
        "ligacoes_fornecedor_entidades": sup,
        "ligacoes_nomeados": app,
        "parentesco_amizade": SEM_FONTE_PARENTESCO}
