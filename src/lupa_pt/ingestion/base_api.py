"""Adaptador do Portal BASE apenas com campos confirmados na documentação
oficial da API REST (https://www.base.gov.pt/APIBase2, consulta 22/12/2026).
Sem chamada de rede: a API exige token (_AcessToken) do utilizador."""
from datetime import datetime

from ..models import Contract
from .contracts import normalize_contract

API_BASE_CONFIRMADA = "https://www.base.gov.pt/APIBase2"
ENDPOINTS_CONFIRMADOS = ["GetInfoContrato", "GetInfoAnuncio",
                         "GetInfoModContrat", "GetInfoEntidades"]


def _nipc(valor):
    # Formato confirmado: "500045698 - Empresa de Testes"
    return str(valor).split(" - ")[0].strip()


def _eur(valor):
    return float(str(valor).replace(".", "").replace(",", ".")) if valor else None


def normalize_base_record(raw: dict) -> Contract:
    """Mapeia um registo da API/fichero do Portal BASE para Contract."""
    adjudicatarios = raw.get("adjudicatarios") or [""]
    data = raw.get("dataCelebracaoContrato", "")
    iso = datetime.strptime(data, "%d/%m/%Y").date().isoformat() if "/" in data else data
    return normalize_contract({
        "id": raw.get("idContrato"),
        "nipc_adjudicante": _nipc((raw.get("adjudicante") or [""])[0]),
        "nipc_adjudicatario": _nipc(adjudicatarios[0]),
        "procedimento": str(raw.get("tipoprocedimento", "")).lower()
            .replace(" ", "_").replace("ú", "u"),
        "objeto": raw.get("objectoContrato") or raw.get("descContrato", ""),
        "preco_base": _eur(raw.get("precoBaseProcedimento")),
        "preco_contratual": _eur(raw.get("precoContratual")),
        "prazo_dias": int(raw["prazoExecucao"]) if raw.get("prazoExecucao") else None,
        "data_celebracao": iso,
        "cpv": str((raw.get("cpv") or [""])[0]).split(" - ")[0],
        "url_oficial": f"https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id={raw.get('idContrato')}",
    })
