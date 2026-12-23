from dataclasses import dataclass, field, asdict
from datetime import date


@dataclass
class Contract:
    id: str
    nipc_adjudicante: str
    nipc_adjudicatario: str
    procedimento: str
    objeto: str
    preco_base: float | None
    preco_contratual: float
    prazo_dias: int | None
    data_celebracao: date
    cpv: str = ""
    modificacoes: list = field(default_factory=list)  # [{valor, prazo_dias, data}]
    url_oficial: str = ""
    nome_adjudicante: str = ""
    nome_adjudicatario: str = ""
    procedimento_original: str = ""
    data_publicacao: str = ""
    cpv_descricao: str = ""
    fundamentacao: str = ""
    local_execucao: list = field(default_factory=list)
    preco_total_efetivo: float | None = None
    estado_contrato: str = ""
    modificacoes_nota: str = ""
    fonte_dataset: str = ""
    origem: str = ""


@dataclass
class Appointment:
    nome_completo: str
    cargo: str
    gabinete_ou_orgao: str
    tipo_ato: str  # nomeacao | exoneracao | renovacao
    data_efeitos: date
    diploma_referencia: str
    url_fonte: str = ""
    rendimento_bruto_eur: float | None = None
    rendimento_liquido_eur: float | None = None
    rendimento_nota: str = "não publicado na fonte"
    origem: str = ""


@dataclass
class Alert:
    regra: str
    titulo: str
    score: float
    fatores: list
    evidencias: list = field(default_factory=list)
    links_oficiais: list = field(default_factory=list)
    tipo: str = "sinal_de_revisao"  # nunca prova de fraude/crime/ilegalidade
    detalhe: dict = field(default_factory=dict)  # limiar/observado/comparação/passos/verificar/não-significa/correlação

    def to_dict(self):
        return asdict(self)
