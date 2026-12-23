"""DevOps: valida o painel de homologação com dados reais confirmados."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")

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
    assert c["contratos"] == len(d["contracts"]) == 72
    assert c["nomeacoes"] == len(d["appointments"]) == 108
    assert len(c["alertas"]) == 49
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
    assert c["nos_grafo"] == 352 and c["arestas_grafo"] == 360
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
    assert len(d["sources"]) == 21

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
    for rel in ["README.md"]:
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
