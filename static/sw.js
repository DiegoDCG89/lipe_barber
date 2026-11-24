/* Service worker da barbearia. Mude VERSAO quando alterar este arquivo ou os arquivos pré-carregados. */
const VERSAO = 'v1';
const CACHE = 'barbearia-' + VERSAO;
const PRE = ['/static/offline.html', '/static/noir.css', '/static/logo.png', '/static/icons/icon-192.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(PRE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('barbearia-') && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;                       // POST (agendar, login...) sempre vai direto para a rede
  const url = new URL(req.url);

  // Páginas: rede primeiro; sem internet, mostra a página "sem conexão". Páginas nunca são guardadas.
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).catch(() => caches.match('/static/offline.html')));
    return;
  }

  // Arquivos estáticos do site e fontes do Google: usa o cache e atualiza em segundo plano.
  const estatico = url.origin === location.origin && url.pathname.startsWith('/static/');
  const fonte = url.hostname === 'fonts.gstatic.com' || url.hostname === 'fonts.googleapis.com';
  if (estatico || fonte) {
    e.respondWith(
      caches.open(CACHE).then(c => c.match(req).then(hit => {
        const rede = fetch(req).then(r => { if (r && (r.ok || r.type === 'opaque')) c.put(req, r.clone()); return r; }).catch(() => hit);
        return hit || rede;
      }))
    );
  }
  // todo o resto (/api, /admin, /minha-conta...) passa direto, sem cache
});
