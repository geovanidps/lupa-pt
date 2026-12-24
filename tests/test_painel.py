"""DevOps: valida o painel de homologação com dados reais confirmados."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_hp = ROOT / "homologacao/index.html"
HTML = (_hp if _hp.exists() else ROOT / "index.html").read_text(encoding="utf-8")

def embedded():
    m = re.search(r"const DATA=(\{.*?\});\n", HTML, re.S)
    assert m, "DATA embutido não encontrado"
    return json.loads(m.group(1))

def cli():
    out = subprocess.run([sys.executable, "-m", "lupa_pt.cli"], cwd=ROOT,
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)

def test_json_embutido_igual_cli_e_real():
    d = embedded()
    assert d["cli"] == cli()
    assert d["cli"]["origem_dados"] == "real_oficial"
    assert d["contracts"] == json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
    assert d["appointments"] == json.loads((ROOT/"data/real/appointments.json").read_text(encoding="utf-8"))

def test_kpis_e_alertas():
    d = embedded(); c = d["cli"]
    assert c["contratos"] == len(d["contracts"]) == 120
    assert c["nomeacoes"] == len(d["appointments"]) == 108
    assert len(c["alertas"]) == 67
    assert all(a["tipo"] == "sinal_de_revisao" for a in c["alertas"])
    assert all(x["origem"] == "real_oficial" for x in d["contracts"] + d["appointments"])
    assert all(x["url_oficial"].startswith("https://www.base.gov.pt/") for x in d["contracts"])

def test_sem_exemplo_nem_identificador_fiscal_pessoal():
    assert "exemplo" not in HTML.lower()
    d = embedded()
    assert all(x["nipc_adjudicatario"].startswith("5") for x in d["contracts"])
    assert all("ni"+"f_mascarado" not in a for a in d["appointments"])
    assert "NI"+"F" not in HTML
    # rendimento so quando publicado oficialmente: 5 linhas com travessao na fonte
    assert sum(a["rendimento_bruto_eur"] is None for a in d["appointments"]) == 5
    gabinetes = {a["gabinete_ou_orgao"] for a in d["appointments"]}
    assert len(gabinetes) == 9
    assert all(sum(1 for a in d["appointments"] if a["gabinete_ou_orgao"] == g) == 12
               for g in gabinetes)

def test_detalhe_contrato_e_rodape():
    for token in ['id="contratoDetalhe"', "contractDetail", "Sinais de revisão identificados neste contrato",
                  "Estes dados são públicos", "apenas correlaciona dados públicos",
                  "não é prova de irregularidade", "Rendimento bruto oficial"]:
        assert token in HTML, token

def test_teia_nos_arestas_e_fontes():
    d = embedded(); c = d["cli"]
    assert c["nos_grafo"] == 479 and c["arestas_grafo"] == 456
    for token in ['id="teia"', 'id="teiaFiltros"', 'id="teiaDetalhe"',
                  "LUPA_NODE_TYPES", "buildTeia", "sem fonte pública oficial confirmada",
                  "Homônimos nunca são fundidos"]:
        assert token in HTML, token
    for tipo in ["EntidadePublica","Fornecedor","Contrato","Gabinete","Nomeado","Diploma"]:
        assert tipo in HTML

def test_filtros_exportacao_links():
    for token in ['id="fRegra"','id="fScore"','id="fBusca"','id="expJson"','id="expCsv"']:
        assert token in HTML, token
    d = embedded()
    links = [l for a in d["cli"]["alertas"] for l in a["links_oficiais"]]
    assert links and all(l.startswith("https://") for l in links)
    assert all(s["url"].startswith("https://") for s in d["sources"])
    assert len(d["sources"]) == 23

def test_sem_innerhtml_e_js_valido(tmp_path):
    assert "innerHTML" not in HTML
    js = re.search(r"<script>(.*)</script>", HTML, re.S).group(1)
    f = tmp_path / "painel.js"; f.write_text(js, encoding="utf-8")
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr

def test_aviso_e_privacidade():
    assert "sinal de revisão" in HTML and "RGPD" in HTML and "LG"+"PD" not in HTML

def test_so_rgpd_portugal_ue():
    assert "LG"+"PD" not in HTML and "RGPD (Portugal/UE)" in HTML
    for rel in [r for r in ["README.md", "homologacao/HOMOLOGACAO.md"] if (ROOT/r).exists()]:
        assert "LG"+"PD" not in (ROOT / rel).read_text(encoding="utf-8"), rel

def test_detalhe_alerta_passo_a_passo_e_correlacao():
    for token in ['id="alertaDetalhe"', "showAlertDetail", "renderAlertExplanation",
                  "Ver detalhe do alerta", "Detalhe do alerta ",
                  "Por que foi sinalizado", "Limiar configurado", "Valor observado",
                  "Comparação", "Passo a passo", "O que verificar na revisão humana",
                  "O que este sinal NÃO significa",
                  "Correlação com funcionários públicos/nomeados e empresas terceiras",
                  "sem correlação direta confirmada nesta fonte",
                  "Alerta anterior", "Alerta seguinte"]:
        assert token in HTML, token
    d = embedded()
    campos = {"descricao_regra", "limiar_configurado", "valor_observado", "comparacao",
              "passo_a_passo", "o_que_verificar", "o_que_nao_significa", "correlacao"}
    for a in d["cli"]["alertas"]:
        assert campos <= set(a["detalhe"]), a["regra"]
        assert a["detalhe"]["passo_a_passo"] and a["detalhe"]["o_que_verificar"]
        assert "correlação" in a["detalhe"]["correlacao"].lower()
        assert "Não significa irregularidade" in a["detalhe"]["o_que_nao_significa"]
    # contrato lista seus alertas detalhados (mesma função de explicação)
    assert HTML.count("renderAlertExplanation") >= 3

def test_licenca_proprietaria_e_contato_rgpd_issues():
    lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Geovane Oliveira" in lic and "Todos os direitos reservados" in lic
    assert "sem autorização prévia" in lic
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for txt in (readme, HTML):
        assert "geovanidps/lupa-pt" in txt and "Issues" in txt
        assert "a definir" not in txt

def test_seccao_possivel_parentesco_sinal_hipotetico():
    assert 'id="possivel-parentesco"' in HTML
    assert "possível Parentesco" in HTML
    assert "Alerta continua sendo sinal de revisão, nunca prova de desvio" in HTML
    assert "não prova parentesco" in HTML
    assert "sem correlação direta confirmada nesta fonte" in HTML
    # nunca afirmar parentesco/amizade como fato
    baixo = HTML.lower()
    for afirmacao in ["é parente de", "são parentes", "parentesco confirmado",
                      "é amigo de", "são amigos", "amizade confirmada"]:
        assert afirmacao not in baixo, afirmacao
    for proibido in ["MVP", "ALICE", "LG" + "PD", "NI" + "F"]:
        assert proibido not in HTML, proibido

def test_comparacao_precos_referencia_oficial():
    # Recalculo independente: base do procedimento, lotes colapsados
    import statistics, unicodedata
    contracts = json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
    def norm(s):
        s = "".join(ch for ch in unicodedata.normalize("NFKD", s.lower())
                    if not unicodedata.combining(ch))
        return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()
    comparaveis = [c for c in contracts if (c["preco_base"] or 0) > 0]
    assert len(contracts) == 120 and len(comparaveis) == 113
    grupos = {}
    for c in comparaveis:
        grupos.setdefault((c["nipc_adjudicante"], c["preco_base"],
                           norm(c["objeto"])), []).append(c)
    diffs = [sum(x["preco_contratual"] for x in v) - base
             for (_, base, _), v in grupos.items()]
    assert len(diffs) == 98
    assert round(statistics.mean(diffs), 2) == -139168.74
    assert round(statistics.median(diffs), 2) == -118.50
    assert round(sum(diffs), 2) == -13638536.20
    assert (sum(d > 0.005 for d in diffs), sum(abs(d) <= 0.005 for d in diffs),
            sum(d < -0.005 for d in diffs)) == (0, 34, 64)
    rel = (ROOT/"docs/comparacao-precos.md").read_text(encoding="utf-8")
    for txt in (HTML, rel):
        for token in ['comparacao-precos' if txt is HTML else 'Comparação de preços',
                      "-139 168,74 €", "-118,50 €", "-13 638 536,20 €",
                      "-42,89%", "-27,46%", "-1,72%", "0/34/64",
                      "-13 252,75 €", "não é preço de varejo",
                      "comparável externamente", "sinal de revisão",
                      "Risco da ausência de valor unitário",
                      "esconder sobrepreço unitário"]:
            assert token in txt, token
    assert HTML.count('id="comparacao-precos"') == 1
    # maior desvio com link oficial
    assert "12397876" in HTML and "12397876" in rel
    assert "https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id=12397876" in rel

def test_custos_gabinetes_valores_oficiais_e_cobertura():
    import collections
    appts = json.loads((ROOT/"data/real/appointments.json").read_text(encoding="utf-8"))
    gab = collections.defaultdict(list)
    for a in appts: gab[a["gabinete_ou_orgao"]].append(a)
    assert len(gab) == 9 and len(appts) == 108
    com = [a for a in appts if a.get("rendimento_bruto_eur") is not None]
    assert len(com) == 103
    assert round(sum(a["rendimento_bruto_eur"] for a in com), 2) == 444787.17
    assert HTML.count('id="custos-gabinetes"') == 1
    for token in ["Custos e gastos por gabinete", "103 de 108",
                  "444 787,17 €", "62 899,17 €", "42 734,00 €",
                  "12 primeiras linhas", "nunca é estimado",
                  "Contratos públicos ≠ gasto do gabinete",
                  "Não é o custo total", "portugal.gov.pt"]:
        assert token in HTML, token
    # nenhum contrato do recorte é de ministério/gabinete destes 9
    contracts = json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
    assert not [c for c in contracts if "Minist" in c["nome_adjudicante"]
                or "Gabinete" in c["nome_adjudicante"]]
    rel = (ROOT/"docs/custos-gabinetes.md").read_text(encoding="utf-8")
    assert "444 787,17 €" in rel and "103/108" in rel
    readme = (ROOT/"README.md").read_text(encoding="utf-8")
    assert "## Custos e gastos por gabinete" in readme
    for proibido in ["MVP", "ALICE", "LG" + "PD", "NI" + "F"]:
        assert proibido not in HTML, proibido

def test_custos_gastos_contratos_e_nomeacoes():
    import collections, statistics
    contracts = json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
    appts = json.loads((ROOT/"data/real/appointments.json").read_text(encoding="utf-8"))
    assert len(contracts) == 120 and len(appts) == 108
    tot = sum(c["preco_contratual"] or 0 for c in contracts)
    assert round(tot, 2) == 18221836.73
    assert round(sum(c["preco_base"] or 0 for c in contracts), 2) == 33753215.01
    assert sum(1 for c in contracts if (c["preco_base"] or 0) > 0) == 113
    ef = [c for c in contracts if (c.get("preco_total_efetivo") or 0) > 0]
    assert len(ef) == 9
    assert round(sum(c["preco_total_efetivo"] for c in ef), 2) == 200023.21
    vals = [c["preco_contratual"] for c in contracts]
    assert round(statistics.mean(vals), 2) == 151848.64
    assert round(statistics.median(vals), 2) == 9871.00
    def top(chave):
        d = collections.defaultdict(lambda: [0, 0.0])
        for c in contracts:
            d[chave(c)][0] += 1; d[chave(c)][1] += c["preco_contratual"] or 0
        return sorted(d.items(), key=lambda kv: -kv[1][1])[:10]
    ent = top(lambda c: c["nome_adjudicante"])
    assert ent[0][0] == "Município do Seixal" and ent[0][1][0] == 1
    assert round(ent[0][1][1], 2) == 6034158.19
    forn = top(lambda c: c["nome_adjudicatario"])
    assert forn[0][0] == "THAMES Lda"
    proc = top(lambda c: c["procedimento_original"])
    assert proc[0][1][0] == 38 and round(proc[0][1][1], 2) == 7629778.24
    cpv = top(lambda c: c["cpv"])
    assert cpv[0][0] == "45214200-2"
    brutos = [a["rendimento_bruto_eur"] for a in appts
              if a.get("rendimento_bruto_eur") is not None]
    liquidos = [a["rendimento_liquido_eur"] for a in appts
                if a.get("rendimento_liquido_eur") is not None]
    assert len(brutos) == 103 and len(appts) - len(brutos) == 5
    assert round(sum(brutos), 2) == 444787.17
    assert round(sum(liquidos), 2) == 281344.45
    assert round(statistics.mean(brutos), 2) == 4318.32
    assert round(statistics.median(brutos), 2) == 4152.00
    assert round(statistics.mean(liquidos), 2) == 2731.50
    assert round(statistics.median(liquidos), 2) == 2648.25
    assert HTML.count('id="custos-gastos"') == 1
    rel = (ROOT/"docs/custos-gastos.md").read_text(encoding="utf-8")
    for txt in (HTML, rel):
        for token in ["Custos e gastos", "18 221 836,73 €",
                      "33 753 215,01 €", "200 023,21 €", "9 de 120",
                      "151 848,64 €", "9 871,00 €", "Município do Seixal",
                      "THAMES Lda", "444 787,17 €", "281 344,45 €",
                      "5 337 446,04 €", "3 376 133,40 €",
                      "não prova de pagamento", "sinal de revisão"]:
            assert token in txt, token
    for token in ["não afirma despesa real", "Estimativa anual simples",
                  "risco de transparência e de auditoria"]:
        assert token in HTML, token
    # sem regressão: secções vizinhas intactas e únicas
    assert HTML.count('id="custos-gabinetes"') == 1
    assert HTML.count('id="comparacao-precos"') == 1
    assert "innerHTML" not in HTML

def test_gastos_superfluos_classificacao_validada():
    contracts = json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in contracts}
    b_ids = ["12403995","12397260","12390014","12391923","12396094",
             "12436622","12408633","12412984"]
    a_ids = ["12429003","12429142","12445205","12451017","12397704",
             "12414079","12405408","12445950","12380006"]
    assert set(b_ids + a_ids) <= set(by_id)
    total = sum(c["preco_contratual"] or 0 for c in contracts)
    assert round(total, 2) == 18221836.73
    assert round(sum(by_id[i]["preco_contratual"] for i in b_ids), 2) == 146205.98
    assert round(sum(by_id[i]["preco_contratual"] for i in a_ids), 2) == 422016.79
    # objetos-chave conferidos no registo oficial
    assert "catering" in by_id["12403995"]["objeto"].lower()
    assert "Bacalhau Cabaz Natal" in by_id["12397260"]["objeto"]
    assert "Refeitório Escolar" in by_id["12429003"]["objeto"]
    assert "TRANSPORTE DE SUCATA" in by_id["12405408"]["objeto"]
    assert HTML.count('id="gastos-superfluos"') == 1
    rel = (ROOT/"docs/gastos-superfluos.md").read_text(encoding="utf-8")
    for txt in (HTML, rel):
        for token in ["146 205,98 €", "422 016,79 €", "sem evidência",
                      "gasto particular", "ajudas de custo",
                      "12403995", "12397260", "12429003"]:
            assert token in txt, token
    for i in b_ids + a_ids:
        assert by_id[i]["url_oficial"] in rel
    assert "innerHTML" not in HTML
    assert HTML.count('id="custos-gastos"') == 1
    assert HTML.count('id="comparacao-precos"') == 1

def test_conformidade_rgpd_aviso_completo_e_sem_dados_excessivos():
    for token in ['id="privacidade-rgpd"', "Responsável pelo tratamento",
                  "Geovane Oliveira", "art. 6.º, n.º 1, alínea f)",
                  "art. 85.º do RGPD", "Lei n.º 58/2019", "art. 14.º",
                  "Comissão Nacional de Proteção de Dados (CNPD)",
                  "Issues são públicas", "sem cookies próprios",
                  "sem localStorage", "GitHub Pages", "Lei n.º 26/2016",
                  "other-pd", "nunca aos dados oficiais"]:
        assert token in HTML, token
    assert HTML.count('id="privacidade-rgpd"') == 1
    d = embedded()
    # nenhum NIF pessoal: fornecedores/adjudicantes só coletivas (NIPC 5...)
    for c in d["contracts"]:
        assert c["nipc_adjudicatario"].startswith("5") and len(c["nipc_adjudicatario"]) == 9
        assert c["nipc_adjudicante"].startswith("5")
    # nomeações: só campos minimizados, sem contactos/documentos
    permitidos = {"nome_completo", "cargo", "gabinete_ou_orgao", "tipo_ato",
                  "data_efeitos", "diploma_referencia", "url_fonte",
                  "rendimento_bruto_eur", "rendimento_liquido_eur",
                  "rendimento_nota", "origem"}
    for a in d["appointments"]:
        assert set(a) <= permitidos
    for proibido in ["localStorage", "document.cookie", "innerHTML", "gtag"]:
        assert proibido not in HTML or proibido == "localStorage" and "sem localStorage" in HTML
