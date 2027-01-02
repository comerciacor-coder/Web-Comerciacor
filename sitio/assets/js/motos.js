// Motos: filtro por tipo (y por marca en /motos/) y comparador de fichas técnicas de hasta 3 modelos.
// Cada tarjeta trae data-id, data-clase, data-marca y data-fab, y su ficha técnica en <details class="ficha">.
// Lo que el cliente elige para comparar se guarda en el navegador, así puede elegir motos de varias marcas.
(function () {
  var tarjetas = [].slice.call(document.querySelectorAll('.moto[data-id]'));
  if (!tarjetas.length) return;
  var CLAVE = 'comerciacor-comparar', MAX = 3;
  var ORDEN = ['Cilindraje', 'Potencia máxima', 'Torque máximo', 'Transmisión', 'Alimentación', 'Freno delantero',
    'Freno trasero', 'Tanque', 'Peso', 'Altura al sillín', 'Capacidad de carga', 'Velocidad máxima', 'Consumo', 'Autonomía', 'Garantía'];
  var PRINCIPALES = ['Cilindraje', 'Potencia máxima', 'Torque máximo', 'Transmisión', 'Freno delantero', 'Freno trasero', 'Tanque', 'Peso'];

  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // ---------------- Filtros ----------------
  var estado = { clase: '', marca: '' };
  var cuenta = document.getElementById('motos-cuenta');
  var grupos = [].slice.call(document.querySelectorAll('[data-filtro]'));
  function aplicar() {
    var n = 0;
    tarjetas.forEach(function (t) {
      var ok = (!estado.clase || t.getAttribute('data-clase') === estado.clase) &&
        (!estado.marca || t.getAttribute('data-marca') === estado.marca);
      t.hidden = !ok; if (ok) n++;
    });
    [].forEach.call(document.querySelectorAll('section.grupo'), function (s) {
      s.hidden = !s.querySelector('.moto[data-id]:not([hidden])');
    });
    grupos.forEach(function (g) {
      var campo = g.getAttribute('data-filtro');
      [].forEach.call(g.querySelectorAll('button'), function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-valor') === estado[campo]));
      });
    });
    if (cuenta) cuenta.textContent = n === 1 ? '1 moto' : n + ' motos';
  }
  grupos.forEach(function (g) {
    g.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return;
      estado[g.getAttribute('data-filtro')] = b.getAttribute('data-valor');
      aplicar();
      try {
        var u = new URL(location.href);
        ['clase', 'marca'].forEach(function (k) { if (estado[k]) u.searchParams.set(k === 'clase' ? 'tipo' : k, estado[k]); else u.searchParams.delete(k === 'clase' ? 'tipo' : k); });
        history.replaceState(null, '', u);
      } catch (e) { /* sin historial */ }
    });
  });
  try {
    var q = new URLSearchParams(location.search);
    if (q.get('tipo')) estado.clase = q.get('tipo');
    if (q.get('marca')) estado.marca = q.get('marca');
  } catch (e) { /* navegador viejo */ }
  aplicar();

  // ---------------- Comparador ----------------
  function leer() { try { return JSON.parse(localStorage.getItem(CLAVE)) || []; } catch (e) { return []; } }
  function guardar(l) { try { localStorage.setItem(CLAVE, JSON.stringify(l)); } catch (e) { /* modo privado */ } }
  var sel = leer();

  function datosDe(t) {
    var specs = [];
    var dts = t.querySelectorAll('.ficha dt');
    [].forEach.call(dts, function (dt) { specs.push([dt.textContent, dt.nextElementSibling ? dt.nextElementSibling.textContent : '']); });
    var wa = t.querySelector('.boton-wa');
    return {
      id: t.getAttribute('data-id'), nombre: t.querySelector('h2, h3').textContent, marca: t.getAttribute('data-marca'),
      clase: t.getAttribute('data-clase'), img: t.querySelector('.moto-foto img').getAttribute('src'),
      fab: t.getAttribute('data-fab'), wa: wa ? wa.href : '', specs: specs
    };
  }

  var barra = document.createElement('div');
  barra.className = 'comparar-barra'; barra.hidden = true;
  barra.setAttribute('role', 'region'); barra.setAttribute('aria-label', 'Motos para comparar');
  document.body.appendChild(barra);

  var dlg = document.createElement('dialog');
  dlg.className = 'comparador'; dlg.setAttribute('aria-labelledby', 'comparador-titulo');
  document.body.appendChild(dlg);

  function sincronizar() {
    var ids = sel.map(function (m) { return m.id; });
    [].forEach.call(document.querySelectorAll('.comparar-chk'), function (c) {
      c.checked = ids.indexOf(c.value) >= 0;
      c.disabled = !c.checked && sel.length >= MAX;
      c.closest('.comparar').classList.toggle('lleno', c.disabled);
    });
    if (!sel.length) { barra.hidden = true; document.body.classList.remove('con-comparar'); return; }
    barra.hidden = false; document.body.classList.add('con-comparar');
    var items = sel.map(function (m) {
      return '<li><img src="' + esc(m.img) + '" alt=""><span>' + esc(m.marca) + ' ' + esc(m.nombre) + '</span>' +
        '<button type="button" class="quitar" data-id="' + esc(m.id) + '" aria-label="Quitar ' + esc(m.nombre) + '">×</button></li>';
    }).join('');
    var faltan = MAX - sel.length;
    barra.innerHTML = '<div class="contenedor"><ul>' + items + '</ul>' +
      '<p class="comparar-ayuda">' + (sel.length < 2 ? 'Elige al menos 2 motos para comparar.' : (faltan ? 'Puedes agregar ' + faltan + ' más.' : 'Máximo 3 motos.')) + '</p>' +
      '<div class="comparar-botones"><button type="button" class="boton comparar-ver"' + (sel.length < 2 ? ' disabled' : '') + '>Comparar (' + sel.length + ')</button>' +
      '<button type="button" class="comparar-limpiar">Limpiar</button></div></div>';
  }

  document.addEventListener('change', function (ev) {
    var c = ev.target; if (!c.classList || !c.classList.contains('comparar-chk')) return;
    if (c.checked) {
      if (sel.length >= MAX) { c.checked = false; return; }
      sel.push(datosDe(c.closest('.moto')));
    } else {
      sel = sel.filter(function (m) { return m.id !== c.value; });
    }
    guardar(sel); sincronizar();
  });

  barra.addEventListener('click', function (ev) {
    var q = ev.target.closest('.quitar');
    if (q) { sel = sel.filter(function (m) { return m.id !== q.getAttribute('data-id'); }); guardar(sel); sincronizar(); return; }
    if (ev.target.closest('.comparar-limpiar')) { sel = []; guardar(sel); sincronizar(); return; }
    if (ev.target.closest('.comparar-ver')) abrir();
  });

  function abrir() {
    var claves = [];
    // Los datos principales salen siempre; los secundarios solo si todas las motos comparadas los tienen,
    // para no llenar la tabla de filas con "—".
    function tiene(m, k) { return m.specs.some(function (s) { return s[0] === k; }); }
    ORDEN.forEach(function (k) {
      var ok = PRINCIPALES.indexOf(k) >= 0 ? sel.some(function (m) { return tiene(m, k); }) : sel.every(function (m) { return tiene(m, k); });
      if (ok) claves.push(k);
    });
    sel.forEach(function (m) { m.specs.forEach(function (s) {
      if (claves.indexOf(s[0]) < 0 && ORDEN.indexOf(s[0]) < 0 && sel.every(function (o) { return tiene(o, s[0]); })) claves.push(s[0]);
    }); });
    var cab = sel.map(function (m) {
      return '<th scope="col"><img src="' + esc(m.img) + '" alt=""><span class="cmp-marca">' + esc(m.marca) + (m.clase ? ' · ' + esc(m.clase) : '') + '</span>' +
        '<span class="cmp-nombre">' + esc(m.nombre) + '</span></th>';
    }).join('');
    var filas = claves.map(function (k) {
      return '<tr><th scope="row">' + esc(k) + '</th>' + sel.map(function (m) {
        var v = ''; m.specs.forEach(function (s) { if (s[0] === k) v = s[1]; });
        return '<td>' + (v ? esc(v) : '<span class="cmp-nd">—</span>') + '</td>';
      }).join('') + '</tr>';
    }).join('');
    var sinFicha = sel.filter(function (m) { return !m.specs.length; });
    var nota = sinFicha.length ? '<p class="cmp-aviso">' + sinFicha.map(function (m) { return esc(m.marca + ' ' + m.nombre); }).join(', ') +
      ': la marca no publica la ficha en un formato que podamos mostrar aquí. Consulta la ficha del fabricante.</p>' : '';
    var acciones = '<tr class="cmp-acciones"><th scope="row"><span class="visualmente-oculto">Acciones</span></th>' + sel.map(function (m) {
      return '<td>' + (m.wa ? '<a class="boton boton-wa" href="' + esc(m.wa) + '" target="_blank" rel="noopener">Cotizar a crédito</a>' : '') +
        '<a class="enlace-fab" href="' + esc(m.fab) + '" target="_blank" rel="noopener">Ficha del fabricante</a></td>';
    }).join('') + '</tr>';
    dlg.innerHTML = '<div class="cmp-cabecera"><h2 id="comparador-titulo">Comparar motos</h2>' +
      '<button type="button" class="cmp-cerrar" aria-label="Cerrar comparación">×</button></div>' + nota +
      '<div class="cmp-tabla"><table><thead><tr><th scope="col"><span class="visualmente-oculto">Característica</span></th>' + cab + '</tr></thead>' +
      '<tbody>' + filas + acciones + '</tbody></table></div>' +
      (claves.indexOf('Peso') >= 0 ? '<p class="cmp-legal">Peso: cada marca lo mide de forma distinta (en seco, en vacío o en orden de marcha, con aceite y gasolina). Entre una medida y otra puede haber 10 a 15 kg de diferencia.</p>' : '') +
      '<p class="cmp-legal">Datos tomados de las páginas oficiales de cada marca; pueden cambiar sin previo aviso. Confírmalos con un asesor.</p>';
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  }
  dlg.addEventListener('click', function (ev) {
    if (ev.target === dlg || ev.target.closest('.cmp-cerrar')) { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
  });

  sincronizar();
})();
