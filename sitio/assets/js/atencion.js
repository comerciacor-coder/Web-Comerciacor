// Atención al cliente (/atencion-al-cliente/): PQRS, garantías y consulta de radicado. Habla con el CRM de COMERCIACOR
// (crm.comerciacor.com): la PQRS entra a Clientes → PQRS y la garantía al módulo de Garantías.
(function () {
  'use strict';
  var CRM = 'https://crm.comerciacor.com';

  function llamar(ruta, datos) {
    return fetch(CRM + '/publico/atencion/' + ruta, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.error || 'No pudimos atender la solicitud. Intenta de nuevo.'); e.errors = j.errors; throw e; } return j; }); })
      .catch(function (e) { if (e instanceof TypeError) throw new Error('No pudimos conectarnos. Revisa tu conexión a internet e intenta de nuevo.'); throw e; });
  }
  function msgDe(form) { return form.parentNode.querySelector('.ps-msg'); }
  function mostrar(form, texto, tipo) { var m = msgDe(form); m.hidden = !texto; m.className = 'ps-msg' + (tipo ? ' ps-' + tipo : ''); m.textContent = texto || ''; if (texto) m.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
  function limpiar(form) { var e = form.querySelectorAll('.ps-err'); for (var i = 0; i < e.length; i++) e[i].textContent = ''; }
  function errores(form, errs) {
    var primero = null;
    Object.keys(errs || {}).forEach(function (k) { var s = form.querySelector('[data-err="' + k + '"]'); if (s) { s.textContent = errs[k]; if (!primero) primero = form.querySelector('[name="' + k + '"]') || s; } });
    if (primero && primero.focus) primero.focus();
  }
  function ocupado(form, si) { var b = form.querySelector('button[type=submit]'); b.disabled = si; b.dataset.t = b.dataset.t || b.textContent; b.textContent = si ? 'Enviando…' : b.dataset.t; }
  function borrarErrorAlCorregir(form) {
    function f(ev) { var n = ev.target.name; var s = n && form.querySelector('[data-err="' + n + '"]'); if (s) s.textContent = ''; }
    form.addEventListener('input', f); form.addEventListener('change', f);
  }
  function valores(form, campos) { var d = {}; campos.forEach(function (c) { d[c] = form[c] ? form[c].value : ''; }); d.acepta = !!(form.acepta && form.acepta.checked); return d; }
  function exito(form, html) {
    form.hidden = true; var m = msgDe(form); m.hidden = false; m.className = 'ps-msg ps-ok'; m.innerHTML = html;
    m.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (x) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[x]; }); };

  // ---- PQRS
  var fp = document.getElementById('at-pqrs');
  if (fp) {
    borrarErrorAlCorregir(fp);
    fp.addEventListener('submit', function (ev) {
      ev.preventDefault(); limpiar(fp); mostrar(fp, '');
      ocupado(fp, true);
      llamar('pqrs', valores(fp, ['tipo', 'nombre', 'cedula', 'celular', 'correo', 'ciudad', 'referencia', 'mensaje'])).then(function (r) {
        exito(fp, 'Recibimos tu solicitud. Tu número de radicado es <strong>' + esc(r.radicado) + '</strong>. Te responderemos a más tardar el ' + esc(r.fecha_limite_texto) +
          ' al correo que escribiste. Guarda el radicado para <a href="#consultar">consultar el estado</a>.');
      }).catch(function (e) { ocupado(fp, false); if (e.errors) errores(fp, e.errors); mostrar(fp, e.message, 'error'); });
    });
  }

  // ---- Garantía: las fotos se achican en el navegador (máximo 1600 px, JPEG) antes de enviarlas
  var fg = document.getElementById('at-garantia');
  var fotos = { etiqueta: [], evidencia: [] };
  function achicar(file) {
    return new Promise(function (ok, mal) {
      var lector = new FileReader();
      lector.onerror = function () { mal(new Error('No pudimos leer la foto ' + file.name)); };
      lector.onload = function () {
        var img = new Image();
        img.onerror = function () { mal(new Error('La foto ' + file.name + ' no es una imagen válida. Usa fotos JPG o PNG.')); };
        img.onload = function () {
          var max = 1600; var k = Math.min(1, max / Math.max(img.width, img.height));
          var c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
          var g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
          ok({ nombre: file.name.replace(/\.[^.]+$/, '') + '.jpg', datos: c.toDataURL('image/jpeg', 0.82) });
        };
        img.src = lector.result;
      };
      lector.readAsDataURL(file);
    });
  }
  function pintarFotos(clase) {
    var caja = fg.querySelector('[data-lista="' + clase + '"]'); caja.innerHTML = '';
    fotos[clase].forEach(function (f, i) {
      var d = document.createElement('div'); d.className = 'at-foto';
      var im = document.createElement('img'); im.src = f.datos; im.alt = f.nombre; d.appendChild(im);
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Quitar foto'); b.textContent = '✕';
      b.addEventListener('click', function () { fotos[clase].splice(i, 1); pintarFotos(clase); });
      d.appendChild(b); caja.appendChild(d);
    });
  }
  if (fg) {
    borrarErrorAlCorregir(fg);
    Array.prototype.forEach.call(fg.querySelectorAll('[data-fotos]'), function (inp) {
      inp.addEventListener('change', function () {
        var clase = inp.getAttribute('data-fotos'); var max = Number(inp.getAttribute('data-max'));
        var files = Array.prototype.slice.call(inp.files || []).slice(0, Math.max(0, max - fotos[clase].length));
        var err = fg.querySelector('[data-err="fotos"]'); err.textContent = '';
        if ((inp.files || []).length > files.length) err.textContent = max === 1 ? 'Solo una foto de la etiqueta.' : 'Puedes adjuntar hasta ' + max + ' fotos de la falla.';
        Promise.all(files.map(achicar)).then(function (l) { fotos[clase] = fotos[clase].concat(l).slice(0, max); pintarFotos(clase); })
          .catch(function (e) { err.textContent = e.message; });
        inp.value = '';
      });
    });
    fg.addEventListener('submit', function (ev) {
      ev.preventDefault(); limpiar(fg); mostrar(fg, '');
      var d = valores(fg, ['nombre', 'cedula', 'celular', 'correo', 'direccion', 'ciudad', 'tipo_producto', 'marca', 'referencia', 'fecha_compra', 'descripcion']);
      d.fotos = fotos.etiqueta.map(function (f) { return { nombre: f.nombre, datos: f.datos, campo: 'etiqueta' }; })
        .concat(fotos.evidencia.map(function (f) { return { nombre: f.nombre, datos: f.datos, campo: 'evidencia' }; }));
      ocupado(fg, true);
      llamar('garantia', d).then(function (r) {
        exito(fg, 'Recibimos tu solicitud de garantía. Tu número de radicado es <strong>' + esc(r.radicado) + '</strong>. Un asesor revisará el caso y te contactará al celular que escribiste. Guarda el radicado para <a href="#consultar">consultar el estado</a>.');
      }).catch(function (e) { ocupado(fg, false); if (e.errors) errores(fg, e.errors); mostrar(fg, e.message, 'error'); });
    });
  }

  // ---- Consulta del radicado
  var fc = document.getElementById('at-consultar');
  if (fc) {
    var res = fc.parentNode.querySelector('.at-resultado');
    fc.addEventListener('submit', function (ev) {
      ev.preventDefault(); limpiar(fc); mostrar(fc, ''); res.hidden = true;
      var d = { radicado: fc.radicado.value, cedula: fc.cedula.value };
      if (!d.radicado.trim() || !d.cedula.trim()) { mostrar(fc, 'Escribe el radicado y tu cédula.', 'error'); return; }
      ocupado(fc, true);
      llamar('consultar', d).then(function (r) {
        ocupado(fc, false);
        var listo = /Respondida|Cerrada|Solucionada/.test(r.estado);
        var filas = r.clase === 'pqrs'
          ? [['Tipo', r.tipo], ['Radicada el', r.radicada_texto], ['Respuesta a más tardar', r.fecha_limite_texto]].concat(r.respondida_texto ? [['Respondida el', r.respondida_texto]] : [])
          : [['Producto', r.producto], ['Radicada el', r.radicada_texto], ['Última actualización', r.actualizada_texto]];
        res.innerHTML = '<h3>' + (r.clase === 'pqrs' ? '' : 'Garantía ') + esc(r.radicado) + '</h3>' +
          '<p>Estado: <span class="at-estado' + (listo ? ' ok' : '') + '">' + esc(r.estado) + '</span></p>' +
          '<dl>' + filas.map(function (f) { return '<dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + '</dd>'; }).join('') + '</dl>' +
          (r.respuesta ? '<div class="at-respuesta"><strong>Respuesta:</strong>\n' + esc(r.respuesta) + '</div>' : '');
        res.hidden = false;
      }).catch(function (e) { ocupado(fc, false); mostrar(fc, e.message, 'error'); });
    });
  }

  // los enlaces del submenú abren la sección: se cierra el submenú
  Array.prototype.forEach.call(document.querySelectorAll('.nav .submenu a[href*="#"]'), function (a) {
    a.addEventListener('click', function () { var d = a.closest('details'); if (d) d.removeAttribute('open'); });
  });
})();
