/* Selector de freidora: puntúa los modelos con las respuestas y enseña dos o tres. */
(function (raiz) {
	'use strict';

	// Puntos por tamaño según cuántos coméis. Dos zonas repartidas cuentan aparte porque cada cajón es pequeño.
	function puntosTamano(m, personas) {
		var l = m.litros, dos = m.tipo === 'doble' || m.tipo === 'flex';
		if (m.tipo === 'horno') { return { p1: -1, p3: 1, p5: 3 }[personas]; }
		if (personas === 'p1') { return l <= 4.5 ? 5 : l <= 6.5 ? 2 : dos && l < 8 ? 1 : dos ? 0 : -2; }
		if (personas === 'p3') { return l <= 4.5 ? -6 : l <= 6.5 ? 5 : dos ? 4 : 3; }
		return l <= 4.5 ? -12 : l <= 6.5 ? -3 : dos && l < 8 ? 0 : l >= 9 ? 5 : 4;
	}

	function puntosUso(m, uso) {
		if (uso === 'diario') { return { una: 4, doble: 0, flex: 1, horno: -4 }[m.tipo]; }
		if (uso === 'dos') { return { una: -8, doble: 9, flex: 9, horno: -6 }[m.tipo]; }
		if (m.tipo === 'horno') { return 9; }
		if (m.tipo === 'flex') { return 4; }
		return m.tipo === 'una' ? (m.litros >= 7 ? 5 : m.litros >= 6 ? -1 : -10) : -3;
	}

	function puntosSitio(m, sitio) {
		if (sitio === 'poco') {
			if (m.tipo === 'horno') { return -6; }
			if (!m.ancho) { return m.litros <= 4.5 ? 1 : -2; }
			return m.ancho <= 28 ? 5 : m.ancho <= 33 ? 2 : -4;
		}
		if (sitio === 'normal') { return m.tipo === 'horno' ? -1 : m.ancho > 45 ? -2 : 0; }
		return 0;
	}

	function puntuar(m, r) {
		var extra = r.extra === 'nada' ? 0 : m[r.extra] ? 6 : -4;
		// Un punto por cada ventaja confirmada, para que gastar más tenga sentido solo si da algo a cambio.
		var ventajas = ['lava', 'ventana', 'pfas'].filter(function (k) { return m[k]; }).length;
		return puntosTamano(m, r.personas) + puntosUso(m, r.uso) + puntosSitio(m, r.sitio) + extra + ventajas;
	}

	function elegir(modelos, r) {
		var tope = Number(r.tope);
		var lista = modelos.filter(function (m) { return m.gama <= tope; }).map(function (m) {
			return { m: m, n: puntuar(m, r) };
		});
		// A igualdad de puntos, primero la más barata.
		lista.sort(function (a, b) { return b.n - a.n || a.m.gama - b.m.gama || a.m.orden - b.m.orden; });
		var salen = lista.slice(0, 2);
		if (!salen.length) { return []; }
		var menor = Math.min.apply(null, salen.map(function (x) { return x.m.gama; }));
		var barata = lista.slice(2).filter(function (x) { return x.m.gama < menor && x.n >= salen[0].n - 7; })[0];
		if (barata) { salen.push({ m: barata.m, n: barata.n, barata: true }); }
		return salen;
	}

	function num(n) { return String(n).replace('.', ','); }

	function motivos(m, r) {
		var si = [], ojo = [], l = num(m.litros) + ' L';
		var gente = { p1: 'una o dos personas', p3: 'tres o cuatro', p5: 'cinco o más' }[r.personas];
		if (m.tipo === 'horno') { si.push(l + ' en formato horno: caben piezas grandes que no entran en una cesta.'); }
		else if (puntosTamano(m, r.personas) >= 4) { si.push(l + ': buen tamaño para ' + gente + '.'); }
		else if (r.personas === 'p1') { si.push(l + ': te sobra sitio para dos o para cuando hay visita.'); }
		else if (puntosTamano(m, r.personas) > 0) { si.push(l + ': llega para ' + gente + '.'); }
		else { ojo.push(l + ': para ' + gente + ' tocará hacer tandas.'); }

		if (m.tipo === 'doble') { si.push('Dos cajones: plato y guarnición a la vez, cada uno a su temperatura.'); }
		if (m.tipo === 'flex') { si.push('Lleva divisor: dos zonas a la vez o una sola cesta grande.'); }
		if (r.uso === 'dos' && (m.tipo === 'una' || m.tipo === 'horno')) { ojo.push('Tiene una sola zona: dos platos distintos van por turnos.'); }
		if (r.uso === 'grande' && m.tipo === 'doble') { ojo.push('Cada cajón es pequeño para un asado o una pizza.'); }
		if (r.uso === 'grande' && m.tipo === 'una' && m.litros < 7) { ojo.push('Para pizzas o piezas grandes se queda justa.'); }

		if (m.ancho && m.ancho <= 33) { si.push('Ocupa unos ' + num(m.ancho) + ' cm de ancho.'); }
		else if (m.ancho) { ojo.push('Pide unos ' + num(m.ancho) + ' cm de ancho.'); }
		else { ojo.push('No tenemos confirmado su ancho: míralo antes de comprar.'); }

		var textos = {
			lava: ['Sus piezas extraíbles van al lavavajillas.', 'No hemos podido confirmar que vaya al lavavajillas.'],
			ventana: ['Tiene ventana para ver la comida sin abrir.', 'No nos consta que tenga ventana.'],
			pfas: ['El fabricante declara el revestimiento sin PFAS.', 'No nos consta que el revestimiento sea sin PFAS.']
		};
		if (m.ojo) { ojo.push(m.ojo); }
		['lava', 'ventana', 'pfas'].forEach(function (k) {
			if (m[k]) { si.push(textos[k][0]); } else if (r.extra === k && !(k === 'lava' && /lavavajillas/.test(m.ojo || ''))) { ojo.unshift(textos[k][1]); }
		});
		return { si: si.slice(0, 4), ojo: ojo.slice(0, 3) };
	}

	var api = { elegir: elegir, motivos: motivos, puntuar: puntuar };
	if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

	function nodo(etiqueta, clase, texto) {
		var e = document.createElement(etiqueta);
		if (clase) { e.className = clase; }
		if (texto) { e.textContent = texto; }
		return e;
	}

	function lista(titulo, textos, clase) {
		var caja = nodo('div', clase);
		caja.appendChild(nodo('p', 'rafs-lista-tit', titulo));
		var ul = nodo('ul');
		textos.forEach(function (t) { ul.appendChild(nodo('li', '', t)); });
		caja.appendChild(ul);
		return caja;
	}

	function tarjeta(x, i, r, datos) {
		var m = x.m, t = motivos(m, r), c = nodo('article', 'rafs-carta' + (i ? '' : ' rafs-primera'));
		var cab = nodo('div', 'rafs-cab');
		var dibujo = document.getElementById('rafs-dibujo-' + m.tipo);
		if (dibujo) { cab.appendChild(dibujo.content.cloneNode(true)); }
		var tit = nodo('div');
		tit.appendChild(nodo('span', 'rafs-puesto', x.barata ? 'Si quieres gastar menos' : i ? 'Alternativa' : 'La que mejor te encaja'));
		tit.appendChild(nodo('h3', '', m.nombre));
		tit.appendChild(nodo('p', 'rafs-dato', num(m.litros) + ' L · ' + { una: 'una cesta', doble: 'dos cajones', flex: 'cesta con divisor', horno: 'horno de sobremesa' }[m.tipo]));
		cab.appendChild(tit);
		c.appendChild(cab);
		if (t.si.length) { c.appendChild(lista('Por qué te encaja', t.si, 'rafs-si')); }
		if (t.ojo.length) { c.appendChild(lista('Ten en cuenta', t.ojo, 'rafs-ojo')); }
		var pie = nodo('div', 'rafs-pie');
		var a = nodo('a', 'rafs-amazon', 'Ver precio en Amazon');
		a.href = 'https://www.amazon.es/dp/' + m.asin + '?tag=' + datos.etiqueta;
		a.target = '_blank';
		a.rel = 'nofollow sponsored noopener';
		a.setAttribute('data-pos', x.barata ? 'selector-barata' : 'selector-' + (i + 1));
		var b = nodo('a', 'rafs-analisis', 'Leer el análisis');
		b.href = m.url;
		pie.appendChild(a);
		pie.appendChild(b);
		c.appendChild(pie);
		return c;
	}

	function arrancar() {
		var caja = document.getElementById('rafs');
		if (!caja || caja.getAttribute('data-listo')) { return; }
		var datos = JSON.parse(caja.getAttribute('data-modelos'));
		var pasos = [].slice.call(caja.querySelectorAll('.rafs-paso'));
		var res = document.getElementById('rafs-res'), cartas = document.getElementById('rafs-cartas');
		var barra = caja.querySelector('.rafs-barra i'), cuenta = caja.querySelector('.rafs-cuenta'), atras = caja.querySelector('.rafs-atras');
		var r = {}, actual = 0;
		caja.setAttribute('data-listo', '1');

		function ver(n, enfocar) {
			actual = n;
			var fin = n >= pasos.length;
			pasos.forEach(function (p, i) { p.hidden = i !== n; });
			res.hidden = !fin;
			barra.style.width = (fin ? 100 : Math.round(100 * n / pasos.length)) + '%';
			cuenta.textContent = fin ? 'Tu resultado' : 'Pregunta ' + (n + 1) + ' de ' + pasos.length;
			atras.hidden = n === 0;
			if (fin) { pintar(); }
			if (enfocar) {
				(fin ? res.querySelector('h3') : pasos[n].querySelector('legend')).focus({ preventScroll: true });
				var y = caja.getBoundingClientRect().top;
				if (y < 0 || fin) { window.scrollTo({ top: window.pageYOffset + y - 90, behavior: 'auto' }); }
			}
		}

		function pintar() {
			cartas.textContent = '';
			elegir(datos.modelos, r).forEach(function (x, i) { cartas.appendChild(tarjeta(x, i, r, datos)); });
			if (!cartas.children.length) { cartas.appendChild(nodo('p', '', 'Hoy no tenemos ningún modelo disponible con ese presupuesto. Vuelve atrás y prueba con uno más alto.')); }
		}

		caja.addEventListener('click', function (e) {
			var b = e.target.closest('button');
			if (!b) { return; }
			if (b.hasAttribute('data-v')) {
				var paso = b.closest('.rafs-paso');
				r[paso.getAttribute('data-q')] = b.getAttribute('data-v');
				[].forEach.call(paso.querySelectorAll('button'), function (o) { o.setAttribute('aria-pressed', String(o === b)); });
				ver(actual + 1, true);
			} else if (b === atras) {
				ver(actual - 1, true);
			} else if (b.className === 'rafs-otra') {
				r = {};
				[].forEach.call(caja.querySelectorAll('[aria-pressed]'), function (o) { o.setAttribute('aria-pressed', 'false'); });
				ver(0, true);
			}
		});
		caja.hidden = false;
		ver(0, false);
	}

	if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', arrancar); } else { arrancar(); }
})(this);
