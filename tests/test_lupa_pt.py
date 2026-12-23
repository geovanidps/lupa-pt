from datetime import date
import os

import pytest

from lupa_pt.config import load_thresholds
from lupa_pt.detection import (rule1_fractioning, rule2_concentration,
                               rule3_amendments, rule4_appointments,
                               tfidf_similarity_alerts, isolation_forest_alerts)
from lupa_pt.graph import build_graph, export_neo4j_cypher
from lupa_pt.ingestion import (normalize_contract, load_contracts,
                               load_appointments, extract_appointment)
from lupa_pt.models import Appointment
from lupa_pt.reporting import render_html

ROOT = os.path.join(os.path.dirname(__file__), "..")
CFG = load_thresholds(os.path.join(ROOT, "config", "thresholds.yaml"))
CONTRACTS = load_contracts(os.path.join(ROOT, "data", "samples", "contracts.json"))
APPOINTMENTS = load_appointments(os.path.join(ROOT, "data", "samples", "appointments.json"))


def test_config_thresholds():
    assert CFG["regra1_fracionamento"]["janela_dias"] == 90
    assert CFG["regra2_concentracao"]["valor_minimo_eur"] == 50000
    assert CFG["regra2_concentracao"]["concentracao_maxima"] == 0.70
    assert CFG["regra3_aditivos"]["percentil"] == 95
    assert CFG["regra4_nomeacoes"]["janela_transicao_dias"] == 60


def test_normalize_contract_requires_fields():
    with pytest.raises(ValueError):
        normalize_contract({"id": "x"})


def test_extractor_mock_json_estrito():
    texto = open(os.path.join(ROOT, "data", "samples", "despacho_sintetico.txt"),
                 encoding="utf-8").read()
    a = extract_appointment(texto)
    assert a.nome_completo == "Pessoa Sintética A"
    assert a.tipo_ato == "nomeacao"
    assert a.data_efeitos == date(2026, 1, 10)


def test_regra1_fracionamento():
    alerts = rule1_fractioning(CONTRACTS, CFG)
    assert alerts and alerts[0].tipo == "sinal_de_revisao"
    assert len(alerts[0].evidencias) == 3


def test_regra2_concentracao():
    alerts = rule2_concentration(CONTRACTS, CFG)
    assert any("510000002" in a.titulo for a in alerts)


def test_regra3_aditivos():
    alerts = rule3_amendments(CONTRACTS, CFG)
    assert any("SINT-003-4" in a.evidencias for a in alerts)


def test_regra4_nomeacoes():
    alerts = rule4_appointments(APPOINTMENTS, CONTRACTS, CFG)
    regras = {a.regra for a in alerts}
    assert "regra4_rotatividade" in regras
    assert "regra4_lote_transicao" in regras


def test_tfidf_objetos_similares():
    alerts = tfidf_similarity_alerts(CONTRACTS, CFG)
    assert any(set(a.evidencias) == {"SINT-004-A", "SINT-004-B"} for a in alerts)


def test_isolation_forest():
    alerts = isolation_forest_alerts(CONTRACTS, CFG)
    assert alerts  # outlier sintético no grupo concurso_publico/72000000


def test_homonimo_nao_mescla():
    a1 = Appointment("Pessoa Sintética G", "Adjunto", "Gabinete A", "nomeacao",
                     date(2026, 1, 1), "Despacho n.º 1/2026", "https://example.invalid/1")
    a2 = Appointment("Pessoa Sintética G", "Diretor", "Instituto B", "nomeacao",
                     date(2026, 2, 1), "Despacho n.º 2/2026", "https://example.invalid/2")
    g = build_graph([], [a1, a2])
    nomeados = [n for n, d in g.nodes(data=True) if d.get("tipo") == "Nomeado"]
    assert len(nomeados) == 2  # homonímia sozinha nunca funde


def test_mesma_pessoa_mesmo_orgao_mescla_e_grafo_tem_fonte():
    a1 = Appointment("Pessoa Sintética A", "Chefe de Gabinete", "Gabinete A",
                     "nomeacao", date(2026, 1, 1), "Despacho n.º 1/2026",
                     "https://example.invalid/1")
    a2 = Appointment("Pessoa Sintética A", "Chefe de Gabinete", "Gabinete A",
                     "renovacao", date(2027, 1, 1), "Despacho n.º 9/2027",
                     "https://example.invalid/9")
    g = build_graph(CONTRACTS[:1], [a1, a2])
    nomeados = [n for n, d in g.nodes(data=True) if d.get("tipo") == "Nomeado"]
    assert len(nomeados) == 1
    assert all("fonte_oficial" in d for _, _, d in g.edges(data=True))
    assert "MERGE" in export_neo4j_cypher(g)


def test_painel_html():
    alerts = rule1_fractioning(CONTRACTS, CFG)
    page = render_html(alerts)
    assert "sinal de revisão" in page.lower()
    assert "documento oficial" in page


def test_adaptador_portal_base_campos_confirmados():
    from lupa_pt.ingestion.base_api import normalize_base_record
    raw = {"idContrato": "12345", "tipoprocedimento": "Concurso público",
           "objectoContrato": "Contrato de teste",
           "adjudicante": ["654123987 - Entidade Sintética"],
           "adjudicatarios": ["500045698 - Empresa de Testes"],
           "dataCelebracaoContrato": "18/04/2015",
           "precoContratual": "105000,00", "precoBaseProcedimento": "110000,00",
           "cpv": ["45212410-3 - Obras"], "prazoExecucao": "365"}
    c = normalize_base_record(raw)
    assert c.nipc_adjudicatario == "500045698"
    assert c.preco_contratual == 105000.0
    assert c.data_celebracao == date(2015, 4, 18)

def test_sem_identificador_fiscal_pessoal_no_modelo():
    import dataclasses
    campos = {f.name for f in dataclasses.fields(Appointment)}
    assert not any("ni"+"f" in c for c in campos)
