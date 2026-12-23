(function () {
	'use strict';
	var VISTO = 'telegram-visto', DENTRO = 'telegram-dentro', tarjeta = null;
	function callar(siempre) {
		try { sessionStorage.setItem(VISTO, '1'); if (siempre) localStorage.setItem(DENTRO, '1'); } catch (e) {}
	}
	function callado() {
		try {
			if (/[?&]utm_source=telegram\b/.test(location.search) || sessionStorage.getItem('raf_src') === 'telegram' || /^https:\/\/(t\.me|web\.telegram\.org)\//.test(document.referrer)) callar(false);
			return sessionStorage.getItem(VISTO) === '1' || localStorage.getItem(DENTRO) === '1';
		} catch (e) { return true; }
	}
	function cerrar() { if (tarjeta) tarjeta.remove(); tarjeta = null; }
	function conCookies() {
		var c = document.getElementById('raf-cc');
		return !!c && getComputedStyle(c).display !== 'none';
	}
	document.addEventListener('click', function (e) {
		var a = e.target.closest && e.target.closest('a[href*="t.me/recetasdeairfryer_es"]');
		if (a) {
			// Google Analytics solo existe si la persona aceptó las cookies.
			if (typeof window.gtag === 'function') window.gtag('event', 'telegram_join', { box_type: a.dataset.telegram || a.dataset.raf || 'enlace', page_path: location.pathname, transport_type: 'beacon' });
			callar(true);
			cerrar();
		} else if (tarjeta && e.target.closest) {
			if (e.target.closest('.raft-dentro')) { callar(true); cerrar(); }
			else if (e.target.closest('.raft-cerrar')) cerrar();
		}
	});
	document.addEventListener('keydown', function (e) { if (e.key === 'Escape') cerrar(); });
	var molde = document.getElementById('raft-salida');
	if (!molde || callado()) return;
	var inicio = performance.now(), maximo = 0, raiz = document.documentElement;
	function mostrar() {
		if (conCookies()) return;
		raiz.removeEventListener('mouseleave', alSalir);
		window.removeEventListener('scroll', alMover);
		if (callado()) return;
		callar(false);
		tarjeta = molde.content.firstElementChild.cloneNode(true);
		document.body.appendChild(tarjeta);
	}
	function alSalir(e) { if (e.clientY <= 0 && performance.now() - inicio > 10000) mostrar(); }
	function alMover() {
		var y = window.scrollY;
		if (y > maximo) maximo = y;
		else if (maximo > 1200 && maximo - y > 500 && performance.now() - inicio > 25000) mostrar();
	}
	if (matchMedia('(hover: hover) and (pointer: fine)').matches) raiz.addEventListener('mouseleave', alSalir);
	else window.addEventListener('scroll', alMover, { passive: true });
})();
