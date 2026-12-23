// Menú móvil
(function () {
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (!btn || !nav) return;
  btn.addEventListener('click', function () {
    var abierto = nav.classList.toggle('abierto');
    btn.setAttribute('aria-expanded', abierto ? 'true' : 'false');
    btn.textContent = abierto ? 'Cerrar' : 'Menú';
  });
  // Cierra el submenú de Motos al hacer clic fuera
  document.addEventListener('click', function (ev) {
    document.querySelectorAll('.nav details[open]').forEach(function (d) {
      if (!d.contains(ev.target)) d.removeAttribute('open');
    });
  });
})();

// Avisos con fecha final (horarios especiales): se quitan después de esa fecha (hora Colombia)
(function () {
  document.querySelectorAll('[data-ocultar-despues]').forEach(function (el) {
    if (new Date() > new Date(el.getAttribute('data-ocultar-despues') + 'T23:59:59-05:00')) el.remove();
  });
})();

// Promoción flotante del inicio: se oculta al cerrarla (durante la visita) y después de su fecha final
(function () {
  var promo = document.getElementById('promo');
  if (!promo) return;
  var hasta = promo.getAttribute('data-hasta');
  if (hasta && new Date() > new Date(hasta + 'T23:59:59-05:00')) return;
  try { if (sessionStorage.getItem('promo-cerrada') === hasta) return; } catch (e) {}
  promo.hidden = false;
  promo.querySelector('.promo-cerrar').addEventListener('click', function () {
    promo.hidden = true;
    try { sessionStorage.setItem('promo-cerrada', hasta); } catch (e) {}
  });
})();
