"""Painel local simples: alertas por score, explicação, linha do tempo e
link do documento oficial. FastAPI opcional; render_html é stdlib."""
import html


def render_html(alerts):
    rows = []
    for a in sorted(alerts, key=lambda x: x.score, reverse=True):
        fatores = "".join(f"<li>{html.escape(f)}</li>" for f in a.fatores)
        links = " ".join(f'<a href="{html.escape(u)}">documento oficial</a>'
                         for u in a.links_oficiais)
        evid = ", ".join(html.escape(str(e)) for e in a.evidencias)
        rows.append(
            f"<article><h2>{html.escape(a.titulo)}</h2>"
            f"<p>Regra: {html.escape(a.regra)} · Score: {a.score:.2f} · "
            f"Sinal de revisão (não é prova de irregularidade)</p>"
            f"<ul>{fatores}</ul><p>Evidências: {evid}</p><p>{links}</p></article>")
    return ("<!DOCTYPE html><html lang='pt'><head><meta charset='utf-8'>"
            "<title>lupa-pt — sinais de revisão</title></head><body>"
            "<h1>lupa-pt — sinais de revisão</h1>" + "".join(rows) + "</body></html>")


def create_app(alerts):
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse, JSONResponse
    app = FastAPI(title="lupa-pt")

    @app.get("/", response_class=HTMLResponse)
    def index():
        return render_html(alerts)

    @app.get("/alertas")
    def alertas():
        return JSONResponse([a.to_dict() for a in alerts])

    return app
