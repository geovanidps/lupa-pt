"""Regras de deteção. Cada alerta é um sinal de revisão estatístico,
nunca prova de fraude, crime ou ilegalidade.

Cada alerta traz `detalhe`: regra, limiar configurado, valor observado,
comparação, passo a passo, o que verificar na revisão humana, o que o
sinal NÃO significa e a correlação (só afirmada com evidência oficial
checada; sem ela, "sem correlação direta confirmada nesta fonte").
"""
from collections import defaultdict
from datetime import timedelta
import statistics

from ..models import Alert

SEM_CORRELACAO = ("Sem correlação direta confirmada nesta fonte: nenhum registo "
                  "oficial analisado liga este alerta a um funcionário público/"
                  "nomeado específico nem a outra empresa além dos NIPC e IDs "
                  "citados nas evidências. Não inferir ligação pessoal ou societária.")
NAO_SIGNIFICA = ("Não significa irregularidade, fraude, crime, sonegação ou "
                 "favorecimento provados, nem imputa conduta a pessoa ou "
                 "empresa. É apenas um padrão estatístico no recorte analisado "
                 "que merece conferência humana nos documentos oficiais.")


def _links(contracts):
    return sorted({c.url_oficial for c in contracts if c.url_oficial})


def _detalhe(descricao, limiar, observado, comparacao, passos, verificar,
             correlacao=SEM_CORRELACAO):
    return {"descricao_regra": descricao, "limiar_configurado": limiar,
            "valor_observado": observado, "comparacao": comparacao,
            "passo_a_passo": passos, "o_que_verificar": verificar,
            "o_que_nao_significa": NAO_SIGNIFICA, "correlacao": correlacao}


def rule1_fractioning(contracts, cfg):
    r = cfg["regra1_fracionamento"]
    janela = timedelta(days=r["janela_dias"])
    alerts = []
    by_supplier = defaultdict(list)
    for c in contracts:
        if c.procedimento in r["procedimentos"]:
            by_supplier[(c.nipc_adjudicante, c.nipc_adjudicatario, c.procedimento)].append(c)
    for (ent, forn, proc), group in by_supplier.items():
        group.sort(key=lambda c: c.data_celebracao)
        limite = r["limites_ccp_eur"].get(proc)
        for i, start in enumerate(group):
            window = [c for c in group[i:] if c.data_celebracao - start.data_celebracao <= janela]
            total = sum(c.preco_contratual for c in window)
            if len(window) >= r["min_contratos"] and limite and total >= limite * r["fracao_limite_alerta"]:
                alerts.append(Alert(
                    regra="regra1_fracionamento",
                    titulo=f"Repetição de {proc} ao fornecedor {forn}",
                    score=min(1.0, total / limite),
                    fatores=[f"{len(window)} contratos em {r['janela_dias']} dias",
                             f"soma {total:.2f} EUR vs limite configurável {limite} EUR",
                             f"entidade adjudicante {ent}"],
                    evidencias=[c.id for c in window], links_oficiais=_links(window),
                    detalhe=_detalhe(
                        "Múltiplos ajustes diretos/consultas prévias da mesma entidade ao mesmo fornecedor (NIPC) em janela móvel, com soma próxima ou acima do limite configurável do CCP — padrão compatível com fracionamento, mas também com necessidades recorrentes legítimas.",
                        f"≥{r['min_contratos']} contratos em {r['janela_dias']} dias e soma ≥{r['fracao_limite_alerta']:.0%} do limite de {limite} EUR ({proc})",
                        f"{len(window)} contratos somando {total:.2f} EUR",
                        f"soma {total:.2f} EUR ÷ limite {limite} EUR = {total/limite:.0%} do limite",
                        [f"Agrupados contratos {proc} da entidade {ent} ao fornecedor {forn}.",
                         f"Janela móvel de {r['janela_dias']} dias a partir de {start.data_celebracao}: {len(window)} contratos.",
                         f"Soma da janela {total:.2f} EUR comparada ao limiar {limite*r['fracao_limite_alerta']:.2f} EUR ({r['fracao_limite_alerta']:.0%} de {limite} EUR): limiar atingido."],
                        ["Objetos são a mesma necessidade ou necessidades distintas e imprevisíveis?",
                         "Fundamentação de cada ajuste direto no documento oficial.",
                         "Se somados, exigiriam procedimento mais concorrencial pelo CCP vigente?"])))
                break
    return alerts


def rule2_concentration(contracts, cfg):
    r = cfg["regra2_concentracao"]
    alerts = []
    by_supplier = defaultdict(list)
    for c in contracts:
        by_supplier[c.nipc_adjudicatario].append(c)
    for forn, group in by_supplier.items():
        total = sum(c.preco_contratual for c in group)
        por_entidade = defaultdict(float)
        for c in group:
            por_entidade[c.nipc_adjudicante] += c.preco_contratual
        ent_top, valor_top = max(por_entidade.items(), key=lambda kv: kv[1])
        concentracao = valor_top / total if total else 0
        maior = max(group, key=lambda c: c.preco_contratual)
        novidade = len(group) == 1 and maior.preco_contratual > r["valor_minimo_eur"]
        if concentracao > r["concentracao_maxima"] and total > r["valor_minimo_eur"]:
            nome_forn = maior.nome_adjudicatario or forn
            nome_ent = next((c.nome_adjudicante for c in group
                             if c.nipc_adjudicante == ent_top), "") or ent_top
            outras = [e for e in por_entidade if e != ent_top]
            corr = (f"Correlação confirmada apenas pelo mesmo NIPC oficial do fornecedor "
                    f"({forn}, {nome_forn}) nos contratos citados"
                    + (f", incluindo contratos com outras entidades ({', '.join(sorted(outras))}) no recorte. " if outras else ", todos com a mesma entidade no recorte. ")
                    + "Sem correlação direta confirmada nesta fonte com funcionário público/nomeado específico nem com titulares/donos da empresa (sem fonte pública oficial confirmada).")
            alerts.append(Alert(
                regra="regra2_concentracao",
                titulo=f"Concentração do fornecedor {forn} numa entidade",
                score=round(concentracao, 3),
                fatores=[f"{concentracao:.0%} do valor no recorte ({total:.2f} EUR) na entidade {ent_top}",
                         "único contrato do fornecedor no recorte analisado" if novidade else f"{len(group)} contratos no recorte analisado"],
                evidencias=[c.id for c in group], links_oficiais=_links(group),
                detalhe=_detalhe(
                    "Fornecedor com valor relevante no recorte concentrado numa única entidade pública — pode indicar dependência/recorrência a rever, mas também especialização, contrato-quadro ou recorte pequeno (a base completa pode diluir a concentração).",
                    f"concentração >{r['concentracao_maxima']:.0%} numa entidade e total >{r['valor_minimo_eur']} EUR no recorte",
                    f"{concentracao:.1%} de {total:.2f} EUR na entidade {nome_ent} ({ent_top}); {len(group)} contrato(s) do fornecedor {nome_forn} ({forn}) no recorte",
                    f"{valor_top:.2f} EUR ÷ {total:.2f} EUR = {concentracao:.1%}, acima do limiar de {r['concentracao_maxima']:.0%}; total {total:.2f} EUR acima de {r['valor_minimo_eur']} EUR",
                    [f"Agrupados os {len(group)} contrato(s) do fornecedor {forn} no recorte.",
                     f"Valor por entidade somado; maior entidade: {ent_top} com {valor_top:.2f} EUR.",
                     f"Concentração {concentracao:.1%} > limiar {r['concentracao_maxima']:.0%} e total > {r['valor_minimo_eur']} EUR: sinal disparado. Atenção: é o recorte analisado, não toda a contratação do fornecedor."],
                    ["Na base completa do Portal BASE, o fornecedor tem contratos com outras entidades que diluem a concentração?",
                     "Procedimento foi concorrencial? Quantas propostas?",
                     "Objeto é especializado/urgente que justifique recorrência?"],
                    correlacao=corr)))
    return alerts


def _amendment_growth(c):
    if not c.modificacoes:
        return 0.0
    valor_final = sum(m.get("valor", 0) for m in c.modificacoes) + c.preco_contratual
    crescimento_valor = (valor_final - c.preco_contratual) / c.preco_contratual if c.preco_contratual else 0
    prazo_extra = sum(m.get("prazo_dias", 0) for m in c.modificacoes)
    crescimento_prazo = prazo_extra / c.prazo_dias if c.prazo_dias else 0
    return max(crescimento_valor, crescimento_prazo)


def rule3_amendments(contracts, cfg):
    pct = cfg["regra3_aditivos"]["percentil"]
    alerts = []
    by_cpv = defaultdict(list)
    for c in contracts:
        by_cpv[c.cpv].append(c)
    for cpv, group in by_cpv.items():
        growths = sorted(_amendment_growth(c) for c in group)
        if len(growths) < 4:
            continue
        idx = min(len(growths) - 1, int(round(pct / 100 * (len(growths) - 1))))
        limiar = growths[idx]
        for c in group:
            g = _amendment_growth(c)
            if g > 0 and g >= limiar and g > statistics.median(growths):
                alerts.append(Alert(
                    regra="regra3_aditivos",
                    titulo=f"Aditivo anômalo no contrato {c.id} (CPV {cpv})",
                    score=round(min(1.0, g), 3),
                    fatores=[f"crescimento {g:.0%} por modificações",
                             f"percentil {pct} do CPV: {limiar:.0%}"],
                    evidencias=[c.id], links_oficiais=_links([c]),
                    detalhe=_detalhe(
                        "Modificações contratuais aumentaram valor ou prazo muito acima do típico do mesmo CPV no recorte.",
                        f"crescimento ≥ percentil {pct} do CPV {cpv} ({limiar:.1%}) e acima da mediana ({statistics.median(growths):.1%})",
                        f"crescimento de {g:.1%} por modificações no contrato {c.id}",
                        f"{g:.1%} observado vs {limiar:.1%} (percentil {pct}) vs mediana {statistics.median(growths):.1%}",
                        [f"Calculado o crescimento (valor/prazo) de cada contrato do CPV {cpv} ({len(group)} contratos).",
                         f"Percentil {pct} do grupo: {limiar:.1%}; mediana: {statistics.median(growths):.1%}.",
                         f"Contrato {c.id} cresceu {g:.1%}, atingindo o percentil: sinal disparado."],
                        ["Fundamentação oficial de cada modificação e limites do CCP para modificações.",
                         "Aumento era imprevisível ou já estava no objeto inicial?"])))
    return alerts


def rule4_appointments(appointments, contracts, cfg):
    r = cfg["regra4_nomeacoes"]
    alerts = []
    by_cargo = defaultdict(list)
    for a in appointments:
        if a.tipo_ato == "nomeacao":
            by_cargo[(a.gabinete_ou_orgao, a.cargo)].append(a)
    # Rotatividade só faz sentido em cargo unipessoal: assessores, adjuntos e
    # técnicos especialistas coexistem vários no mesmo gabinete (não é rotatividade).
    unipessoal = ("chefe", "coordenador", "coordenadora", "diretor", "diretora",
                  "presidente", "secretário pessoal", "secretária pessoal")
    for (orgao, cargo), group in by_cargo.items():
        if not cargo.lower().startswith(unipessoal):
            continue
        pessoas = {a.nome_completo for a in group}
        datas = {a.data_efeitos for a in group}
        if len(pessoas) >= r["min_rotatividade_cargo"] and len(datas) >= r["min_rotatividade_cargo"]:
            alerts.append(Alert(
                regra="regra4_rotatividade",
                titulo=f"Alta rotatividade: {cargo} em {orgao}",
                score=min(1.0, len(pessoas) / 5),
                fatores=[f"{len(pessoas)} nomeados distintos para o mesmo cargo em {len(datas)} datas distintas"],
                evidencias=[a.diploma_referencia for a in group],
                links_oficiais=sorted({a.url_fonte for a in group if a.url_fonte}),
                detalhe=_detalhe(
                    "Mesmo cargo no mesmo gabinete/órgão com muitos nomeados distintos em datas distintas — rotatividade a rever (vários titulares simultâneos, ex. assessores, não contam).",
                    f"≥{r['min_rotatividade_cargo']} nomeados distintos em ≥{r['min_rotatividade_cargo']} datas distintas",
                    f"{len(pessoas)} nomeados distintos em {len(datas)} datas para {cargo} em {orgao}",
                    f"{len(pessoas)} pessoas e {len(datas)} datas vs limiar {r['min_rotatividade_cargo']}/{r['min_rotatividade_cargo']}",
                    ["Agrupadas nomeações por gabinete/órgão + cargo.",
                     "Contados nomes distintos e datas de efeitos distintas (simultâneos não são rotatividade).",
                     "Ambos acima do limiar: sinal disparado."],
                    ["Exonerações correspondentes e motivos publicados?",
                     "Cargo é de confiança política, onde rotatividade pode ser esperada?"],
                    correlacao="Correlação confirmada apenas entre os diplomas/nomeações citados (mesmo cargo e órgão). Sem correlação direta confirmada nesta fonte com empresas/fornecedores.")))
    nomeacoes = sorted([a for a in appointments if a.tipo_ato == "nomeacao"],
                       key=lambda a: a.data_efeitos)
    janela = timedelta(days=r["janela_transicao_dias"])
    for i, start in enumerate(nomeacoes):
        lote = [a for a in nomeacoes[i:] if a.data_efeitos - start.data_efeitos <= janela
                and a.gabinete_ou_orgao == start.gabinete_ou_orgao]
        if len(lote) >= r["min_nomeacoes_lote"]:
            alerts.append(Alert(
                regra="regra4_lote_transicao",
                titulo=f"Nomeações em lote em {start.gabinete_ou_orgao}",
                score=min(1.0, len(lote) / 6),
                fatores=[f"{len(lote)} nomeações em {r['janela_transicao_dias']} dias"],
                evidencias=[a.diploma_referencia for a in lote],
                links_oficiais=sorted({a.url_fonte for a in lote if a.url_fonte}),
                detalhe=_detalhe(
                    "Muitas nomeações no mesmo gabinete em janela curta — padrão típico de transição de governo/gabinete, sinalizado só para priorizar conferência dos diplomas.",
                    f"≥{r['min_nomeacoes_lote']} nomeações em {r['janela_transicao_dias']} dias no mesmo gabinete/órgão",
                    f"{len(lote)} nomeações em {start.gabinete_ou_orgao} a partir de {start.data_efeitos}",
                    f"{len(lote)} nomeações vs limiar {r['min_nomeacoes_lote']} em {r['janela_transicao_dias']} dias",
                    [f"Ordenadas nomeações por data; janela de {r['janela_transicao_dias']} dias desde {start.data_efeitos}.",
                     f"Na janela, {len(lote)} nomeações do mesmo gabinete/órgão: acima do limiar."],
                    ["Diplomas, cargos e datas de efeitos de cada nomeação.",
                     "Coincide com início de governo/gabinete (explicação esperada)?",
                     "Algum nomeado acumula cargos ou tem impedimento publicado?"],
                    correlacao="Correlação confirmada apenas temporal e de gabinete entre os diplomas citados. Sem correlação direta confirmada nesta fonte com empresas/fornecedores nem com contratos do recorte.")))
            break
    fornecedores_recorrentes = {c.nipc_adjudicatario for c in contracts
                                if sum(1 for x in contracts
                                       if x.nipc_adjudicatario == c.nipc_adjudicatario) >= 3}
    orgaos_por_pessoa = defaultdict(set)
    for a in appointments:
        orgaos_por_pessoa[a.nome_completo].add(a.gabinete_ou_orgao)
    for nome, orgaos in orgaos_por_pessoa.items():
        if len(orgaos) >= 2 and fornecedores_recorrentes:
            alerts.append(Alert(
                regra="regra4_reaparecimento",
                titulo=f"Reaparecimento de nomeado em vários órgãos: {nome}",
                score=0.6,
                fatores=[f"órgãos: {', '.join(sorted(orgaos))}"],
                evidencias=sorted(orgaos),
                detalhe=_detalhe(
                    "Mesmo nome público nomeado em vários órgãos no recorte. Homônimos nunca são fundidos sem coincidência de cargo, órgão, data ou diploma — pode ser a mesma pessoa ou homônimo.",
                    "≥2 órgãos distintos para o mesmo nome público",
                    f"{len(orgaos)} órgãos: {', '.join(sorted(orgaos))}",
                    f"{len(orgaos)} órgãos vs limiar 2",
                    ["Agrupadas nomeações pelo nome público publicado.",
                     "Contados órgãos distintos acima do limiar: sinal disparado."],
                    ["É a mesma pessoa ou homônimo? Conferir cargo, datas e diplomas.",
                     "Há acumulação ou transição legítima entre órgãos?"],
                    correlacao="Sem correlação direta confirmada nesta fonte com fornecedor recorrente ou empresa: a regra só assinala o reaparecimento do nome; qualquer ligação a empresa exige evidência oficial adicional.")))
    return alerts


def tfidf_similarity_alerts(contracts, cfg):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if len(contracts) < 2:
        return []
    matrix = TfidfVectorizer().fit_transform([c.objeto for c in contracts])
    sims = cosine_similarity(matrix)
    limiar = cfg["similaridade"]["tfidf_minima"]
    alerts = []
    for i in range(len(contracts)):
        for j in range(i + 1, len(contracts)):
            a, b = contracts[i], contracts[j]
            if a.nipc_adjudicatario != b.nipc_adjudicatario and sims[i][j] >= limiar:
                alerts.append(Alert(
                    regra="similaridade_tfidf",
                    titulo="Objetos quase idênticos entre fornecedores distintos",
                    score=round(float(sims[i][j]), 3),
                    fatores=[f"similaridade TF-IDF {sims[i][j]:.2f}",
                             f"fornecedores {a.nipc_adjudicatario} e {b.nipc_adjudicatario}"],
                    evidencias=[a.id, b.id], links_oficiais=_links([a, b]),
                    detalhe=_detalhe(
                        "Descrições de objeto quase idênticas em contratos de fornecedores diferentes (NIPC distintos) — pode ser objeto padronizado/genérico legítimo ou texto copiado a rever.",
                        f"similaridade TF-IDF (cosseno) ≥{limiar:.2f} entre fornecedores distintos",
                        f"similaridade {sims[i][j]:.2f} entre contratos {a.id} e {b.id}",
                        f"{sims[i][j]:.2f} observado vs limiar {limiar:.2f}",
                        [f"Objeto do contrato {a.id} ({a.nome_adjudicatario or a.nipc_adjudicatario}): “{a.objeto}”.",
                         f"Objeto do contrato {b.id} ({b.nome_adjudicatario or b.nipc_adjudicatario}): “{b.objeto}”.",
                         f"TF-IDF + cosseno = {sims[i][j]:.2f} ≥ {limiar:.2f}, com NIPC de fornecedor diferentes: sinal disparado."],
                        ["Objetos são padronizados (ex. mesmo produto/serviço) ou descrição genérica demais?",
                         "Preços, prazos e procedimentos dos dois contratos são comparáveis?",
                         "Entidades adjudicantes são a mesma ou diferentes?"],
                        correlacao=(f"Correlação confirmada apenas textual entre os objetos dos contratos {a.id} e {b.id}, de fornecedores distintos "
                                    f"({a.nipc_adjudicatario} e {b.nipc_adjudicatario}). Sem correlação direta confirmada nesta fonte entre as empresas, "
                                    "os seus titulares ou funcionário público/nomeado específico."))))
    return alerts


def isolation_forest_alerts(contracts, cfg):
    from sklearn.ensemble import IsolationForest
    r = cfg["isolation_forest"]
    alerts = []
    groups = defaultdict(list)
    for c in contracts:
        groups[(c.procedimento, c.cpv)].append(c)
    for (proc, cpv), group in groups.items():
        if len(group) < r["min_amostras_grupo"]:
            continue
        X = [[c.preco_contratual, c.prazo_dias or 0,
              (c.preco_contratual / c.preco_base) if c.preco_base else 1.0] for c in group]
        model = IsolationForest(contamination=r["contamination"], random_state=42)
        labels = model.fit_predict(X)
        precos = [c.preco_contratual for c in group]
        for c, label in zip(group, labels):
            if label == -1:
                ratio = (c.preco_contratual / c.preco_base) if c.preco_base else 1.0
                alerts.append(Alert(
                    regra="isolation_forest",
                    titulo=f"Anomalia estatística ({proc}, CPV {cpv}): contrato {c.id}",
                    score=0.7,
                    fatores=[f"preço contratual {c.preco_contratual:.2f} EUR",
                             f"prazo {c.prazo_dias} dias"],
                    evidencias=[c.id], links_oficiais=_links([c]),
                    detalhe=_detalhe(
                        "Isolation Forest (anomalia não supervisionada) isolou este contrato dos pares do mesmo procedimento e CPV pela combinação preço/prazo/preço-vs-base. É o sinal mais fraco: só diz 'diferente dos pares'.",
                        f"grupo ≥{r['min_amostras_grupo']} contratos (procedimento+CPV), contamination {r['contamination']}",
                        f"contrato {c.id}: {c.preco_contratual:.2f} EUR, prazo {c.prazo_dias} dias, preço/base {ratio:.2f}; grupo de {len(group)} contratos com preços {min(precos):.2f}–{max(precos):.2f} EUR",
                        f"classificado como outlier (-1) entre {len(group)} pares ({proc}, CPV {cpv})",
                        [f"Agrupados {len(group)} contratos por procedimento {proc} e CPV {cpv}.",
                         "Variáveis: preço contratual, prazo e preço contratual ÷ preço base.",
                         f"Isolation Forest (contamination {r['contamination']}) marcou o contrato {c.id} como outlier: sinal disparado."],
                        ["Preço/prazo têm justificação no objeto e na fundamentação oficial?",
                         "Comparar com contratos pares do mesmo CPV fora do recorte."])))
    return alerts


def run_all(contracts, appointments, cfg):
    alerts = []
    alerts += rule1_fractioning(contracts, cfg)
    alerts += rule2_concentration(contracts, cfg)
    alerts += rule3_amendments(contracts, cfg)
    alerts += rule4_appointments(appointments, contracts, cfg)
    alerts += tfidf_similarity_alerts(contracts, cfg)
    alerts += isolation_forest_alerts(contracts, cfg)
    alerts += rule5_supplier_entity_repeat(contracts, cfg)
    alerts += rule6_noncompetitive_share(contracts, cfg)
    alerts += rule7_just_below_threshold(contracts, cfg)
    return sorted(alerts, key=lambda a: a.score, reverse=True)


def rule5_supplier_entity_repeat(contracts, cfg):
    """Repetição fornecedor↔entidade: muitos contratos do mesmo par no recorte.
    Correlação direta confirmada apenas contratual (mesmos NIPC oficiais)."""
    r = cfg.get("regra5_repeticao_fornecedor_entidade", {})
    minimo = r.get("min_contratos_par", 5)
    alerts = []
    by_pair = defaultdict(list)
    for c in contracts:
        by_pair[(c.nipc_adjudicante, c.nipc_adjudicatario)].append(c)
    for (ent, forn), group in sorted(by_pair.items()):
        if len(group) < minimo:
            continue
        total = sum(c.preco_contratual for c in group)
        nome_ent = group[0].nome_adjudicante or ent
        nome_forn = group[0].nome_adjudicatario or forn
        procs = sorted({c.procedimento for c in group})
        alerts.append(Alert(
            regra="regra5_repeticao_fornecedor_entidade",
            titulo=f"Repetição fornecedor–entidade: {nome_forn} × {nome_ent}",
            score=round(min(1.0, len(group) / 10), 3),
            fatores=[f"{len(group)} contratos do mesmo par entidade–fornecedor no recorte",
                     f"valor total {total:.2f} EUR", f"procedimentos: {', '.join(procs)}"],
            evidencias=sorted(c.id for c in group), links_oficiais=_links(group),
            detalhe=_detalhe(
                "O mesmo fornecedor (NIPC oficial) contratou repetidamente com a mesma entidade no recorte — recorrência a rever; pode ser contrato-quadro, especialização ou necessidade continuada legítima.",
                f"≥{minimo} contratos do mesmo par entidade–fornecedor no recorte",
                f"{len(group)} contratos somando {total:.2f} EUR",
                f"{len(group)} contratos vs limiar {minimo}",
                [f"Agrupados contratos por entidade {ent} + fornecedor {forn}.",
                 f"Contados {len(group)} contratos e somado {total:.2f} EUR: acima do limiar."],
                ["Procedimentos foram concorrenciais? Houve acordo-quadro vigente?",
                 "Objetos são recorrentes/continuados ou fracionáveis num só contrato?",
                 "Na base completa, o padrão mantém-se ou é efeito do recorte?"],
                correlacao=(f"Correlação direta confirmada apenas contratual: mesmos NIPC oficiais "
                            f"da entidade ({ent}) e do fornecedor ({forn}) nos registos citados. "
                            "Sem correlação direta confirmada nesta fonte com funcionário público/"
                            "nomeado específico, parentes ou amigos; parentesco/amizade não é "
                            "inferido e não há fonte oficial pública que o declare."))))
    return alerts


def rule6_noncompetitive_share(contracts, cfg):
    """Peso de procedimentos não concorrenciais por entidade vs pares do recorte.
    Referência estatística oficial de contexto: TdC, Relatório de Acompanhamento
    da Contratação Pública abrangida pelas Medidas Especiais (Lei n.º 30/2021) —
    87,1% dos contratos MECP por procedimentos não concorrenciais (subconjunto
    MECP, não é média geral nem limiar legal)."""
    r = cfg.get("regra6_nao_concorrencial", {})
    minimo = r.get("min_contratos_entidade", 8)
    limiar = r.get("quota_maxima", 0.80)
    alerts = []
    by_entity = defaultdict(list)
    for c in contracts:
        by_entity[c.nipc_adjudicante].append(c)
    quotas = {}
    for ent, group in by_entity.items():
        if len(group) >= minimo:
            nc = [c for c in group if c.procedimento in ("ajuste_direto", "consulta_previa")]
            quotas[ent] = (len(nc) / len(group), group, nc)
    if len(quotas) < 2:
        return alerts
    mediana = statistics.median(q for q, _, _ in quotas.values())
    for ent, (quota, group, nc) in sorted(quotas.items()):
        if quota < limiar or quota <= mediana:
            continue
        nome_ent = group[0].nome_adjudicante or ent
        alerts.append(Alert(
            regra="regra6_nao_concorrencial",
            titulo=f"Peso elevado de ajuste direto/consulta prévia: {nome_ent}",
            score=round(quota, 3),
            fatores=[f"{quota:.0%} dos contratos do recorte por ajuste direto/consulta prévia",
                     f"mediana das entidades do recorte: {mediana:.0%}",
                     f"{len(group)} contratos da entidade no recorte"],
            evidencias=sorted(c.id for c in nc), links_oficiais=_links(nc),
            detalhe=_detalhe(
                "Entidade com quota de procedimentos não concorrenciais acima do limiar e da mediana dos pares do recorte. Contexto oficial: o Tribunal de Contas reportou 87,1% de procedimentos não concorrenciais nos contratos ao abrigo das Medidas Especiais (Lei n.º 30/2021) — subconjunto específico, não média geral nem limiar legal.",
                f"quota ≥{limiar:.0%} e acima da mediana dos pares ({mediana:.0%}), com ≥{minimo} contratos",
                f"{quota:.1%} ({len(nc)} de {len(group)} contratos) em {nome_ent} ({ent})",
                f"{quota:.1%} observado vs limiar {limiar:.0%} vs mediana {mediana:.1%}",
                [f"Agrupados {len(group)} contratos da entidade {ent} no recorte.",
                 f"Contados {len(nc)} por ajuste direto/consulta prévia: quota {quota:.1%}.",
                 "Quota acima do limiar e da mediana dos pares: sinal disparado."],
                ["Fundamentação oficial de cada ajuste direto/consulta prévia.",
                 "Objetos de baixo valor/urgentes justificam a quota?",
                 "Na base completa do Portal BASE, a quota mantém-se?"])))
    return alerts


def rule7_just_below_threshold(contracts, cfg):
    """Aglomeração logo abaixo do limite: vários contratos do mesmo par com
    preço entre 80% e 100% do limite configurável do procedimento."""
    r = cfg.get("regra7_logo_abaixo_limite", {})
    minimo = r.get("min_contratos", 3)
    fracao_min = r.get("fracao_minima_limite", 0.8)
    limites = cfg.get("regra1_fracionamento", {}).get("limites_ccp_eur", {})
    alerts = []
    by_pair = defaultdict(list)
    for c in contracts:
        limite = limites.get(c.procedimento)
        if limite and fracao_min * limite <= c.preco_contratual < limite:
            by_pair[(c.nipc_adjudicante, c.nipc_adjudicatario, c.procedimento)].append(c)
    for (ent, forn, proc), group in sorted(by_pair.items()):
        if len(group) < minimo:
            continue
        limite = limites[proc]
        total = sum(c.preco_contratual for c in group)
        alerts.append(Alert(
            regra="regra7_logo_abaixo_limite",
            titulo=f"Contratos logo abaixo do limite de {proc}: {group[0].nome_adjudicatario or forn}",
            score=round(min(1.0, total / limite), 3),
            fatores=[f"{len(group)} contratos entre {fracao_min:.0%} e 100% do limite configurável de {limite} EUR",
                     f"soma {total:.2f} EUR"],
            evidencias=sorted(c.id for c in group), links_oficiais=_links(group),
            detalhe=_detalhe(
                "Vários contratos do mesmo par entidade–fornecedor com preço imediatamente abaixo do limite configurável do procedimento — padrão de aglomeração junto ao limiar a rever; preços de mercado podem coincidir legitimamente com essa faixa.",
                f"≥{minimo} contratos com preço entre {fracao_min:.0%} e 100% de {limite} EUR ({proc})",
                f"{len(group)} contratos somando {total:.2f} EUR",
                f"preços individuais {[round(c.preco_contratual,2) for c in group]} vs limite {limite} EUR",
                [f"Selecionados contratos {proc} do par {ent} × {forn} na faixa {fracao_min:.0%}–100% do limite.",
                 f"Contados {len(group)} contratos: acima do limiar de {minimo}."],
                ["Objetos são a mesma necessidade repartida ou necessidades distintas?",
                 "Preço base e fundamentação oficial de cada contrato.",
                 "Confirmar limite vigente do CCP na fonte oficial."],
                correlacao=(f"Correlação direta confirmada apenas contratual: mesmos NIPC oficiais "
                            f"({ent} × {forn}) nos registos citados. Sem correlação direta confirmada "
                            "nesta fonte com funcionário público/nomeado, parentes ou amigos."))))
    return alerts
