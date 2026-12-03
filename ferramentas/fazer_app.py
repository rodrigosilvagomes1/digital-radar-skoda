"""Gera a web app do Digital Radar Škoda (index.html e sw.js) a partir da versão do cliente.

Uso: python3 -I ferramentas/fazer_app.py <cliente.html> docs
  <cliente.html>  a versão do cliente: a página lida inteira do artefacto (começa por <!doctype)
                  ou a saída do script da pesquisa diária (só o corpo da página)
  docs            a pasta publicada pelo GitHub Pages (tem manifest.webmanifest e a pasta icones)

Não mexe no conteúdo da página: tira-lhe o invólucro, volta a pô-lo e junta no <head> o nome da app,
o manifesto, os ícones e o registo do service worker (que guarda a última versão para abrir sem rede).
Acaba com uma linha que começa por «ok». Se disser «ERRO», a página lida não estava completa: não publicar."""
import hashlib, json, os, re, sys

ENTRADA, APP = sys.argv[1:3]
MARCA = '<script type="application/json" id="instantanea">'
INVOLUCRO = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,'
             'initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;'
             'padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
             'html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,'
             'BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}'
             '[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>')
FIM = "</body></html>"
CABECA = """<title>Digital Radar Škoda</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#333333">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Radar Škoda">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="icones/favicon-32.png">
<link rel="apple-touch-icon" href="icones/apple-touch-icon.png">
<script>if ("serviceWorker" in navigator && window.isSecureContext) { addEventListener("load", function(){ navigator.serviceWorker.register("sw.js").catch(function(){}); }); }</script>
"""
SW = """/* Service worker da web app do Digital Radar Škoda: com rede, abre sempre a versão publicada;
   sem rede, abre a última versão guardada. Gerado por ferramentas/fazer_app.py: não editar à mão. */
const CACHE = "radar-skoda-@@VERSAO@@";
const BASE = ["./", "./manifest.webmanifest", "./icones/icone-192.png", "./icones/icone-512.png",
              "./icones/icone-maskable-512.png", "./icones/apple-touch-icon.png", "./icones/favicon-32.png"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(BASE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith("radar-skoda-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r, {cache: "no-cache"}).then(resp => {
      if (resp.ok) { const copia = resp.clone(); caches.open(CACHE).then(c => c.put("./", copia)); }
      return resp;
    }).catch(() => caches.match("./").then(m => m || caches.match(r))));
    return;
  }
  e.respondWith(caches.match(r).then(m => m || fetch(r)));
});
"""


def erro(m):
    sys.exit("ERRO: " + m + "; não publicar")


h = open(ENTRADA, encoding="utf-8").read()
if h.lstrip().lower().startswith("<!doctype"):
    if h.count("<body>") != 1:
        erro("a página não tem um único <body>")
    corpo = re.sub(r"</body>\s*</html>\s*$", "", h.split("<body>", 1)[1])
else:
    corpo = h
if corpo.count(MARCA) != 1:
    erro("bloco de dados não encontrado (página incompleta?)")
i = corpo.index(MARCA) + len(MARCA)
j = corpo.find("</script>", i)
if j < 0:
    erro("o bloco de dados não acaba")
try:
    dados = json.loads(corpo[i:j])
except ValueError:
    erro("o bloco de dados não se lê")
for k in ("refs", "tv", "atualizacoes", "ranking"):
    if not isinstance(dados.get(k), dict):
        erro("faltam os dados «%s»" % k)
if re.sub(r"\s", "", corpo[j + len("</script>"):]):
    erro("há conteúdo depois do bloco de dados")
if "window.RADAR_IMAGENS" not in corpo:
    erro("a página não tem as imagens das campanhas")
if "<head>" in corpo or "<body>" in corpo:
    erro("a página tem um segundo <head> ou <body>")
for f in ("manifest.webmanifest", "icones/icone-192.png", "icones/icone-512.png", "icones/icone-maskable-512.png",
          "icones/apple-touch-icon.png", "icones/favicon-32.png"):
    if not os.path.exists(os.path.join(APP, f)):
        erro("falta %s na pasta da app" % f)
pagina = INVOLUCRO.replace("<style>", CABECA + "<style>", 1) + corpo + FIM   # depois do charset e do viewport
open(os.path.join(APP, "index.html"), "w", encoding="utf-8").write(pagina)
versao = hashlib.sha256(pagina.encode("utf-8")).hexdigest()[:12]
open(os.path.join(APP, "sw.js"), "w", encoding="utf-8").write(SW.replace("@@VERSAO@@", versao))
print("ok", dados.get("versao", "(sem versão)"), "|", len(dados["refs"]), "refs e", len(dados["tv"]), "tv na base de dados |",
      len(dados["atualizacoes"]), "dias | cache", versao, "|", len(pagina.encode("utf-8")), "bytes")
