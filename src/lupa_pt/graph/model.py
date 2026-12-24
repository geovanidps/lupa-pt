"""Grafo NetworkX (exportável para Neo4j). Nós: EntidadePublica, Fornecedor,
Contrato, Gabinete, Nomeado, Diploma. Fonte oficial em cada aresta.
Anti-homonímia: pessoas só fundem com coincidência de órgão/cargo/diploma."""
import networkx as nx


def person_node_id(appointment, existing):
    """Devolve id de nó existente só se houver coincidência além do nome
    (mesmo órgão, mesmo cargo ou mesmo diploma); senão cria nó distinto."""
    for node_id, attrs in existing.items():
        if attrs.get("tipo") != "Nomeado" or attrs.get("nome") != appointment.nome_completo:
            continue
        if (attrs.get("orgao") == appointment.gabinete_ou_orgao
                or attrs.get("cargo") == appointment.cargo
                or appointment.diploma_referencia in attrs.get("diplomas", [])):
            return node_id
    base = f"Nomeado:{appointment.nome_completo}"
    if base not in existing:
        return base
    suffix = 2
    while f"{base}#{suffix}" in existing:
        suffix += 1
    return f"{base}#{suffix}"


def build_graph(contracts, appointments):
    g = nx.MultiDiGraph()
    for c in contracts:
        ent, forn, con = (f"EntidadePublica:{c.nipc_adjudicante}",
                          f"Fornecedor:{c.nipc_adjudicatario}", f"Contrato:{c.id}")
        g.add_node(ent, tipo="EntidadePublica", nipc=c.nipc_adjudicante, nome=c.nome_adjudicante)
        g.add_node(forn, tipo="Fornecedor", nipc=c.nipc_adjudicatario, nome=c.nome_adjudicatario)
        g.add_node(con, tipo="Contrato", valor=c.preco_contratual, objeto=c.objeto)
        g.add_edge(ent, con, relacao="adjudicou", fonte_oficial=c.url_oficial, nivel_evidencia="direta_confirmada")
        g.add_edge(con, forn, relacao="adjudicado_a", fonte_oficial=c.url_oficial, nivel_evidencia="direta_confirmada")
    for a in appointments:
        gab = f"Gabinete:{a.gabinete_ou_orgao}"
        dip = f"Diploma:{a.diploma_referencia}"
        existing = {n: d for n, d in g.nodes(data=True)}
        pes = person_node_id(a, existing)
        if pes not in g:
            g.add_node(pes, tipo="Nomeado", nome=a.nome_completo,
                       orgao=a.gabinete_ou_orgao, cargo=a.cargo, diplomas=[])
        g.nodes[pes]["diplomas"] = list(set(g.nodes[pes].get("diplomas", [])
                                            + [a.diploma_referencia]))
        g.add_node(gab, tipo="Gabinete", nome=a.gabinete_ou_orgao)
        g.add_node(dip, tipo="Diploma", referencia=a.diploma_referencia)
        g.add_edge(dip, pes, relacao=a.tipo_ato, cargo=a.cargo,
                   data=str(a.data_efeitos), fonte_oficial=a.url_fonte, nivel_evidencia="direta_confirmada")
        g.add_edge(pes, gab, relacao="exerce_em", cargo=a.cargo,
                   fonte_oficial=a.url_fonte, nivel_evidencia="direta_confirmada")
    return g


def export_neo4j_cypher(graph):
    lines = []
    for node, attrs in graph.nodes(data=True):
        label = attrs.get("tipo", "No")
        props = {k: v for k, v in attrs.items() if k != "tipo" and not isinstance(v, list)}
        prop_str = ", ".join(f"{k}: {v!r}" for k, v in props.items())
        lines.append(f"MERGE (:{label} {{id: {node!r}" + (f", {prop_str}" if prop_str else "") + "});")
    for u, v, attrs in graph.edges(data=True):
        lines.append(
            f"MATCH (a {{id: {u!r}}}), (b {{id: {v!r}}}) "
            f"MERGE (a)-[:{attrs.get('relacao', 'LIGADO').upper()} "
            f"{{fonte_oficial: {attrs.get('fonte_oficial', '')!r}}}]->(b);")
    return "\n".join(lines)
