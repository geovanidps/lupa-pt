"""Testes da evolução 24/12/2026: correlações com nível de evidência,
regras 5–7 e privacidade (sem inferência de parentesco/amizade)."""
import json
import re
from datetime import date
from pathlib import Path

from lupa_pt.config import load_thresholds
from lupa_pt.detection.correlation import (correlation_summary,
                                           supplier_entity_links,
                                           NIVEL_DIRETA, NIVEL_SEM)
from lupa_pt.detection.rules import (rule5_supplier_entity_repeat,
                                     rule6_noncompetitive_share,
                                     rule7_just_below_threshold)
from lupa_pt.graph.model import build_graph
from lupa_pt.models import Appointment, Contract

ROOT = Path(__file__).resolve().parents[1]
CFG = load_thresholds(str(ROOT / "config/thresholds.yaml"))


def contract(cid, ent="500000001", forn="500000002", proc="ajuste_direto",
             preco=1000.0, nome_ent="Município de Exemplo",
             nome_forn="Fornecedor Exemplo Lda"):
    return Contract(id=str(cid), nipc_adjudicante=ent, nipc_adjudicatario=forn,
                    procedimento=proc, objeto="Objeto exemplo",
                    preco_base=preco, preco_contratual=preco, prazo_dias=30,
                    data_celebracao=date(2026, 1, 10),
                    url_oficial=f"https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id={cid}",
                    nome_adjudicante=nome_ent, nome_adjudicatario=nome_forn)


def test_correlacao_fornecedor_direta_so_contratual():
    links = supplier_entity_links([contract(1), contract(2, ent="500000009")])
    assert len(links) == 1
    assert links[0]["nivel_evidencia"] == NIVEL_DIRETA
    assert links[0]["entidades_nipc"] == ["500000001", "500000009"]
    assert "não prova parentesco nem amizade" in links[0]["parentesco_amizade"]


def test_nomeado_sem_correlacao_confirmada_e_sem_parentesco():
    appt = Appointment(nome_completo="Maria Exemplo Silva", cargo="Assessora",
                       gabinete_ou_orgao="Gabinete Exemplo",
                       tipo_ato="nomeacao", data_efeitos=date(2025, 6, 5),
                       diploma_referencia="Despacho nº 1/2025",
                       url_fonte="https://portugal.gov.pt/exemplo")
    # mesmo sobrenome no fornecedor NUNCA cria correlação/parentesco
    resumo = correlation_summary(
        [contract(1, nome_forn="Silva Exemplo Lda")], [appt])
    sem = [l for l in resumo["ligacoes_nomeados"]
           if l["tipo"] == "nomeados_contratos_fornecedores"]
    assert sem and sem[0]["nivel_evidencia"] == NIVEL_SEM
    assert "não infere" in resumo["parentesco_amizade"]


def test_regra5_repeticao_par():
    alerts = rule5_supplier_entity_repeat([contract(i) for i in range(5)], CFG)
    assert len(alerts) == 1
    d = alerts[0].detalhe
    assert d["limiar_configurado"] and d["valor_observado"]
    assert "Sem correlação direta confirmada" in d["correlacao"]
    assert rule5_supplier_entity_repeat([contract(i) for i in range(4)], CFG) == []


def test_regra6_quota_nao_concorrencial_vs_pares():
    contracts = [contract(i, ent="500000001") for i in range(8)]
    contracts += [contract(100 + i, ent="500000777", proc="concurso_publico")
                  for i in range(8)]
    alerts = rule6_noncompetitive_share(contracts, CFG)
    assert len(alerts) == 1
    assert "Tribunal de Contas" in alerts[0].detalhe["descricao_regra"]
    assert "87,1%" in alerts[0].detalhe["descricao_regra"]


def test_regra7_logo_abaixo_limite():
    # limite configurável ajuste direto = 20000; faixa 80%–100%
    alerts = rule7_just_below_threshold(
        [contract(i, preco=19000.0) for i in range(3)], CFG)
    assert len(alerts) == 1
    assert rule7_just_below_threshold(
        [contract(i, preco=5000.0) for i in range(3)], CFG) == []


def test_grafo_arestas_com_nivel_evidencia_e_fonte():
    g = build_graph([contract(1)], [])
    for _, _, attrs in g.edges(data=True):
        assert attrs["nivel_evidencia"] == "direta_confirmada"
        assert attrs["fonte_oficial"].startswith("https://www.base.gov.pt/")


def test_recorte_real_municipal_e_privacidade():
    contracts = json.loads((ROOT / "data/real/contracts.json").read_text())
    mun = [c for c in contracts if c["nome_adjudicante"].startswith(
        ("Município", "Câmara Municipal"))]
    assert len(contracts) == 120 and len(mun) == 48
    assert len({c["nipc_adjudicante"] for c in mun}) == 34
    for c in contracts:  # só pessoa coletiva, sem identificador pessoal
        assert c["nipc_adjudicatario"].startswith("5")
        assert c["url_oficial"].startswith("https://www.base.gov.pt/")
    _hp=ROOT/"homologacao/index.html"
    painel = (_hp if _hp.exists() else ROOT/"index.html").read_text()
    for proibido in ("MVP", "ALICE", "LGPD", "innerHTML"):
        assert proibido not in painel, proibido
    assert "regra interna do sistema disparou" in painel
    assert "nunca são inferidos" in painel
    assert not re.search(r"\bNIF\b", painel)
