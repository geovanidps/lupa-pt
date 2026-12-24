import argparse
import json
import os

from .config import load_thresholds
from .detection import run_all
from .detection.correlation import correlation_summary
from .graph import build_graph
from .ingestion import load_contracts, load_appointments


def main(argv=None):
    parser = argparse.ArgumentParser(prog="lupa-pt")
    parser.add_argument("--samples", default="data/real")
    parser.add_argument("--config", default="config/thresholds.yaml")
    args = parser.parse_args(argv)
    cfg = load_thresholds(args.config if os.path.exists(args.config) else None)
    contracts = load_contracts(os.path.join(args.samples, "contracts.json"))
    appointments = load_appointments(os.path.join(args.samples, "appointments.json"))
    alerts = run_all(contracts, appointments, cfg)
    graph = build_graph(contracts, appointments)
    print(json.dumps({
        "origem_dados": "real_oficial" if "real" in args.samples else "sintetico",
        "contratos": len(contracts), "nomeacoes": len(appointments),
        "nos_grafo": graph.number_of_nodes(), "arestas_grafo": graph.number_of_edges(),
        "alertas": [a.to_dict() for a in alerts],
        "correlacoes": correlation_summary(contracts, appointments),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
