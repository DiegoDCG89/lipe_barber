"""PWA: manifesto do app instalável, service worker e página offline.

  /manifest.webmanifest  nome/cores/ícones (o nome vem da aba Config, como no resto do site)
  /sw.js                 service worker (precisa ser servido da raiz para controlar o site todo)
O service worker guarda em cache só arquivos estáticos (css, logo, ícones, fontes). Páginas e /api NUNCA são
guardadas: dados de agenda, conta e painel sempre vêm da rede (ou mostram a página "sem conexão").
"""
from flask import jsonify, make_response, send_from_directory


def register(app, core):
    @app.route("/manifest.webmanifest")
    def manifest():
        try:
            s = core.shop()
            nome, curto = s["name"], s["short_name"]
        except Exception:  # planilha fora do ar: o app ainda precisa de um manifesto válido
            nome = curto = "Barbearia"
        data = {
            "id": "/", "name": nome, "short_name": (curto or nome)[:12], "description": "Agende seu horário na barbearia.",
            "lang": "pt-BR", "dir": "ltr", "start_url": "/?utm_source=pwa", "scope": "/", "display": "standalone",
            "orientation": "portrait", "background_color": "#090706", "theme_color": "#090706",
            "categories": ["lifestyle", "business"],
            "icons": [
                {"src": "/static/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                {"src": "/static/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                {"src": "/static/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ],
            "shortcuts": [
                {"name": "Agendar horário", "url": "/?agendar=1", "icons": [{"src": "/static/icons/icon-192.png", "sizes": "192x192"}]},
                {"name": "Minha conta", "url": "/minha-conta", "icons": [{"src": "/static/icons/icon-192.png", "sizes": "192x192"}]},
            ],
        }
        resp = make_response(jsonify(data))
        resp.headers["Content-Type"] = "application/manifest+json"
        resp.headers["Cache-Control"] = "public, max-age=3600"
        return resp

    @app.route("/sw.js")
    def service_worker():
        resp = make_response(send_from_directory(app.static_folder, "sw.js", mimetype="application/javascript"))
        resp.headers["Cache-Control"] = "no-cache"          # o navegador sempre confere se há versão nova
        resp.headers["Service-Worker-Allowed"] = "/"
        return resp
