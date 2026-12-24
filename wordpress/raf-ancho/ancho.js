/* RAF Ancho: marca qué bloques del artículo pueden ir de dos en dos. Solo pone clases; sin ellas, o en pantallas estrechas, el artículo se ve como siempre. */
(function () {
	var ANCHO = '.raf-step,.raf2-grid,.af-faq,.raf-proscons,.raf-pros-cons,.raf-score-row,iframe,video';
	function esAncho(e) {
		if (e.matches(ANCHO) || e.querySelector(ANCHO)) return true;
		return [].some.call(e.querySelectorAll('tr:first-child'), function (f) { return f.children.length > 3; });
	}
	document.querySelectorAll('.raf-modern-recipe .raf-layout>.raf-main-content').forEach(function (m) {
		m.querySelectorAll('.raf-section').forEach(function (s) {
			if (s.querySelectorAll(':scope>.raf-step').length > 1) s.classList.add('rafanc-pasos');
		});
		var tanda = [];
		function cerrar() {
			// En una tanda impar, el primero ocupa las dos columnas para no dejar un hueco.
			if (tanda.length % 2) tanda.shift();
			tanda.forEach(function (e) { e.classList.add('rafanc-medio'); });
			tanda = [];
		}
		[].forEach.call(m.children, function (e) {
			if (/^(SCRIPT|STYLE|TEMPLATE)$/.test(e.tagName) || e.hidden) return;
			if (e.matches('.raf-section,.raf-temperature-card,.raf-tip-modern,.raf-important-modern,.raf-temp-segura,.rafk-voto,.rafvot') && !esAncho(e)) tanda.push(e);
			else cerrar();
		});
		cerrar();
		m.classList.add('rafanc-rejilla');
		var lado = m.parentNode.querySelector(':scope>.raf-sidebar');
		if (lado && window.ResizeObserver) {
			var tope = function () { lado.style.setProperty('--rafanc-tope', Math.min(16, innerHeight - lado.offsetHeight - 16) + 'px'); };
			new ResizeObserver(tope).observe(lado);
			addEventListener('resize', tope);
		}
	});
})();
