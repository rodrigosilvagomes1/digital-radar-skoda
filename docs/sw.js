/* Service worker da web app do Digital Radar Škoda: com rede, abre sempre a versão publicada;
   sem rede, abre a última versão guardada. Gerado por ferramentas/fazer_app.py: não editar à mão. */
const CACHE = "radar-skoda-5d5890f0020d";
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
