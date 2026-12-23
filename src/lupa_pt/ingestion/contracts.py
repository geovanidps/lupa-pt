"""Normalizador de contratos. Adaptador desacoplado: aceita registos já
extraídos da fonte oficial (Portal BASE/dados.gov.pt, OCDS) no formato de
data/samples/contracts.json. Não inventa URLs de API nem campos."""
import json
from datetime import date
from ..models import Contract

REQUIRED = ["id", "nipc_adjudicante", "nipc_adjudicatario", "procedimento",
            "objeto", "preco_contratual", "data_celebracao"]


def normalize_contract(raw: dict) -> Contract:
    missing = [f for f in REQUIRED if raw.get(f) in (None, "")]
    if missing:
        raise ValueError(f"contrato sem campos obrigatórios: {missing}")
    return Contract(
        id=str(raw["id"]),
        nipc_adjudicante=str(raw["nipc_adjudicante"]),
        nipc_adjudicatario=str(raw["nipc_adjudicatario"]),
        procedimento=str(raw["procedimento"]).lower().replace(" ", "_"),
        objeto=str(raw["objeto"]),
        preco_base=raw.get("preco_base"),
        preco_contratual=float(raw["preco_contratual"]),
        prazo_dias=raw.get("prazo_dias"),
        data_celebracao=date.fromisoformat(raw["data_celebracao"]),
        cpv=str(raw.get("cpv", "")),
        modificacoes=list(raw.get("modificacoes", [])),
        url_oficial=str(raw.get("url_oficial", "")),
        nome_adjudicante=str(raw.get("nome_adjudicante", "")),
        nome_adjudicatario=str(raw.get("nome_adjudicatario", "")),
        procedimento_original=str(raw.get("procedimento_original", "")),
        data_publicacao=str(raw.get("data_publicacao", "")),
        cpv_descricao=str(raw.get("cpv_descricao", "")),
        fundamentacao=str(raw.get("fundamentacao", "")),
        local_execucao=list(raw.get("local_execucao", [])),
        preco_total_efetivo=raw.get("preco_total_efetivo"),
        estado_contrato=str(raw.get("estado_contrato", "")),
        modificacoes_nota=str(raw.get("modificacoes_nota", "")),
        fonte_dataset=str(raw.get("fonte_dataset", "")),
        origem=str(raw.get("origem", "")),
    )


def load_contracts(path) -> list[Contract]:
    with open(path, encoding="utf-8") as fh:
        return [normalize_contract(r) for r in json.load(fh)]
