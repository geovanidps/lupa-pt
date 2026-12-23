import yaml

DEFAULTS = {
    "regra1_fracionamento": {"janela_dias": 90, "min_contratos": 3,
        "procedimentos": ["ajuste_direto", "consulta_previa"],
        "limites_ccp_eur": {"ajuste_direto": 20000, "consulta_previa": 75000},
        "fracao_limite_alerta": 0.8},
    "regra2_concentracao": {"valor_minimo_eur": 50000, "concentracao_maxima": 0.70},
    "regra3_aditivos": {"percentil": 95},
    "regra4_nomeacoes": {"janela_transicao_dias": 60, "min_nomeacoes_lote": 3,
        "min_rotatividade_cargo": 3},
    "similaridade": {"tfidf_minima": 0.85},
    "isolation_forest": {"contamination": 0.1, "min_amostras_grupo": 8},
}


def load_thresholds(path=None):
    cfg = {k: dict(v) for k, v in DEFAULTS.items()}
    if path:
        with open(path, encoding="utf-8") as fh:
            loaded = yaml.safe_load(fh) or {}
        for key, value in loaded.items():
            if isinstance(value, dict) and key in cfg:
                cfg[key].update(value)
            else:
                cfg[key] = value
    return cfg
