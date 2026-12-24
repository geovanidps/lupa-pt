"""Amplia o recorte real oficial com contratos municipais do mesmo ficheiro
anual IMPIC/Portal BASE (dados.gov.pt). Critério reprodutível: entidade
adjudicante cujo nome oficial começa por "Município" ou "Câmara Municipal",
fornecedor pessoa coletiva (NIPC iniciado por 5), quotas por procedimento,
máximo de 6 contratos por município, primeiros registos do ficheiro.
Nenhum identificador fiscal pessoal é recolhido ou exibido."""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_real import stream, ent, proc, norm, ROOT

QUOTAS = {"ajuste_direto": 16, "consulta_previa": 12,
          "concurso_publico": 12, "acordo_quadro": 8}
CAP_MUNICIPIO = 6

def main(zip_path):
    path = ROOT / "data/real/contracts.json"
    contracts = json.loads(path.read_text(encoding="utf-8"))
    seen = {c["id"] for c in contracts}
    got = Counter(); per_mun = Counter(); added = []
    for r in stream(zip_path):
        a, an = ent(r, "adjudicante"); b, _ = ent(r, "adjudicatarios")
        if not (an.startswith("Município") or an.startswith("Câmara Municipal")):
            continue
        if not b.startswith("5") or not r.get("dataCelebracaoContrato"):
            continue
        p = proc(r.get("tipoprocedimento", ""))
        if p not in QUOTAS or got[p] >= QUOTAS[p] or per_mun[a] >= CAP_MUNICIPIO:
            continue
        if str(r["idcontrato"]) in seen:
            continue
        added.append(norm(r)); seen.add(str(r["idcontrato"]))
        got[p] += 1; per_mun[a] += 1
        if all(got[k] >= QUOTAS[k] for k in QUOTAS):
            break
    contracts = sorted(contracts + added,
                         key=lambda c: (c["data_celebracao"], c["id"]))
    path.write_text(json.dumps(contracts, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    print(f"municipais_adicionados={len(added)} quotas={dict(got)} "
          f"municipios={len(per_mun)} total_contratos={len(contracts)}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/contratos2026.zip")
