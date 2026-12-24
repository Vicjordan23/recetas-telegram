/* Menú semanal: mismas opciones que tenía la página, más recetas, calorías y objetivo. Guarda el menú solo en este navegador. */
(function () {
	'use strict';
	var $ = function (id) { return document.getElementById(id); };
	if (!$('menuData') || !$('mn-goal') || !$('mn-hoja')) { return; }

	var CARNE = /pollo|pavo|cerdo|ternera|cordero|jam[oó]n|bacon|beicon|panceta|chorizo|salchicha|carne|lomo|costilla|morcilla|butifarra|pato|conejo|hamburguesa|longaniza|solomillo|chuleta|alb[oó]ndiga|torrezno|secreto|presa|pluma|entrecot|pul?larda|codorni/i;
	var PESCADO = /at[uú]n|salm[oó]n|bacalao|merluza|gamba|langostino|sardina|calamar|pescado|dorada|lubina|besugo|mejill[oó]n|anchoa|pulpo|sepia|boquer[oó]n|marisco|trucha|\brape\b|caballa|gulas|cigala|bogavante|vieira|zambu|almeja/i;
	var DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
	var CLAVE = 'mn-state';
	var recetas = [], menu = [];

	function llano(t) {
		var d = document.createElement('textarea');
		d.innerHTML = t;
		return d.value;
	}
	function esc(t) {
		return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
	}

	/* Las recetas de la página de siempre y las del plugin, que traen la nutrición. */
	function juntar(nuevas) {
		var por = {};
		JSON.parse($('menuData').textContent).forEach(function (r) {
			por[r.s] = { s: r.s, t: llano(r.t), c: r.c, m: r.m, g: r.tp, i: r.i.map(llano), n: null };
		});
		nuevas.forEach(function (r) { por[r.s] = r; });
		recetas = Object.keys(por).map(function (s) { return por[s]; });
	}

	/* Mismos límites que rafnu_cumple() en el plugin. */
	function cumple(r, objetivo) {
		if (!objetivo) { return true; }
		if (!r.n) { return false; }
		if (objetivo === 'proteina') { return r.n[1] >= 25 && r.n[1] * 4 >= r.n[0] * 0.2; }
		return objetivo === 'hidratos' ? r.n[2] <= 12 : r.n[0] <= 300;
	}
	function platos() {
		var tope = +$('mn-time').value, objetivo = $('mn-goal').value;
		return recetas.filter(function (r) {
			var t = r.t + ' ' + r.i.join(' ');
			return r.c !== 'd' && (!tope || r.m <= tope) && cumple(r, objetivo) && !($('mn-nomeat').checked && (r.c === 'c' || CARNE.test(t))) && !($('mn-nofish').checked && (r.c === 'p' || PESCADO.test(t)));
		});
	}
	function postres() {
		var tope = +$('mn-time').value;
		return recetas.filter(function (r) { return r.c === 'd' && (!tope || r.m <= tope); });
	}
	function alAzar(lista) { return lista[Math.floor(Math.random() * lista.length)]; }
	function mezclar(lista) {
		lista = lista.slice();
		for (var i = lista.length - 1; i > 0; i--) {
			var j = Math.floor(Math.random() * (i + 1)), t = lista[i];
			lista[i] = lista[j];
			lista[j] = t;
		}
		return lista;
	}

	function generar() {
		var dias = +$('mn-days').value, porDia = +$('mn-meals').value, quedan = mezclar(platos()), faltan = dias * porDia, ultimo = '';
		menu = [];
		if (quedan.length < faltan) {
			pintar('No hay suficientes recetas con esos filtros para ' + faltan + ' comidas (' + quedan.length + ' disponibles). Prueba a quitar algún filtro.');
			return;
		}
		for (var k = 0; k < faltan; k++) {
			var i = quedan.findIndex(function (r) { return r.c !== ultimo; });
			var r = quedan.splice(Math.max(i, 0), 1)[0];
			ultimo = r.c;
			menu.push({ r: r, d: Math.floor(k / porDia), m: porDia === 2 ? (k % 2 ? 'Cena' : 'Comida') : 'Comida o cena' });
		}
		var dulces = $('mn-dessert').checked ? postres() : [];
		if (dulces.length) { menu.push({ r: alAzar(dulces), d: dias - 1, m: 'Postre' }); }
		pintar();
	}
	function cambiar(i) {
		var otras = (menu[i].m === 'Postre' ? postres() : platos()).filter(function (r) {
			return !menu.some(function (x) { return x.r.s === r.s; });
		});
		if (otras.length) {
			menu[i].r = alAzar(otras);
			pintar();
		}
	}

	function pintar(aviso) {
		var caja = $('mn-out');
		$('mn-actions').style.display = menu.length ? 'flex' : 'none';
		if (!menu.length) {
			caja.innerHTML = aviso ? '<div class="mn-msg">' + esc(aviso) + '</div>' : '';
			guardar();
			return;
		}
		var h = '<h2>Tu menú</h2><div class="mn-days">';
		menu.forEach(function (x, i) {
			var r = x.r;
			h += '<div class="mn-day"><small>' + DIAS[x.d] + ' · ' + x.m + '</small><a href="/' + esc(r.s) + '/">' + esc(r.t) + '</a><span>' + (r.g ? esc(r.g) + ' °C · ' : '') + r.m + ' min</span>' +
				(r.n ? '<span class="rafnu-dia"><b>' + r.n[0] + ' kcal</b> · ' + r.n[1] + ' g de proteína</span>' : '') + '<button type="button" data-sw="' + i + '">↻ Cambiar</button></div>';
		});
		h += '</div><h2>Lista de la compra</h2><p>Ingredientes tal como aparecen en cada receta, para las raciones que indica. Marca lo que ya tienes en casa.</p><div class="mn-list">';
		menu.forEach(function (x) {
			h += '<fieldset><legend>' + esc(x.r.t) + '</legend>' + x.r.i.map(function (g) {
				return '<label><input type="checkbox"><span>' + esc(g) + '</span></label>';
			}).join('') + '</fieldset>';
		});
		caja.innerHTML = h + '</div>';
		guardar();
	}

	function enTexto() {
		return 'Menú semanal – recetasdeairfryer.com\n\n' + menu.map(function (x) {
			return DIAS[x.d] + ' (' + x.m + '): ' + x.r.t + (x.r.n ? ' · ' + x.r.n[0] + ' kcal por ración' : '');
		}).join('\n') + '\n\nLista de la compra:\n' + menu.map(function (x) {
			return '\n' + x.r.t + '\n' + x.r.i.map(function (g) { return '- ' + g; }).join('\n');
		}).join('\n');
	}
	function copiar() {
		var boton = $('mn-copy');
		if (!navigator.clipboard) { return; }
		navigator.clipboard.writeText(enTexto()).then(function () {
			boton.textContent = '✔ Copiado';
			setTimeout(function () { boton.textContent = 'Copiar lista'; }, 1800);
		}, function () {});
	}

	function guardar() {
		try {
			localStorage.setItem(CLAVE, JSON.stringify({
				m: menu.map(function (x) { return [x.r.s, x.d, x.m]; }),
				o: { d: $('mn-days').value, e: $('mn-meals').value, t: $('mn-time').value, g: $('mn-goal').value, nm: $('mn-nomeat').checked, nf: $('mn-nofish').checked, ds: $('mn-dessert').checked }
			}));
		} catch (e) { /* sin almacenamiento: el menú dura lo que la página */ }
	}
	function recuperar() {
		try {
			var s = JSON.parse(localStorage.getItem(CLAVE) || 'null');
			if (!s) { return; }
			var o = s.o || {};
			$('mn-days').value = o.d || '7';
			$('mn-meals').value = o.e || '1';
			$('mn-time').value = o.t || '0';
			$('mn-goal').value = o.g || '';
			$('mn-nomeat').checked = !!o.nm;
			$('mn-nofish').checked = !!o.nf;
			$('mn-dessert').checked = !!o.ds;
			menu = (s.m || []).map(function (x) {
				return { r: recetas.find(function (r) { return r.s === x[0]; }), d: x[1], m: x[2] };
			}).filter(function (x) { return x.r; });
			if (menu.length) { pintar(); }
		} catch (e) { /* menú guardado ilegible: se empieza de cero */ }
	}

	function empezar(nuevas) {
		juntar(nuevas);
		$('mn-gen').addEventListener('click', generar);
		$('mn-out').addEventListener('click', function (e) {
			var b = e.target.closest('[data-sw]');
			if (b) { cambiar(+b.getAttribute('data-sw')); }
		});
		$('mn-copy').addEventListener('click', copiar);
		$('mn-wa').addEventListener('click', function () { window.open('https://wa.me/?text=' + encodeURIComponent(enTexto()), '_blank', 'noopener'); });
		$('mn-print').addEventListener('click', function () { window.print(); });
		$('mn-reset').addEventListener('click', function () { menu = []; pintar(); });
		recuperar();
	}
	fetch(window.rafnu.recetas).then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; }).then(empezar);
}());
