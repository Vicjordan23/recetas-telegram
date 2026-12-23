( function () {
	'use strict';

	var panel = document.getElementById( 'mi-freidora' );
	var lista = document.querySelector( '.raf-ingredient-card ul' );
	var seccionPasos = document.getElementById( 'af-pasos' );
	if ( ! panel || ! lista || ! seccionPasos ) {
		return;
	}
	var AJUSTES = panel.dataset; // Dirección de los modelos, etiqueta de Amazon y web.

	/* ---------- Utilidades ---------- */

	function crear( etiqueta, clase, texto ) {
		var e = document.createElement( etiqueta );
		if ( clase ) {
			e.className = clase;
		}
		if ( texto !== undefined ) {
			e.textContent = texto;
		}
		return e;
	}

	function boton( texto, clase, alPulsar ) {
		var b = crear( 'button', clase, texto );
		b.type = 'button';
		b.addEventListener( 'click', alPulsar );
		return b;
	}

	function leer() {
		try {
			return JSON.parse( localStorage.getItem( 'raff' ) ) || {};
		} catch ( e ) {
			return {};
		}
	}

	function guardar( datos ) {
		try {
			localStorage.setItem( 'raff', JSON.stringify( datos ) );
		} catch ( e ) {} // Sin almacenamiento, dura lo que dure la página.
	}

	function coma( n ) {
		return String( n ).replace( '.', ',' );
	}

	/* ---------- Receta: raciones y tiempos ---------- */

	/** Cantidad para la que está escrita: { n, que }. Sale de los datos de la receta para Google. */
	function racionesReceta() {
		var guiones = document.querySelectorAll( 'script[type="application/ld+json"]' );
		for ( var i = 0; i < guiones.length; i++ ) {
			var m = /"recipeYield"\s*:\s*\[?\s*"([^"]+)"/.exec( guiones[ i ].textContent );
			var p = m && /^(\d+)(?:\s*-\s*\d+)?\s+([a-záéíóúñ]{3,}.*)$/i.exec( m[ 1 ].trim() );
			if ( p && ! /^(gramos|kilos)/i.test( p[ 2 ] ) ) {
				return { n: +p[ 1 ], texto: m[ 1 ], que: p[ 2 ].replace( /\s*\(.*$/, '' ), personas: /^(personas?|raci[oó]n(es)?|porci[oó]n(es)?)\b/i.test( p[ 2 ] ) };
			}
		}
		return null;
	}

	var receta = racionesReceta();
	var factor = 1;

	var NUMERO = '\\d+(?:[.,]\\d+)?';
	var TIEMPO = new RegExp( '(' + NUMERO + '|media|una)\\s*(?:(?:-|–|a|y)\\s*(' + NUMERO + ')\\s*)?(minutos?|min\\b|horas?)', 'gi' );
	var COCINAR = /\b(?:coc[ií]n|horn[eé]|[aá]sa|dora|d[oó]ral|gratin|gratín|fr[ií]e(?!id)|sella|s[eé]lla|sube|baja|sigue|termina|programa|contin[uú]a|dale|tu[eé]st|precoc|precu[eé]c|sofr[ií])/gi;
	var ESPERAR = /\b(?:precal|repos|deja|d[eé]jal|espera|templa|enfr[ií]a|refriger|nevera|congel|ferment|levar|marin|remoj|hidrat|escurr|infusion|amasa|bate|cuece|hierve)/gi;

	function ultima( patron, texto ) {
		var pos = -1, m;
		patron.lastIndex = 0;
		while ( ( m = patron.exec( texto ) ) ) {
			pos = m.index;
		}
		return pos;
	}

	function aNumero( t ) {
		return /media/i.test( t ) ? 0.5 : /una/i.test( t ) ? 1 : parseFloat( t.replace( ',', '.' ) );
	}

	/** Tiempos de un paso, en minutos. `cocina` distingue la cocción de precalentar, reposar o marinar. */
	function tiemposDe( texto, titulo ) {
		var salen = [], m;
		TIEMPO.lastIndex = 0;
		while ( ( m = TIEMPO.exec( texto ) ) ) {
			var antes = texto.slice( 0, m.index );
			var hora = /^h/i.test( m[ 3 ] );
			if ( /\b(cada|minuto|quedan|[uú]ltimos|primeros|a los|de los|por)\s*$/i.test( antes ) || ( /^(media|una)$/i.test( m[ 1 ] ) && ! hora ) ) {
				continue;
			}
			if ( /^\s*(?:de|en el) horno/i.test( texto.slice( m.index + m[ 0 ].length ) ) ) {
				continue; // El tiempo del horno de casa, citado para comparar.
			}
			var min = aNumero( m[ 1 ] ) * ( hora ? 60 : 1 );
			var max = m[ 2 ] ? aNumero( m[ 2 ] ) * ( hora ? 60 : 1 ) : min;
			var frase = titulo + '. ' + antes.slice( -140 );
			// Lo que se hace en el fuego no depende de la freidora.
			var fuera = /fuego|\bcazo|sart[eé]n|\bolla|microondas/i.test( antes.slice( antes.lastIndexOf( '. ' ) + 1 ) );
			var grados = /(1\d\d|2\d\d)(?:\s*-\s*\d{2,3})?\s*(?:°|º)\s*C/gi, g, temp = null;
			while ( ( g = grados.exec( antes ) ) ) {
				temp = g[ 1 ];
			}
			if ( ! temp && ( g = /^[^.]{0,25}?\ba\s+(\d{3})(?:\s*-\s*\d{3})?\s*(?:°|º)\s*C/i.exec( texto.slice( m.index + m[ 0 ].length ) ) ) ) {
				temp = g[ 1 ];
			}
			var alCalor = ultima( COCINAR, frase ), quieto = ultima( ESPERAR, frase );
			var cocina = ! fuera && ( alCalor > quieto || ( quieto < 0 && !! temp ) );
			salen.push( { min: min, max: Math.max( min, max ), temp: temp, cocina: cocina, mitad: cocina && min >= 6 && /\ba (?:la |media )?mitad\b|a media cocci[oó]n/i.test( texto ) } );
		}
		return salen;
	}

	var pasos = Array.prototype.map.call( seccionPasos.querySelectorAll( '.raf-step' ), function ( e ) {
		var cuerpo = Array.prototype.filter.call( e.children, function ( h ) {
			return /^(P|UL|OL)$/.test( h.tagName );
		} );
		var texto = cuerpo.map( function ( h ) {
			return h.textContent;
		} ).join( ' ' ).replace( /\s+/g, ' ' );
		var titulo = e.querySelector( 'h3' );
		var nombre = titulo ? titulo.textContent.trim() : '';
		return { titulo: nombre, cuerpo: cuerpo, tiempos: tiemposDe( texto, nombre ) };
	} );

	/* ---------- Mi freidora ---------- */

	var mia = leer();
	var caja = panel.querySelector( '.raff-freidora' );
	var abrir = panel.querySelector( '[data-raff="elegir"]' );

	function minutos( n ) {
		return Math.max( 1, Math.round( n ) );
	}

	/** El ajuste del lector solo toca la cocción, nunca el reposo ni el precalentado. */
	function ajustado( min ) {
		return minutos( min * ( 1 + ( mia.ritmo || 0 ) / 100 ) );
	}

	function primerVistazo( t ) {
		return ajustado( t.max > t.min ? t.min : t.min * 0.8 );
	}

	/** Raciones que caben por tanda. Orientativo: por litros, en una capa. */
	function caben() {
		var l = mia.litros;
		if ( mia.tipo === 'horno' ) {
			return l <= 12 ? 4 : l <= 18 ? 5 : 6;
		}
		function cesta( x ) {
			return x <= 2.5 ? 1 : x < 4.5 ? 2 : x < 5.5 ? 3 : x < 7 ? 4 : x < 9 ? 5 : 6;
		}
		return mia.tipo === 'una' ? cesta( l ) : 2 * cesta( l / 2 );
	}

	var titulo = ( document.querySelector( 'h1' ) || {} ).textContent || document.title;
	var PIEZA = /pierna|paletilla|cochinillo|pollo entero|pollo asado|redondo|costillar|rosbif|bizcocho|tarta|brownie|pan de molde|pan casero|hogaza|roscón|lomo relleno|pastel|quiche|pizza|flan|budín|pud[ií]n|lasaña/i;

	/* Solo accesorios con la medida o el modelo en la ficha de Amazon. Sin dato, no se propone nada. */
	var ACCESORIOS = [
		{ a: 'B0H1WNK57C', c: 'molde', n: 'Molde de silicona para Cosori Turbo Blaze e Iconic', si: function ( f ) { return f.marca === 'Cosori' && /Turbo Blaze|Iconic Single/.test( f.modelo ); } },
		{ a: 'B0DXBTKSTW', c: 'molde', n: 'Molde de silicona para Cosori de 10 L', si: function ( f ) { return f.marca === 'Cosori' && f.litros === 10; } },
		{ a: 'B0DB2RH4LK', c: 'molde', n: 'Molde de silicona para Cecofry de 9 L', si: function ( f ) { return f.marca === 'Cecotec' && /Dual 9000|Advance 9000/.test( f.modelo ); } },
		{ a: 'B0F36DXS7Y', c: 'molde', n: 'Molde de silicona para cestas cuadradas', si: function ( f ) {
			return f.tipo === 'una' && ( ( f.marca === 'Cosori' && f.litros >= 4.7 && f.litros <= 6.4 ) || ( f.marca === 'Cecotec' && f.litros >= 5 && f.litros <= 6 ) || ( /^(Philips|Ninja)$/.test( f.marca ) && f.litros === 6.2 ) );
		} },
		{ a: 'B0DYDG6KPH', c: 'molde', n: 'Molde de silicona de 19 a 23 cm', si: function ( f ) { return f.tipo === 'una' && f.litros >= 4.5 && f.litros <= 8; } },
		{ a: 'B0F5Q5JVQW', c: 'papel', n: 'Papel para Cosori de 5,5 y 6 L', si: function ( f ) { return f.marca === 'Cosori' && f.tipo === 'una' && f.litros >= 5.5 && f.litros <= 6; } },
		{ a: 'B0DR9FCPW1', c: 'papel', n: 'Papel para Cosori de 10 L y Ninja FlexDrawer', si: function ( f ) { return ( f.marca === 'Cosori' && f.litros === 10 ) || ( f.marca === 'Ninja' && f.litros === 10.4 ); } },
		{ a: 'B0C2PZQ1JT', c: 'papel', n: 'Papel de 20,5 × 14 cm para dos cestas', si: function ( f ) { return f.tipo === 'doble' && /^(Ninja|Cecotec)$/.test( f.marca ) && f.litros <= 10; } },
		{ a: 'B0F8B1S4ZV', c: 'papel', n: 'Papel de 16 × 16 cm para cestas pequeñas', si: function ( f ) { return f.tipo === 'una' && f.litros >= 2 && f.litros <= 3.5; } },
		{ a: 'B0D3VCV459', c: 'papel', n: 'Papel de 20 a 24 cm', si: function ( f ) { return f.tipo === 'una' && f.litros >= 5 && f.litros <= 8; } }
	];

	function accesorios() {
		var vistos = {};
		return ACCESORIOS.filter( function ( x ) {
			return ! vistos[ x.c ] && x.si( mia ) && ( vistos[ x.c ] = true );
		} );
	}

	/* En el kit, los accesorios de tamaño fijo que no son para su cesta salen sin marcar. */
	var MEDIDAS = { B0D3VCV459: [ 5, 8 ], B0DYDG6KPH: [ 4.5, 8 ] };

	function revisarKit() {
		Object.keys( MEDIDAS ).forEach( function ( asin ) {
			var casilla = document.querySelector( '.raff-kit input[value="' + asin + '"]' );
			if ( ! casilla ) {
				return;
			}
			var fila = casilla.closest( 'li' );
			var nota = fila.querySelector( '.raff-nota' );
			var cabe = ! mia.litros || ( mia.tipo === 'una' && mia.litros >= MEDIDAS[ asin ][ 0 ] && mia.litros <= MEDIDAS[ asin ][ 1 ] );
			if ( nota ) {
				nota.remove();
			}
			if ( ! cabe ) {
				fila.appendChild( crear( 'small', 'raff-nota', 'Puede que no sea de la medida de tu freidora.' ) );
			}
			casilla.checked = cabe;
		} );
		pintarKit();
	}

	function parrafo( partes ) {
		var li = crear( 'li' );
		partes.forEach( function ( x ) {
			li.appendChild( typeof x === 'string' ? document.createTextNode( x ) : x );
		} );
		return li;
	}

	function pintarFreidora() {
		if ( ! mia.litros ) {
			return;
		}
		caja.textContent = '';
		abrir.hidden = true;
		var cabecera = crear( 'p', 'raff-titulo', '🍟 ' + ( mia.marca ? mia.marca + ' ' + mia.modelo : 'Tu freidora de ' + coma( mia.litros ) + ' L' ) );
		var ul = crear( 'ul', 'raff-datos' );
		caja.appendChild( cabecera );
		caja.appendChild( ul );

		var n = caben();
		var donde = mia.tipo === 'una' ? 'En tu cesta' : mia.tipo === 'horno' ? 'En tu horno' : 'Entre las dos cestas';
		if ( PIEZA.test( titulo ) ) {
			ul.appendChild( parrafo( [ crear( 'b', '', 'Tamaño: ' ), 'mide el hueco antes de comprar o preparar la pieza. Tiene que quedar aire alrededor.' ] ) );
		} else if ( receta && receta.personas ) {
			var pide = Math.max( 1, Math.round( receta.n * factor ) );
			var tandas = Math.ceil( pide / n );
			ul.appendChild( parrafo( [ crear( 'b', '', donde + ': ' ), 'caben unas ' + n + ( n === 1 ? ' ración' : ' raciones' ) + ' en una capa. ' + ( tandas === 1 ? 'Para ' + pide + ' te sale de una vez.' : 'Para ' + pide + ', hazlo en ' + tandas + ' tandas.' ) ] ) );
		} else {
			ul.appendChild( parrafo( [ crear( 'b', '', donde + ': ' ), 'en una sola capa y sin que se toquen. Si no caben, haz varias tandas.' ] ) );
		}

		pasos.forEach( function ( p, i ) {
			p.tiempos.filter( function ( t ) {
				return t.cocina && t.max >= 5;
			} ).slice( 0, 2 ).forEach( function ( t ) {
				ul.appendChild( parrafo( [ crear( 'b', '', 'Paso ' + ( i + 1 ) + ': ' ), 'empieza a mirar en el minuto ' + primerVistazo( t ) + ( t.temp ? ' (' + t.temp + ' °C)' : '' ) + '.' ] ) );
			} );
		} );

		var suyos = accesorios();
		if ( suyos.length ) {
			var li = parrafo( [ crear( 'b', '', 'De su medida: ' ) ] );
			suyos.forEach( function ( x, i ) {
				var a = crear( 'a', '', x.n );
				a.href = 'https://www.amazon.es/dp/' + x.a + '?tag=' + AJUSTES.etiqueta;
				a.target = '_blank';
				a.rel = 'nofollow sponsored noopener';
				a.dataset.pos = 'mi-freidora';
				li.appendChild( document.createTextNode( i ? ' y ' : '' ) );
				li.appendChild( a );
			} );
			li.appendChild( document.createTextNode( ' (ver precio en Amazon).' ) );
			ul.appendChild( li );
		} else if ( mia.tipo !== 'horno' ) {
			ul.appendChild( parrafo( [ crear( 'b', '', 'Accesorios: ' ), 'mide el fondo de la cesta antes de comprar papel o moldes; para la tuya no tenemos uno confirmado.' ] ) );
		}

		var ritmo = crear( 'div', 'raff-ritmo' );
		ritmo.appendChild( crear( 'span', '', 'La mía cocina:' ) );
		[ [ 'más despacio', 10 ], [ 'normal', 0 ], [ 'más fuerte', -10 ] ].forEach( function ( o ) {
			var actual = mia.ritmo || 0;
			var puesto = o[ 1 ] === 0 ? actual === 0 : o[ 1 ] > 0 ? actual > 0 : actual < 0;
			var b = boton( o[ 0 ] + ( puesto && actual ? ' (' + ( actual > 0 ? '+' : '−' ) + Math.abs( actual ) + ' %)' : '' ), 'raff-opcion', function () {
				cambiarRitmo( o[ 1 ] );
			} );
			b.setAttribute( 'aria-pressed', puesto );
			ritmo.appendChild( b );
		} );
		caja.appendChild( ritmo );
		caja.appendChild( crear( 'p', 'raff-aviso', 'Orientativo: depende del tamaño de las piezas. Con carne, pollo y pescado manda el termómetro.' ) );

		var pie = crear( 'p', 'raff-pie' );
		if ( mia.opinion ) {
			var o = crear( 'a', '', 'Nuestra opinión' );
			o.href = AJUSTES.web + mia.opinion + '/';
			pie.appendChild( o );
		}
		pie.appendChild( boton( 'Cambiar', 'raff-enlace', elegir ) );
		pie.appendChild( boton( 'Quitar', 'raff-enlace', function () {
			try {
				localStorage.removeItem( 'raff' );
			} catch ( e ) {}
			location.reload();
		} ) );
		caja.appendChild( pie );
	}

	function cambiarRitmo( nuevo ) {
		mia.ritmo = Math.max( -30, Math.min( 30, nuevo ) );
		guardar( mia );
		pintarFreidora();
	}

	/* ---------- Elegir modelo ---------- */

	function opcion( valor, texto ) {
		var o = crear( 'option', '', texto );
		o.value = valor;
		return o;
	}

	function campo( nombre, control ) {
		var l = crear( 'label', 'raff-campo', nombre );
		l.appendChild( control );
		return l;
	}

	function elegir() {
		caja.textContent = '';
		abrir.hidden = true;
		caja.appendChild( crear( 'p', 'raff-titulo', '🍟 ¿Qué freidora tienes?' ) );
		var zona = crear( 'div', 'raff-form' );
		caja.appendChild( zona );
		zona.appendChild( crear( 'p', '', 'Cargando modelos…' ) );
		fetch( AJUSTES.modelos ).then( function ( r ) {
			return r.ok ? r.json() : {};
		} ).catch( function () {
			return {};
		} ).then( function ( modelos ) {
			zona.textContent = '';
			var marcas = Object.keys( modelos );
			var marca = crear( 'select' );
			marca.appendChild( opcion( '', 'Elige la marca' ) );
			marcas.forEach( function ( m ) {
				marca.appendChild( opcion( m, m ) );
			} );
			marca.appendChild( opcion( '-', 'Otra marca o no sé cuál es' ) );
			var modelo = crear( 'select' );
			var filaModelo = campo( 'Modelo', modelo );
			var tipo = crear( 'select' );
			[ [ 'una', 'Una cesta' ], [ 'doble', 'Dos cestas' ], [ 'flex', 'Una cesta grande con separador' ], [ 'horno', 'Horno con bandejas' ] ].forEach( function ( t ) {
				tipo.appendChild( opcion( t[ 0 ], t[ 1 ] ) );
			} );
			var litros = crear( 'input' );
			litros.type = 'number';
			litros.min = 1;
			litros.max = 40;
			litros.step = 'any';
			litros.inputMode = 'decimal';
			litros.placeholder = 'Por ejemplo, 5,5';
			var mano = crear( 'div', 'raff-mano' );
			mano.appendChild( campo( 'Forma', tipo ) );
			mano.appendChild( campo( 'Litros en total', litros ) );
			var error = crear( 'p', 'raff-error' );
			error.setAttribute( 'role', 'alert' );

			function ver() {
				var lista = modelos[ marca.value ];
				var aMano = marca.value === '-' || ! marcas.length || ( lista && modelo.value === '-' );
				filaModelo.hidden = ! lista;
				mano.hidden = ! aMano;
			}
			marca.addEventListener( 'change', function () {
				modelo.textContent = '';
				( modelos[ marca.value ] || [] ).forEach( function ( m, i ) {
					modelo.appendChild( opcion( i, m[ 0 ] + ( /\d\s*L\b/.test( m[ 0 ] ) ? '' : ' (' + coma( m[ 1 ] ) + ' L)' ) ) );
				} );
				modelo.appendChild( opcion( '-', 'El mío no está' ) );
				ver();
			} );
			modelo.addEventListener( 'change', ver );
			if ( marcas.length ) {
				zona.appendChild( campo( 'Marca', marca ) );
				zona.appendChild( filaModelo );
			}
			zona.appendChild( mano );
			zona.appendChild( error );
			zona.appendChild( boton( 'Adaptar la receta', 'raff-boton', function () {
				var m = ( modelos[ marca.value ] || [] )[ modelo.value ];
				var l = parseFloat( String( litros.value ).replace( ',', '.' ) );
				if ( ! m && ( mano.hidden || ! ( l >= 1 && l <= 40 ) ) ) {
					error.textContent = mano.hidden ? 'Elige la marca para seguir.' : 'Escribe los litros: suelen venir en la caja o en la pegatina de debajo.';
					return;
				}
				mia = m ? { marca: marca.value, modelo: m[ 0 ], litros: m[ 1 ], tipo: m[ 2 ], opinion: m[ 3 ] } : { litros: l, tipo: tipo.value };
				guardar( mia );
				pintarFreidora();
				revisarKit();
			} ) );
			ver();
			( marcas.length ? marca : litros ).focus();
		} );
	}

	/* ---------- Raciones ---------- */

	var FRACCIONES = { '½': 0.5, '¼': 0.25, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3 };
	// Prefijo (emoji, «Zumo de»…), cantidad, segunda cantidad y resto.
	var CANTIDAD = '(?:\\d+\\s*[½¼¾⅓⅔]|[½¼¾⅓⅔]|\\d+\\s+\\d/\\d|\\d+/\\d+|\\d+(?:[.,]\\d+)?)';
	var INGREDIENTE = new RegExp( '^([^\\p{L}\\d½¼¾⅓⅔]*(?:[^:\\d(]{3,50}: )?(?:(?:El |La )?(?:Zumo y ralladura|Zumo|Ralladura|Piel|Jugo) de )?)(' + CANTIDAD + '|(?:Medi[oa]|Una?)(?= (?!pizca|poco|puñado|chorr|pellizc|toque)))(?:(\\s*-\\s*|\\s+[ao]\\s+)(' + CANTIDAD + '))?(\\s*)(.*)$', 'iu' );
	var PLURALES = [ [ 'cucharada', 'cucharadas' ], [ 'cucharadita', 'cucharaditas' ], [ 'diente', 'dientes' ], [ 'huevo', 'huevos' ], [ 'cebolla', 'cebollas' ], [ 'cebolleta', 'cebolletas' ], [ 'limón', 'limones' ], [ 'lima', 'limas' ], [ 'naranja', 'naranjas' ], [ 'tomate', 'tomates' ], [ 'patata', 'patatas' ], [ 'zanahoria', 'zanahorias' ], [ 'calabacín', 'calabacines' ], [ 'berenjena', 'berenjenas' ], [ 'pimiento', 'pimientos' ], [ 'pechuga', 'pechugas' ], [ 'muslo', 'muslos' ], [ 'filete', 'filetes' ], [ 'lomo', 'lomos' ], [ 'lata', 'latas' ], [ 'sobre', 'sobres' ], [ 'hoja', 'hojas' ], [ 'rama', 'ramas' ], [ 'ramita', 'ramitas' ], [ 'loncha', 'lonchas' ], [ 'rebanada', 'rebanadas' ], [ 'rodaja', 'rodajas' ], [ 'lámina', 'láminas' ], [ 'vaso', 'vasos' ], [ 'taza', 'tazas' ], [ 'yema', 'yemas' ], [ 'clara', 'claras' ], [ 'manzana', 'manzanas' ], [ 'plátano', 'plátanos' ], [ 'aguacate', 'aguacates' ], [ 'pierna', 'piernas' ], [ 'puerro', 'puerros' ], [ 'yogur', 'yogures' ], [ 'pizca', 'pizcas' ], [ 'manojo', 'manojos' ], [ 'manojito', 'manojitos' ], [ 'mazorca', 'mazorcas' ], [ 'puñado', 'puñados' ], [ 'tortilla', 'tortillas' ], [ 'coliflor', 'coliflores' ], [ 'brócoli', 'brócolis' ], [ 'boniato', 'boniatos' ], [ 'guindilla', 'guindillas' ], [ 'paquete', 'paquetes' ], [ 'bote', 'botes' ] ];
	var ADJETIVOS = /^((?: de ajo)?,? ?)(batid|picad|pelad|median|pequeñ|fresc|enter|cortad|laminad|roj|limpi|madur|machacad|cocid|rallad)([oa])(s?)(?![\p{L}])/iu;

	function valor( t ) {
		t = t.trim();
		if ( /^medi/i.test( t ) ) {
			return 0.5;
		}
		if ( /^una?$/i.test( t ) ) {
			return 1;
		}
		var f = t.slice( -1 );
		if ( FRACCIONES[ f ] ) {
			return ( parseInt( t, 10 ) || 0 ) + FRACCIONES[ f ];
		}
		var q = /^(?:(\d+)\s+)?(\d+)\/(\d+)$/.exec( t );
		return q ? ( +q[ 1 ] || 0 ) + q[ 2 ] / q[ 3 ] : parseFloat( t.replace( ',', '.' ) );
	}

	/** Gramos y mililitros, a números que se puedan pesar; lo demás, a cuartos. */
	function escribir( n, unidad ) {
		if ( /^(g|gr|ml|cc|gramos|mililitros)$/i.test( unidad ) ) {
			return coma( n >= 100 ? Math.round( n / 5 ) * 5 : n >= 10 ? Math.round( n ) : Math.round( n * 10 ) / 10 );
		}
		if ( /^(kg|l|cl|kilos?|litros?)$/i.test( unidad ) ) {
			return coma( Math.round( n * 100 ) / 100 );
		}
		if ( n < 0.19 ) {
			return '⅛';
		}
		var cuartos = Math.max( 1, Math.round( n * 4 ) );
		if ( Math.abs( n - 1 / 3 ) < 0.03 || Math.abs( n - 2 / 3 ) < 0.03 ) {
			return n < 0.5 ? '⅓' : '⅔';
		}
		return ( Math.floor( cuartos / 4 ) || '' ) + [ '', '¼', '½', '¾' ][ cuartos % 4 ];
	}

	/** Palabras que no están en la lista: «bogavante» → «bogavantes», «capón» → «capones». */
	function enNumero( palabra, varios ) {
		if ( varios ) {
			return /s$/i.test( palabra ) ? palabra : /ón$/.test( palabra ) ? palabra.slice( 0, -2 ) + 'ones' : /z$/.test( palabra ) ? palabra.slice( 0, -1 ) + 'ces' : /[aeiouáéót]$/.test( palabra ) ? palabra + 's' : palabra + 'es';
		}
		return palabra.replace( /^panes$/, 'pan' ).replace( /([aeiou])s$/, '$1' );
	}

	/** «huevo batido» → «huevos batidos». */
	function concordar( resto, varios ) {
		return resto.replace( ADJETIVOS, function ( _, h, raiz, genero ) {
			return h + raiz + genero + ( varios ? 's' : '' );
		} );
	}

	/** Una línea puede llevar varias cantidades («200 g de harina y 80 g de azúcar»): se cambia cada una. */
	function escalar( texto, por ) {
		if ( por === 1 ) {
			return texto;
		}
		var nivel = 0, seguir = false, trozos = [];
		texto.split( /(\(|\)|, (?=[\d½¼¾])| (?:y|o|\+) (?=[\d½¼¾]))/ ).forEach( function ( t ) {
			// Lo que va entre paréntesis se queda con su trozo.
			nivel += t === '(' ? 1 : 0;
			if ( trozos.length && ( nivel || seguir ) ) {
				trozos[ trozos.length - 1 ] += t;
			} else {
				trozos.push( t );
			}
			seguir = false;
			if ( t === ')' && nivel ) {
				nivel--;
				seguir = true;
			}
		} );
		return trozos.map( function ( t ) {
			return escalarTrozo( t, por );
		} ).join( '' );
	}

	function escalarTrozo( texto, por ) {
		// «Una cucharadita por pieza» ya crece sola con las piezas.
		if ( /\b(por (?!la |las |el |los |encima|dentro|fuera)\p{L}+|(?:para|en) cada)\b/iu.test( texto.replace( /\([^)]*\)/g, '' ) ) && ! /\d{2,}\s*(?:g|ml)\b/.test( texto ) ) {
			return texto;
		}
		texto = texto.replace( /\b(un|1) cuarto de (?=\p{L})/iu, '¼ de ' );
		var m = INGREDIENTE.exec( texto );
		if ( m && /^[cm]m\b/.test( m[ 6 ] ) ) {
			return texto; // Medidas: «y 2-3 cm de grosor».
		}
		if ( ! m ) {
			return texto + ( /[\d½¼¾]/.test( texto ) ? ' (cantidades de la receta original)' : '' );
		}
		var resto = m[ 6 ];
		var unidad = ( /^[\p{L}]+/u.exec( resto ) || [ '' ] )[ 0 ];
		var a = valor( m[ 2 ] ) * por;
		var b = m[ 4 ] ? valor( m[ 4 ] ) * por : a;
		var enLista = false, varios = b > 1.12;
		PLURALES.forEach( function ( p ) {
			if ( unidad.toLowerCase() === p[ 0 ] || unidad.toLowerCase() === p[ 1 ] ) {
				enLista = true;
				resto = p[ varios ? 1 : 0 ] + concordar( resto.slice( unidad.length ), varios );
			}
		} );
		if ( ! enLista && unidad && ! /^(g|gr|gramos|kg|kilos?|ml|cl|l|litros?|cc|cm|de|del|al|x|unidad|unidades)$/i.test( unidad ) ) {
			resto = enNumero( unidad, varios ) + concordar( resto.slice( unidad.length ), varios );
		}
		resto = resto.replace( /\((?=[^)]*\d)/, '(en la receta original, ' );
		var uno = escribir( a, unidad );
		var dos = escribir( b, unidad );
		return m[ 1 ] + uno + ( dos !== uno ? '-' + dos : '' ) + ( m[ 5 ] || ( /^[½¼¾⅓⅔\d]/.test( m[ 2 ] ) ? '' : ' ' ) ) + resto;
	}

	var originales = Array.prototype.map.call( lista.children, function ( li ) {
		// En su propia etiqueta: el tema pone delante una casilla que no se debe tocar.
		var caja = crear( 'span' );
		Array.prototype.slice.call( li.childNodes ).forEach( function ( n ) {
			if ( n.nodeName !== 'INPUT' ) {
				caja.appendChild( n );
			}
		} );
		li.appendChild( caja );
		return { caja: caja, html: caja.innerHTML, texto: caja.textContent.trim() };
	} );

	function ingredientes() {
		return originales.map( function ( o ) {
			return escalar( o.texto, factor );
		} );
	}

	function montarRaciones() {
		var barra = crear( 'div', 'raff-raciones' );
		var base = receta ? receta.n : 1;
		var salto = ! receta ? 0.5 : base <= 8 ? 1 : Math.max( 2, Math.round( base / 4 ) );
		var ahora = base;
		var cuenta = crear( 'b', '' );
		cuenta.setAttribute( 'aria-live', 'polite' );
		var nota = crear( 'p', 'raff-aviso', 'Las cantidades cambian; los tiempos no. Con más comida, haz más tandas en vez de llenar la cesta.' );

		function pintar() {
			factor = ahora / base;
			var que = receta ? receta.que : '';
			if ( receta && receta.personas && ahora === 1 ) {
				que = que.replace( /^raciones/i, 'ración' ).replace( /^porciones/i, 'porción' ).replace( /^personas/i, 'persona' );
			} else if ( receta && receta.personas ) {
				que = que.replace( /^ración\b/i, 'raciones' ).replace( /^porción\b/i, 'porciones' ).replace( /^persona\b/i, 'personas' );
			}
			cuenta.textContent = receta ? ( ahora === base ? receta.texto : ahora + ' ' + que ) : '× ' + coma( ahora );
			nota.hidden = ahora === base;
			menos.disabled = ahora - salto <= 0;
			mas.disabled = factor >= 4;
			originales.forEach( function ( o ) {
				if ( factor === 1 ) {
					o.caja.innerHTML = o.html;
				} else {
					o.caja.textContent = escalar( o.texto, factor );
				}
			} );
			pintarFreidora();
		}
		var menos = boton( '−', 'raff-redondo', function () {
			ahora -= salto;
			pintar();
		} );
		var mas = boton( '+', 'raff-redondo', function () {
			ahora += salto;
			pintar();
		} );
		menos.setAttribute( 'aria-label', 'Menos cantidad' );
		mas.setAttribute( 'aria-label', 'Más cantidad' );
		barra.appendChild( menos );
		barra.appendChild( cuenta );
		barra.appendChild( mas );
		barra.appendChild( nota );
		lista.parentNode.insertBefore( barra, lista );
		// La web ya tenía un «Raciones −/+» más sencillo en algunas recetas: que no salgan los dos.
		document.documentElement.classList.add( 'raff-raciones-propias' );
		pintar();
	}

	/* ---------- Kit a la cesta ---------- */

	function pintarKit() {
		var kit = document.querySelector( '.raff-kit' );
		if ( ! kit ) {
			return;
		}
		var marcadas = Array.prototype.slice.call( kit.querySelectorAll( 'input:checked' ) );
		var enlace = kit.querySelector( '.raff-cesta' );
		var total = kit.querySelector( '.raff-total' );
		enlace.hidden = ! marcadas.length;
		enlace.href = 'https://www.amazon.es/gp/aws/cart/add.html?AssociateTag=' + AJUSTES.etiqueta + marcadas.map( function ( x, i ) {
			return '&ASIN.' + ( i + 1 ) + '=' + x.value + '&Quantity.' + ( i + 1 ) + '=1';
		} ).join( '' );
		enlace.textContent = marcadas.length === 1 ? 'Añadir a la cesta de Amazon' : 'Añadir las ' + marcadas.length + ' cosas a la cesta de Amazon';
		var suma = marcadas.reduce( function ( t, x ) {
			return x.dataset.precio > 0 ? t + +x.dataset.precio : NaN;
		}, 0 );
		total.textContent = marcadas.length ? '' : 'Marca al menos una cosa.';
		if ( marcadas.length && suma ) {
			total.appendChild( document.createTextNode( 'Total: ' ) );
			total.appendChild( crear( 'b', '', ( suma / 100 ).toFixed( 2 ).replace( '.', ',' ) + ' €' ) );
		}
	}

	/* ---------- Modo cocina ---------- */

	var ventana, pantalla = 0, crono = [], bloqueo = null, audio = null, reloj = null, idCrono = 0;

	function pedirPantalla() {
		if ( navigator.wakeLock && ventana && ventana.open && document.visibilityState === 'visible' ) {
			navigator.wakeLock.request( 'screen' ).then( function ( b ) {
				bloqueo = b;
			} ).catch( function () {} ); // Con poca batería el móvil lo niega: se cocina igual.
		}
	}

	function pitar() {
		if ( audio ) {
			[ 0, 0.25, 0.5 ].forEach( function ( t ) {
				var o = audio.createOscillator(), g = audio.createGain();
				o.frequency.value = 880;
				g.gain.setValueAtTime( 0.4, audio.currentTime + t );
				g.gain.exponentialRampToValueAtTime( 0.001, audio.currentTime + t + 0.2 );
				o.connect( g );
				g.connect( audio.destination );
				o.start( audio.currentTime + t );
				o.stop( audio.currentTime + t + 0.2 );
			} );
		}
		if ( navigator.vibrate ) {
			navigator.vibrate( [ 300, 100, 300 ] );
		}
	}

	function ponerCrono( nombre, min, mitad ) {
		var ahora = Date.now();
		crono.push( { id: ++idCrono, nombre: nombre, fin: ahora + min * 60000, mitad: mitad ? ahora + min * 30000 : 0, avisos: 0 } );
		latir();
		if ( ! reloj ) {
			reloj = setInterval( latir, 500 );
		}
	}

	var tituloPagina = document.title;

	function latir() {
		var ahora = Date.now();
		var sonando = false;
		crono.forEach( function ( c ) {
			if ( c.mitad && ahora >= c.mitad ) {
				c.mitad = 0;
				c.girar = ahora + 60000;
				pitar();
			}
			// Suena cada 4 segundos durante dos minutos, o hasta que se pare.
			if ( ahora >= c.fin && c.avisos < 30 && ahora >= c.fin + c.avisos * 4000 ) {
				c.avisos = Math.floor( ( ahora - c.fin ) / 4000 ) + 1;
				pitar();
			}
			sonando = sonando || ahora >= c.fin;
		} );
		document.title = sonando ? '⏰ ¡Tiempo! ' + tituloPagina : tituloPagina;
		pintarCronos( ahora );
		if ( ! crono.length ) {
			clearInterval( reloj );
			reloj = null;
		}
	}

	var franja = crear( 'div', 'raff-cronos' );

	function pintarCronos( ahora ) {
		var clave = crono.map( function ( c ) {
			return c.id + ( ahora >= c.fin ? 'f' : c.girar > ahora ? 'g' : '' );
		} ).join();
		if ( franja.dataset.clave !== clave ) {
			franja.dataset.clave = clave;
			franja.textContent = '';
			crono.forEach( function ( c ) {
				var fin = ahora >= c.fin;
				var fila = crear( 'div', 'raff-crono' + ( fin ? ' raff-fin' : c.girar > ahora ? ' raff-girar' : '' ) );
				fila.setAttribute( 'role', fin || c.girar > ahora ? 'alert' : 'group' );
				fila.appendChild( crear( 'span', '', fin ? '¡Tiempo! ' + c.nombre : c.girar > ahora ? 'Mitad: dale la vuelta o agita. ' + c.nombre : c.nombre ) );
				c.hora = crear( 'b', '' );
				fila.appendChild( c.hora );
				fila.appendChild( boton( '+2 min', 'raff-mini', function () {
					c.fin = Math.max( c.fin, Date.now() ) + 120000;
					c.avisos = 0;
					latir();
				} ) );
				fila.appendChild( boton( fin ? 'Parar' : 'Quitar', 'raff-mini', function () {
					crono = crono.filter( function ( x ) {
						return x !== c;
					} );
					latir();
				} ) );
				franja.appendChild( fila );
			} );
		}
		crono.forEach( function ( c ) {
			var s = Math.max( 0, Math.ceil( ( c.fin - ahora ) / 1000 ) );
			var h = Math.floor( s / 3600 );
			c.hora.textContent = ( h ? h + ':' : '' ) + ( '0' + Math.floor( ( s % 3600 ) / 60 ) ).slice( -2 ) + ':' + ( '0' + s % 60 ).slice( -2 );
		} );
	}

	function enPalabras( min ) {
		var h = Math.floor( min / 60 ), m = min % 60;
		return ( h ? h + ' h' : '' ) + ( h && m ? ' ' : '' ) + ( m || ! h ? m + ' min' : '' );
	}

	function listaIngredientes() {
		var ul = crear( 'ul', 'raff-reunir' );
		ingredientes().forEach( function ( t ) {
			var li = crear( 'li' );
			var l = crear( 'label' );
			var c = crear( 'input' );
			c.type = 'checkbox';
			l.appendChild( c );
			l.appendChild( crear( 'span', '', t ) );
			li.appendChild( l );
			ul.appendChild( li );
		} );
		return ul;
	}

	function pintarPaso() {
		var cuerpo = ventana.querySelector( '.raff-paso' );
		var total = pasos.length + 2;
		cuerpo.textContent = '';
		ventana.querySelector( '.raff-barra i' ).style.width = ( pantalla + 1 ) / total * 100 + '%';
		var cual = ventana.querySelector( '.raff-cual' );
		var p = pasos[ pantalla - 1 ];
		cual.textContent = pantalla === 0 ? 'Antes de empezar' : p ? 'Paso ' + pantalla + ' de ' + pasos.length : 'Terminado';
		if ( pantalla === 0 ) {
			cuerpo.appendChild( crear( 'h2', '', 'Ten todo a mano' ) );
			cuerpo.appendChild( listaIngredientes() );
		} else if ( p ) {
			cuerpo.appendChild( crear( 'h2', '', p.titulo ) );
			p.cuerpo.forEach( function ( e ) {
				cuerpo.appendChild( e.cloneNode( true ) );
			} );
			if ( factor !== 1 && /\d+\s*(g|ml|kg)\b/.test( cuerpo.textContent ) ) {
				cuerpo.appendChild( crear( 'p', 'raff-aviso', 'Has cambiado las raciones: las cantidades de este paso son las de la receta original. Mira la lista de ingredientes.' ) );
			}
			var botones = crear( 'div', 'raff-tiempos' );
			p.tiempos.forEach( function ( t ) {
				var min = t.cocina ? ajustado( t.min ) : minutos( t.min );
				var max = t.cocina ? ajustado( t.max ) : minutos( t.max );
				var b = boton( '⏱️ Poner ' + enPalabras( min ), 'raff-boton', function () {
					ponerCrono( 'Paso ' + pasoDe( p ), min, t.mitad );
				} );
				if ( max > min ) {
					b.appendChild( crear( 'small', '', 'Mira entonces; puede tardar hasta ' + enPalabras( max ) ) );
				} else if ( t.cocina && min >= 8 ) {
					b.appendChild( crear( 'small', '', 'Primer vistazo en el minuto ' + primerVistazo( t ) ) );
				}
				botones.appendChild( b );
			} );
			cuerpo.appendChild( botones );
			var ver = crear( 'details' );
			ver.appendChild( crear( 'summary', '', 'Ver ingredientes' ) );
			ver.appendChild( listaIngredientes() );
			cuerpo.appendChild( ver );
		} else {
			pintarFinal( cuerpo );
		}
		var atras = ventana.querySelector( '.raff-atras' );
		var sigue = ventana.querySelector( '.raff-sigue' );
		atras.disabled = pantalla === 0;
		sigue.textContent = pantalla === pasos.length + 1 ? 'Cerrar' : pantalla === pasos.length ? 'Terminar' : 'Siguiente';
		cuerpo.scrollTop = 0;
	}

	function pasoDe( p ) {
		return pasos.indexOf( p ) + 1;
	}

	/** La respuesta ajusta los tiempos de las demás recetas en este navegador. */
	function pintarFinal( cuerpo ) {
		cuerpo.appendChild( crear( 'h2', '', '¡A la mesa!' ) );
		cuerpo.appendChild( crear( 'p', '', '¿Cómo te ha quedado con estos tiempos? Lo tendremos en cuenta en las próximas recetas que abras aquí.' ) );
		var zona = crear( 'div', 'raff-tiempos' );
		[ [ 'Le faltaba', 10 ], [ 'En su punto', 0 ], [ 'Se pasó', -10 ] ].forEach( function ( o ) {
			zona.appendChild( boton( o[ 0 ], 'raff-boton raff-claro', function () {
				cambiarRitmo( ( mia.ritmo || 0 ) + o[ 1 ] );
				var r = mia.ritmo;
				zona.textContent = '';
				zona.appendChild( crear( 'p', 'raff-hecho', r === 0 ? 'Anotado: tus tiempos se quedan como en la receta.' : 'Anotado: desde ahora verás los minutos de cocción con un ' + Math.abs( r ) + ' % ' + ( r > 0 ? 'más' : 'menos' ) + '.' ) );
			} ) );
		} );
		cuerpo.appendChild( zona );
	}

	function mover( n ) {
		pantalla += n;
		if ( pantalla > pasos.length + 1 ) {
			ventana.close();
			pantalla = 0;
			return;
		}
		pantalla = Math.max( 0, pantalla );
		pintarPaso();
	}

	function cocinar() {
		if ( ! ventana ) {
			ventana = crear( 'dialog', 'raff-ventana' );
			ventana.setAttribute( 'aria-label', 'Modo cocina' );
			var arriba = crear( 'div', 'raff-arriba' );
			arriba.appendChild( crear( 'span', 'raff-cual' ) );
			arriba.appendChild( boton( '✕ Salir', 'raff-mini', function () {
				ventana.close();
			} ) );
			var barra = crear( 'div', 'raff-barra' );
			barra.appendChild( crear( 'i' ) );
			var abajo = crear( 'div', 'raff-abajo' );
			abajo.appendChild( boton( 'Atrás', 'raff-boton raff-claro raff-atras', function () {
				mover( -1 );
			} ) );
			abajo.appendChild( boton( 'Siguiente', 'raff-boton raff-sigue', function () {
				mover( 1 );
			} ) );
			[ arriba, barra, crear( 'div', 'raff-paso' ) ].forEach( function ( e ) {
				ventana.appendChild( e );
			} );
			ventana.appendChild( franja );
			ventana.appendChild( abajo );
			ventana.addEventListener( 'keydown', function ( e ) {
				if ( e.key === 'ArrowRight' && pantalla <= pasos.length ) {
					mover( 1 );
				} else if ( e.key === 'ArrowLeft' ) {
					mover( -1 );
				}
			} );
			ventana.addEventListener( 'close', function () {
				document.documentElement.classList.remove( 'raff-abierta' );
				if ( bloqueo ) {
					bloqueo.release();
					bloqueo = null;
				}
				// Los cronómetros siguen a la vista fuera del modo cocina.
				document.body.appendChild( franja );
			} );
			document.body.appendChild( ventana );
			document.addEventListener( 'visibilitychange', pedirPantalla );
		}
		ventana.insertBefore( franja, ventana.lastChild );
		var Audio = window.AudioContext || window.webkitAudioContext;
		if ( ! audio && Audio ) {
			audio = new Audio(); // Tiene que nacer de un toque: si no, el móvil no deja sonar.
		}
		ventana.showModal();
		document.documentElement.classList.add( 'raff-abierta' );
		pedirPantalla();
		pintarPaso();
	}

	/* ---------- Arranque ---------- */

	abrir.addEventListener( 'click', elegir );
	if ( window.HTMLDialogElement && pasos.length ) {
		panel.querySelector( '[data-raff="cocinar"]' ).addEventListener( 'click', cocinar );
		var otro = boton( '👩‍🍳 Modo cocina: paso a paso con cronómetros', 'raff-boton raff-entrada', cocinar );
		var cabecera = seccionPasos.querySelector( 'h2' );
		cabecera.parentNode.insertBefore( otro, cabecera.nextSibling );
	} else {
		panel.querySelector( '[data-raff="cocinar"]' ).hidden = true;
	}
	montarRaciones();
	if ( mia.litros ) {
		revisarKit();
	}
	document.addEventListener( 'change', function ( e ) {
		if ( e.target.closest && e.target.closest( '.raff-kit' ) ) {
			pintarKit();
		}
	} );

	// Solo para las pruebas.
	if ( window.RAFF_PRUEBAS ) {
		window.RAFF_PRUEBAS = { tiemposDe: tiemposDe, escalar: escalar };
	}
}() );
