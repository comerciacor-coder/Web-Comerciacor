// Catálogo de electrodomésticos (/catalogo/): búsqueda, categorías, marcas y subcategorías.
// Los productos vienen de /assets/datos/catalogo-electro.json (generado con fuente/importar_catalogo_electro.py).
(function () {
  var raiz = document.getElementById('cat');
  if (!raiz) return;
  var WA = raiz.getAttribute('data-wa');
  var LABEL = { 'Aires Acondicionados': 'Aires', 'Refrigeración': 'Neveras y frío', 'Lavado': 'Lavadoras' };
  var ICONO = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.2h.01c5.46 0 9.91-4.45 9.91-9.91A9.85 9.85 0 0 0 12.04 2Zm0 18.15h-.01a8.23 8.23 0 0 1-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 2.2 0 4.27.86 5.83 2.42a8.18 8.18 0 0 1 2.41 5.83c0 4.54-3.7 8.23-8.23 8.23Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.25-.64.81-.79.97-.14.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.01-.38.11-.51.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56-.43h-.48a.92.92 0 0 0-.67.31c-.23.25-.87.85-.87 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.24 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.29Z"/></svg>';
  var $grid = document.getElementById('cat-grid'), $cuenta = document.getElementById('cat-cuenta');
  var $cats = document.getElementById('cat-cats'), $subs = document.getElementById('cat-subs'), $marcas = document.getElementById('cat-marcas');
  var $q = document.getElementById('cat-q');
  var DATA = [], st = { c: '', s: '', m: '', q: '' };

  var wa = function (msg) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(msg); };
  var norm = function (t) { return (t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/["”″]/g, ' pulgadas '); };
  var esc = function (t) { return String(t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var gar = function (g) { if (!g) return ''; if (g.indexOf('/') > -1) return 'Garantía de fábrica'; return 'Garantía ' + g + ' meses'; };

  // Filtros en la dirección (?c=Lavado&m=Mabe&q=18 kg) para poder compartir enlaces
  try {
    var u = new URLSearchParams(location.search);
    st.c = u.get('c') || ''; st.s = u.get('s') || ''; st.m = u.get('m') || ''; st.q = u.get('q') || '';
    $q.value = st.q;
  } catch (e) {}
  function syncUrl() {
    try {
      var u = new URLSearchParams();
      if (st.c) u.set('c', st.c); if (st.s) u.set('s', st.s); if (st.m) u.set('m', st.m); if (st.q) u.set('q', st.q);
      history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : ''));
    } catch (e) {}
  }

  function ficha(label, activo, n, alClic) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'cat-ficha'; b.setAttribute('aria-pressed', activo ? 'true' : 'false');
    b.innerHTML = esc(label) + (n != null ? ' <small>' + n + '</small>' : '');
    b.addEventListener('click', alClic);
    return b;
  }

  function pintarFichas() {
    var base = DATA.filter(function (p) { return !st.m || p.b === st.m; });
    var cats = [], cc = {};
    base.forEach(function (p) { if (!cc[p.c]) { cc[p.c] = 0; cats.push(p.c); } cc[p.c]++; });
    if (st.c && !cc[st.c]) { st.c = ''; st.s = ''; }
    $cats.innerHTML = '';
    $cats.appendChild(ficha('Todos', !st.c, base.length, function () { st.c = ''; st.s = ''; actualizar(); }));
    cats.forEach(function (c) { $cats.appendChild(ficha(LABEL[c] || c, st.c === c, cc[c], function () { st.c = c; st.s = ''; actualizar(); })); });

    var marcas = [], mc = {};
    DATA.forEach(function (p) { if (st.c && p.c !== st.c) return; if (!mc[p.b]) { mc[p.b] = 0; marcas.push(p.b); } mc[p.b]++; });
    marcas.sort(function (a, b) { return mc[b] - mc[a]; });
    $marcas.innerHTML = '';
    if (marcas.length > 1 || st.m) {
      $marcas.appendChild(ficha('Todas las marcas', !st.m, null, function () { st.m = ''; actualizar(); }));
      marcas.forEach(function (m) { $marcas.appendChild(ficha(m, st.m === m, mc[m], function () { st.m = m; actualizar(); })); });
    }

    $subs.innerHTML = '';
    if (st.c) {
      var subs = [], sc = {};
      base.forEach(function (p) { if (p.c === st.c && p.s) { if (!sc[p.s]) { sc[p.s] = 0; subs.push(p.s); } sc[p.s]++; } });
      if (subs.length > 1) {
        $subs.appendChild(ficha('Todo ' + (LABEL[st.c] || st.c).toLowerCase(), !st.s, null, function () { st.s = ''; actualizar(); }));
        subs.forEach(function (s) { $subs.appendChild(ficha(s, st.s === s, sc[s], function () { st.s = s; actualizar(); })); });
      }
    }
    [$cats, $marcas, $subs].forEach(function (caja) {
      var on = caja.querySelector('[aria-pressed="true"]');
      if (on) caja.scrollLeft = on.offsetLeft - caja.clientWidth / 2 + on.offsetWidth / 2;
    });
  }

  function pintarGrid() {
    var pal = norm(st.q).split(/\s+/).filter(Boolean);
    var lista = DATA.filter(function (p) {
      if (st.c && p.c !== st.c) return false;
      if (st.s && p.s !== st.s) return false;
      if (st.m && p.b !== st.m) return false;
      if (!pal.length) return true;
      var t = norm(p.n + ' ' + p.c + ' ' + p.s + ' ' + p.b);
      return pal.every(function (w) { return t.indexOf(w) > -1; });
    });
    $cuenta.textContent = lista.length === 1 ? '1 producto' : lista.length + ' productos';
    if (!lista.length) {
      $grid.innerHTML = '<div class="cat-vacio"><h3>No encontramos productos</h3><p>Prueba con otra palabra o escríbenos y te ayudamos.</p></div>';
      return;
    }
    $grid.innerHTML = lista.map(function (p) {
      var msg = 'Hola, me interesa este producto ' + p.b + ' a crédito: ' + p.n + ' (ref. ' + p.id + '). ¿Precio y cuotas?';
      var g = gar(p.g);
      return '<article class="cat-tarjeta">' +
        '<div class="cat-foto"><span class="cat-marca">' + esc(p.b) + '</span>' +
          (p.f ? '<img loading="lazy" decoding="async" width="400" height="400" src="' + esc(p.f) + '" alt="' + esc(p.n) + '">' : '') +
        '</div>' +
        '<div class="cat-cuerpo"><h3 title="' + esc(p.n) + '">' + esc(p.n) + '</h3>' +
          (g ? '<p class="cat-garantia">' + g + '</p>' : '') +
          '<a class="boton boton-wa" href="' + esc(wa(msg)) + '" target="_blank" rel="noopener">' + ICONO + '<span>Cotizar a crédito</span></a>' +
        '</div></article>';
    }).join('');
  }

  function actualizar() { pintarFichas(); pintarGrid(); syncUrl(); }

  var t;
  $q.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { st.q = $q.value.trim(); pintarGrid(); syncUrl(); }, 150); });

  fetch(raiz.getAttribute('data-datos'))
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { DATA = d; actualizar(); })
    .catch(function () { $cuenta.textContent = 'No pudimos cargar el catálogo. Escríbenos por WhatsApp y te enviamos las referencias.'; });
})();
