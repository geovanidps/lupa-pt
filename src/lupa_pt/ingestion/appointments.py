"""Extrator de despachos de nomeação/exoneração (Diário da República).
Chama um LLM com saída JSON estrita; sem LLM configurado usa MockLLM
offline (regex) para testes. RGPD: só nome público, cargo, gabinete,
datas e link do diploma."""
import json
import re
from datetime import date
from ..models import Appointment

FIELDS = ["nome_completo", "cargo", "gabinete_ou_orgao", "tipo_ato",
          "data_efeitos", "diploma_referencia", "url_fonte"]
TIPOS = {"nomeacao", "exoneracao", "renovacao"}

PROMPT = (
    "Extraia do despacho oficial apenas JSON estrito com os campos "
    + ", ".join(FIELDS)
    + "; tipo_ato em nomeacao|exoneracao|renovacao; datas ISO. Sem texto extra."
)


class MockLLM:
    """Fallback offline determinístico para testes (não é um LLM real)."""

    def __call__(self, prompt: str, texto: str) -> str:
        def grab(pattern, default=""):
            m = re.search(pattern, texto, re.IGNORECASE)
            return m.group(1).strip() if m else default
        tipo = "nomeacao"
        low = texto.lower()
        if "exoner" in low:
            tipo = "exoneracao"
        elif "renov" in low:
            tipo = "renovacao"
        return json.dumps({
            "nome_completo": grab(r"nome[:\s]+([A-ZÀ-Ú][\wÀ-ú ]+)"),
            "cargo": grab(r"cargo[:\s]+([\wÀ-ú /-]+)"),
            "gabinete_ou_orgao": grab(r"gabinete[:\s]+([\wÀ-ú /-]+)"),
            "tipo_ato": tipo,
            "data_efeitos": grab(r"efeitos a partir de (\d{4}-\d{2}-\d{2})"),
            "diploma_referencia": grab(r"(Despacho n\.º [\w/.-]+)"),
            "url_fonte": grab(r"(https?://\S+)"),
        })


def extract_appointment(texto: str, llm=None) -> Appointment:
    llm = llm or MockLLM()
    data = json.loads(llm(PROMPT, texto))
    missing = [f for f in FIELDS if f not in data]
    if missing:
        raise ValueError(f"JSON do extrator sem campos: {missing}")
    if data["tipo_ato"] not in TIPOS:
        raise ValueError(f"tipo_ato inválido: {data['tipo_ato']}")
    return Appointment(
        nome_completo=data["nome_completo"], cargo=data["cargo"],
        gabinete_ou_orgao=data["gabinete_ou_orgao"], tipo_ato=data["tipo_ato"],
        data_efeitos=date.fromisoformat(data["data_efeitos"]),
        diploma_referencia=data["diploma_referencia"],
        url_fonte=data.get("url_fonte", ""),
    )


def load_appointments(path) -> list[Appointment]:
    with open(path, encoding="utf-8") as fh:
        rows = json.load(fh)
    return [Appointment(**{**r, "data_efeitos": date.fromisoformat(r["data_efeitos"])})
            for r in rows]
