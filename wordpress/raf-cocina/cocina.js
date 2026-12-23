/* RAF Cocina: «Mi freidora», modo cocina y minutos reales. Lee la receta de la propia página. */
( function () {
	'use strict';
	var nodo = document.getElementById( 'rafk-datos' ), D = nodo ? JSON.parse( nodo.textContent ) : null, art = document.querySelector( '.raf-modern-recipe' );
	var pasosDom = art ? [].slice.call( art.querySelectorAll( '.raf-step' ) ) : [];
	if ( ! D || ! pasosDom.length ) { return; }

	var CLAVE = 'raf_mi_freidora', TIPOS = { una: 'una cesta', doble: 'dos cajones', flex: 'cesta con divisor', horno: 'horno de sobremesa' };

	/* ---------- utilidades ---------- */
	function el( html ) { var t = document.createElement( 'template' ); t.innerHTML = html.trim(); return t.content.firstElementChild; }
	function esc( s ) { return String( s ).replace( /[&<>"']/g, function ( c ) { return '&#' + c.charCodeAt( 0 ) + ';'; } ); }
	function txt( n ) { return ( n ? n.textContent : '' ).replace( /\s+/g, ' ' ).trim(); }
	function coma( n ) { return String( n ).replace( '.', ',' ); }
	function sinTildes( s ) { return s.normalize( 'NFD' ).replace( /[\u0300-\u036f]/g, '' ).toLowerCase(); }
	function leer( k ) { try { return JSON.parse( localStorage.getItem( k ) ); } catch ( e ) { return null; } }
	function guardar( k, v ) { try { if ( v === null ) { localStorage.removeItem( k ); } else { localStorage.setItem( k, JSON.stringify( v ) ); } } catch ( e ) {} }

	/* ---------- datos de la receta ---------- */
	/** «20 min tapada + 5 destapada» → [25, 25]; «25-28 min + reposo» → [25, 28]; null si no habla de minutos. */
	function sumar( t ) {
		t = t.split( /[(:,]/ )[ 0 ];
		if ( ! /\dmin|\bmin/i.test( t ) || /\d\s*h\b|hora/i.test( t ) ) { return null; }
		var a = 0, b = 0;
		t.split( '+' ).forEach( function ( x ) {
			var m = x.match( /(\d+)(?:\s*(?:-|–|a)\s*(\d+))?(?!\s*[°º\d])/ );
			if ( m ) { a += +m[ 1 ]; b += +( m[ 2 ] || m[ 1 ] ); }
		} );
		return a ? [ a, b ] : null;
	}
	function datosReceta() {
		var r = { titulo: txt( art.querySelector( 'h1' ) ) || document.title, raciones: 0, unidad: 'raciones', personas: false, min: 0, max: 0, temp: '' };
		var filas = [];
		art.querySelectorAll( '.raf-info-item' ).forEach( function ( i ) {
			var s = i.querySelector( 'strong' ), m = i.querySelector( 'small' );
			filas.push( [ sinTildes( txt( m ) ), txt( s ) ] );
		} );
		var ficha = art.querySelector( '.raf-temperature-card' );
		if ( ficha ) {
			ficha.querySelectorAll( 'tr' ).forEach( function ( f ) {
				if ( f.cells.length === 2 ) { filas.push( [ sinTildes( txt( f.cells[ 0 ] ) ), txt( f.cells[ 1 ] ) ] ); }
			} );
		}
		filas.forEach( function ( f ) {
			var m;
			if ( /^(racion|unidades|cantidad)/.test( f[ 0 ] ) && ! r.raciones && ( m = f[ 1 ].match( /(\d+)(?:\s*(?:-|–|a)\s*(\d+))?\s*([a-záéíóúñ]*)/i ) ) ) {
				if ( /^(g|kg|ml|l|de|min|cm)$/i.test( m[ 3 ] ) ) { return; }
				r.raciones = +( m[ 2 ] || m[ 1 ] );
				r.unidad = m[ 3 ] || 'raciones';
				r.personas = ! m[ 3 ] || /^(personas?|raci|comensal)/i.test( m[ 3 ] );
			}
			if ( ! r.temp && ( m = f[ 1 ].match( /(\d{2,3})(?:\s*(?:-|–|a)\s*\d{2,3})?\s*[°º]/ ) ) ) { r.temp = m[ 0 ].replace( /\s*[°º]$/, '' ) + ' °C'; }
		} );
		// El tiempo de cocción: primero la fila «Cocción»; luego la ficha rápida. «Tiempo total» incluye la preparación y no vale.
		[ /^coccion/, /^tiempo( de coccion| en (la )?freidora)?$/ ].some( function ( re ) {
			return filas.some( function ( f ) {
				var m = re.test( f[ 0 ] ) && ! /^\D*total/i.test( f[ 1 ] ) && sumar( f[ 1 ] );
				if ( ! m ) { return false; }
				r.min = m[ 0 ]; r.max = m[ 1 ];
				return true;
			} );
		} );
		return r;
	}
	var R = datosReceta();
	var pasos = pasosDom.map( function ( p ) {
		var img = p.querySelector( 'img:not(noscript img)' );
		return {
			titulo: txt( p.querySelector( 'h3' ) ),
			parrafos: [].map.call( p.querySelectorAll( 'p, li' ), txt ).filter( function ( t ) { return t && ! /amazon/i.test( t ); } ),
			foto: img ? ( img.getAttribute( 'data-src' ) || img.getAttribute( 'src' ) ) : ''
		};
	} );
	// Sin fila de cocción: vale el tiempo más largo de los pasos que nombran los grados o la freidora.
	if ( ! R.min ) {
		pasos.forEach( function ( p ) {
			if ( ! /[°º]|freidora/i.test( p.parrafos.join( ' ' ) ) ) { return; }
			tiempos( p ).forEach( function ( t ) { if ( t.n > R.min && t.n <= 120 ) { R.min = t.n; R.max = t.x || t.n; } } );
		} );
	}
	var textoPasos = sinTildes( pasos.map( function ( p ) { return p.titulo + ' ' + p.parrafos.join( ' ' ); } ).join( ' ' ) );
	var conMolde = /\b(moldes?|fuente|ramequin(es)?|flaneras?|cazuela|cocotte)\b/.test( textoPasos );

	/* ---------- raciones ---------- */
	var FRAC = { '½': 0.5, '¼': 0.25, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3 };
	var NUM = '(\\d+\\s*[½¼¾⅓⅔]|[½¼¾⅓⅔]|\\d+\\s*/\\s*\\d+|\\d+(?:[.,]\\d+)?)';
	var UNIDAD = /^(kg|g|gr|ml|l|cl|dl|cm|mm|min|°|º|%)$/i;
	var PARAR = /^(de|del|con|sin|para|en|al?|o|u|y|e|por|mas|muy|cada|tipo|bien|como|que|si|extra|xl|aprox\.?)$/;
	function numero( s ) {
		s = s.replace( /\s/g, '' );
		var u = s.slice( -1 );
		if ( FRAC[ u ] ) { return ( parseFloat( s ) || 0 ) + FRAC[ u ]; }
		if ( s.indexOf( '/' ) > 0 ) { var q = s.split( '/' ); return q[ 1 ] > 0 ? q[ 0 ] / q[ 1 ] : 0; }
		return parseFloat( s.replace( ',', '.' ) );
	}
	function cifra( n, unidad ) {
		if ( /^(g|gr|ml)$/i.test( unidad ) ) { return String( n >= 100 ? Math.round( n / 5 ) * 5 : n >= 10 ? Math.round( n ) : Math.max( 0.5, Math.round( n * 2 ) / 2 ) ).replace( '.', ',' ); }
		if ( UNIDAD.test( unidad ) ) { return coma( Math.round( n * 100 ) / 100 ); }
		var c = Math.max( 0.25, Math.round( n * 4 ) / 4 ), e = Math.floor( c ), f = c - e;
		return ( e || '' ) + ( f ? { 0.25: '¼', 0.5: '½', 0.75: '¾' }[ f ] : '' );
	}
	function plural( p ) {
		if ( /[aeoéáó]$/i.test( p ) ) { return p + 's'; }
		if ( /z$/i.test( p ) ) { return p.slice( 0, -1 ) + 'ces'; }
		if ( /ín$/i.test( p ) ) { return p.slice( 0, -2 ) + 'ines'; }
		if ( /ón$/i.test( p ) ) { return p.slice( 0, -2 ) + 'ones'; }
		return /[lrnd]$/i.test( p ) ? p + 'es' : p;
	}
	function singular( p ) {
		if ( /ones$/i.test( p ) ) { return p.slice( 0, -4 ) + 'ón'; }
		if ( /ines$/i.test( p ) ) { return p.slice( 0, -4 ) + 'ín'; }
		if ( /ces$/i.test( p ) ) { return p.slice( 0, -3 ) + 'z'; }
		if ( /(ores|ures|ares|ales|iles|oles|anes|enes|ades)$/i.test( p ) ) { return p.slice( 0, -2 ); }
		return /([aeo]|ot)s$/i.test( p ) ? p.slice( 0, -1 ) : p;
	}
	/** Cambia el número de las palabras que siguen a la cantidad: «1 cebolla grande» → «2 cebollas grandes». */
	function concordar( resto, antes, ahora ) {
		var cambia = antes <= 1 && ahora > 1 ? plural : antes > 1 && ahora <= 1 ? singular : null, fin = false, trasComa = false;
		if ( ! cambia ) { return resto; }
		return resto.replace( /(\s*)([^\s]+)/g, function ( todo, esp, pal ) {
			var limpia = pal.replace( /[,;.()]+$/, '' );
			if ( fin || /^\(/.test( pal ) || PARAR.test( sinTildes( limpia ) ) || /mente$/.test( limpia ) || /\d/.test( pal ) ) { fin = true; return todo; }
			if ( /[;.)]$/.test( pal ) ) { fin = true; }
			if ( trasComa && ! /(ad|id)[oa]s?$|^enter[oa]s?$/i.test( limpia ) ) { fin = true; return todo; }
			trasComa = trasComa || /,$/.test( pal );
			return esp + cambia( limpia ) + pal.slice( limpia.length );
		} );
	}
	var CONTABLE = 'cucharad(?:it)?as?|dientes?|huevos?|yemas?|claras?|limon(?:es)?|limón|naranjas?|limas?|vasos?|tazas?|hojas?|ramas?|ramitas?|sobres?|pizcas?|aguacates?|patatas?|ajos?|guindillas?|calabazas?';
	var RE_INICIO = new RegExp( '^([^\\dA-Za-zÁÉÍÓÚÑáéíóúñ½¼¾⅓⅔]*(?:Unos |Unas )?)' + NUM + '(?:(\\s*(?:-|–|a|o)\\s*)' + NUM + ')?(\\s*)(.*)$', 'i' );
	var RE_DENTRO = new RegExp( '(^|[\\s(+])' + NUM + '(?:(\\s*(?:-|–|a|o)\\s*)' + NUM + ')?(\\s*)((?:g|gr|ml|kg|l|litros?)(?![a-záéíóúñ])|(?:' + CONTABLE + ')(?![a-záéíóúñ]).*)', 'i' );
	/** «200-250 g cada uno» es el peso de cada pieza y no cambia; «40 g de cada uno» sí, porque es la cantidad total de cada cosa. */
	var POR_PIEZA = /^[^();+]*?(?:(?:^|[^e]|[^d]e)\s(?:cada un[oa]|por (?:pieza|unidad|persona))|\sc\/u)/i, POR_PIEZA_CONTADA = /^[^();+\d]*?(?:[^e]|[^d]e)\s(?:cada un[oa]|por (?:pieza|unidad|persona))/i;
	/** Una cantidad con lo que la sigue, ya multiplicada. */
	function cantidad( a, sep, b, esp, resto, f ) {
		var u = ( resto.match( /^[^\s,.;()]+/ ) || [ '' ] )[ 0 ], x = numero( a ), z = b ? numero( b ) : 0;
		if ( /^(%|°|º|cm|mm|min)/i.test( u ) ) { return a + ( sep || '' ) + ( b || '' ) + esp + resto; }
		if ( ! UNIDAD.test( u ) ) { resto = concordar( resto, z || x, Math.max( 0.25, Math.round( ( z || x ) * f * 4 ) / 4 ) ); }
		if ( /^(g|gr|ml)$/i.test( u ) && x * f >= 1000 && ! z ) { return coma( Math.round( x * f / 10 ) / 100 ) + esp + ( /^m/i.test( u ) ? 'l' : 'kg' ) + resto.slice( u.length ); }
		var c = cifra( x * f, u ), d = b ? cifra( z * f, u ) : '';
		return c + ( d && d !== c ? sep + d : '' ) + esp + resto;
	}
	/** Multiplica todas las cantidades de un ingrediente. El peso de cada pieza («2 filetes de 200 g») no cambia. */
	function escalar( t, f ) {
		if ( f === 1 ) { return t; }
		var hecho = '', m = t.match( RE_INICIO );
		if ( m ) {
			t = cantidad( m[ 2 ], m[ 3 ], m[ 4 ], m[ 5 ], m[ 6 ], f );
			var corte = t.match( new RegExp( '^' + NUM + '(?:\\s*(?:-|–|a|o)\\s*' + NUM + ')?\\s*[^\\s]*' ) );
			hecho = m[ 1 ] + corte[ 0 ]; t = t.slice( corte[ 0 ].length );
		}
		while ( ( m = t.match( RE_DENTRO ) ) ) {
			var antes = t.slice( 0, m.index ) + m[ 1 ], resto = t.slice( m.index + m[ 0 ].length ), peso = UNIDAD.test( m[ 6 ] ) || /^litro/i.test( m[ 6 ] );
			var num = m[ 2 ] + ( m[ 3 ] || '' ) + ( m[ 4 ] || '' ), nuevo;
			if ( ( peso && /(^|\s)de (unos |unas )?$/i.test( hecho + antes ) ) || ( peso ? POR_PIEZA : POR_PIEZA_CONTADA ).test( m[ 6 ] + resto ) ) { hecho += antes + num; t = m[ 5 ] + m[ 6 ] + resto; continue; }
			nuevo = cantidad( m[ 2 ], m[ 3 ], m[ 4 ], m[ 5 ], m[ 6 ], f );
			num = nuevo.match( new RegExp( '^' + NUM + '(?:\\s*(?:-|–|a|o)\\s*' + NUM + ')?' ) )[ 0 ];
			hecho += antes + num; t = nuevo.slice( num.length ) + resto;
		}
		return hecho + t;
	}
	var ingredientes = [].map.call( art.querySelectorAll( '.raf-ingredient-card li' ), function ( li ) { return { li: li, html: li.innerHTML, t: txt( li ) }; } );
	var quiero = R.raciones;
	function factor() { return R.raciones ? quiero / R.raciones : 1; }
	function contador() {
		var c = el( '<div class="rafk-rac"><span>Para</span><button type="button" aria-label="Menos">−</button><b aria-live="polite"></b><button type="button" aria-label="Más">+</button></div>' );
		var bs = c.querySelectorAll( 'button' ), salto = R.personas || R.raciones < 8 ? 1 : Math.max( 1, Math.round( R.raciones / 4 ) );
		bs[ 0 ].onclick = function () { quiero = Math.max( 1, quiero - salto ); pintar(); };
		bs[ 1 ].onclick = function () { quiero = Math.min( R.raciones * 4, quiero + salto ); pintar(); };
		return c;
	}
	function pintarRaciones() {
		document.querySelectorAll( '.rafk-rac b' ).forEach( function ( b ) { b.textContent = quiero + ' ' + ( quiero === 1 ? singular( R.unidad ) : R.raciones === 1 ? plural( R.unidad ) : R.unidad ); } );
		ingredientes.forEach( function ( i ) { if ( factor() === 1 ) { i.li.innerHTML = i.html; } else { i.li.textContent = escalar( i.t, factor() ); } } );
		document.querySelectorAll( '.rafk-rac-nota' ).forEach( function ( n ) { n.hidden = factor() === 1; } );
	}
	var tarjetaIng = art.querySelector( '.raf-ingredient-card' );
	if ( R.raciones && tarjetaIng ) {
		tarjetaIng.parentNode.insertBefore( contador(), tarjetaIng );
		tarjetaIng.parentNode.insertBefore( el( '<p class="rafk-rac-nota" hidden>Los minutos no se multiplican' + ( conMolde ? ', pero necesitarás otro tamaño de molde.' : ': si no cabe en una capa, hazlo en tandas.' ) + '</p>' ), tarjetaIng );
	}

	/* ---------- mi freidora: cálculos ---------- */
	var mia = leer( CLAVE );
	if ( ! mia || ! TIPOS[ mia.tipo ] || ! ( mia.litros > 0 ) ) { mia = null; }

	function cesta() { return mia.tipo === 'doble' ? mia.litros / 2 : mia.litros; }
	/** Personas que comen de una tanda en una sola capa. Estimación propia, la misma que usa el test de freidoras. */
	function caben() {
		var l = cesta(), n;
		if ( mia.tipo === 'horno' ) { return l < 13 ? 3 : l < 21 ? 4 : 6; }
		n = l < 2.6 ? 1 : l < 4.5 ? 2 : l < 5.5 ? 3 : l < 7.5 ? 4 : 5;
		return mia.tipo === 'doble' ? n * 2 : n;
	}
	/** Minuto en el que conviene empezar a mirar. */
	function mirar() {
		if ( ! R.min ) { return 0; }
		return mia.tipo === 'horno' ? R.min : Math.max( 1, Math.min( R.min - 1, Math.round( R.min * 0.85 ) ) );
	}
	function mediana( v ) {
		var l = [];
		Object.keys( v ).forEach( function ( m ) { for ( var i = 0; i < v[ m ]; i++ ) { l.push( +m ); } } );
		l.sort( function ( a, b ) { return a - b; } );
		return { n: l.length, m: l[ Math.floor( ( l.length - 1 ) / 2 ) ] };
	}
	/** Minutos votados: primero su mismo modelo; si no llega a 3 votos, freidoras del mismo tipo y tamaño parecido. */
	function votados() {
		if ( ! mia ) { return null; }
		var suyo = D.votos[ mia.id ], r = suyo && mediana( suyo[ 2 ] ), junto = {};
		if ( r && r.n >= 3 ) { r.de = 'con tu misma freidora'; return r; }
		Object.keys( D.votos ).forEach( function ( k ) {
			var v = D.votos[ k ];
			if ( v[ 1 ] !== mia.tipo || Math.abs( v[ 0 ] - mia.litros ) > 1.5 ) { return; }
			Object.keys( v[ 2 ] ).forEach( function ( m ) { junto[ m ] = ( junto[ m ] || 0 ) + v[ 2 ][ m ]; } );
		} );
		r = mediana( junto );
		if ( r.n < 3 ) { return null; }
		r.de = 'con freidoras parecidas a la tuya';
		return r;
	}
	/** Accesorios con los litros que declara su ficha (los mismos datos que la guía «accesorios compatibles»). */
	var ACC = [
		{ a: 'B0D3VCV459', n: 'Papel de 20-24 cm', d: 5, h: 8 },
		{ a: 'B0F8B1S4ZV', n: 'Papel de 16 cm', d: 2, h: 3.5 },
		{ a: 'B0DYDG6KPH', n: 'Molde de silicona de 19-23 cm', d: 4.5, h: 8 }
	];
	function vale( x ) { return mia.tipo === 'una' && mia.litros >= x.d && mia.litros <= x.h; }
	function accesorios() {
		var lista = ACC.filter( vale );
		var guia = '<a href="' + D.web + 'accesorios-compatibles-freidora-de-aire/">guía de medidas</a>';
		if ( mia.id === 'cecotec-cecofry-dual-9000-9l-cubeta-divisible-review' ) {
			lista = [ { a: 'B0DB2RH4LK', n: 'Molde rectangular para Cecofry Dual 9000' } ];
		}
		if ( ! lista.length ) {
			return mia.tipo === 'una' ? 'Las fichas no cubren tus ' + coma( mia.litros ) + ' L: mide la cesta y mira la ' + guia + '.'
				: ( mia.tipo === 'horno' ? 'Usa la bandeja o la rejilla de tu horno' : 'Tus cajones no tienen la forma de los moldes cuadrados' ) + ': mide antes de comprar. Te ayuda la ' + guia + '.';
		}
		return lista.map( function ( x ) {
			return '<a class="rafk-acc" href="https://www.amazon.es/dp/' + x.a + '?tag=' + D.etiqueta + '" target="_blank" rel="nofollow sponsored noopener" data-pos="mi-freidora">' + x.n + '</a>';
		} ).join( ' ' ) + '<small>Enlaces de afiliado de Amazon. Litros según la ficha del vendedor; mide tu cesta.</small>';
	}
	function tandas() {
		if ( conMolde ) { return 'Va en molde o fuente: tiene que caber en tu cesta y dejar aire alrededor.'; }
		if ( ! R.personas || ! quiero ) { return 'Ponlo en una sola capa. Si no cabe todo, hazlo en tandas.'; }
		var n = Math.ceil( quiero / caben() );
		if ( n === 1 ) { return mia.tipo === 'doble' && quiero > caben() / 2 ? '<b>De una vez</b>, repartido en los dos cajones.' : '<b>De una vez</b>, sin amontonar.'; }
		return '<b>' + n + ' tandas</b> para ' + quiero + ' ' + R.unidad + '. En la segunda mira 2 minutos antes: ya está caliente.';
	}
	function minutos() {
		var v = votados(), base = R.min ? ( R.min === R.max ? R.min : R.min + '-' + R.max ) + ' min' : '';
		if ( v ) { return '<b>' + v.m + ' min</b> es lo habitual ' + v.de + ' (' + v.n + ' votos).' + ( base ? ' La receta dice ' + base + '.' : '' ); }
		if ( ! base ) { return 'Sigue los de cada paso y mira un poco antes la primera vez.'; }
		return 'Mira desde el <b>minuto ' + mirar() + '</b>. La receta dice ' + base + ( R.temp ? ' a ' + R.temp : '' ) + ( mia.tipo === 'horno' ? ' y un horno de sobremesa puede pedir algo más.' : '.' );
	}

	/* ---------- mi freidora: caja y elección ---------- */
	var caja = el( '<section class="rafk-caja" id="mi-freidora" aria-label="Mi freidora"></section>' );
	function pintarCaja() {
		if ( ! mia ) {
			caja.innerHTML = '<div class="rafk-cab"><div><strong>¿Qué freidora tienes?</strong><p>Dímelo una vez y te adapto todas las recetas.</p></div></div><div class="rafk-bots"><button type="button" class="rafk-b rafk-elegir">Elegir mi freidora</button><button type="button" class="rafk-b rafk-b2 rafk-cocinar">Modo cocina</button></div>';
		} else {
			caja.innerHTML = '<div class="rafk-cab"><div><small>En tu freidora</small><strong>' + esc( mia.nombre ) + '</strong></div><button type="button" class="rafk-cambiar rafk-elegir">Cambiar</button></div>'
				+ '<dl><div><dt>Cantidad</dt><dd>' + tandas() + '</dd></div><div><dt>Minutos</dt><dd>' + minutos() + '</dd></div><div><dt>De tu medida</dt><dd>' + accesorios() + '</dd></div></dl>'
				+ '<div class="rafk-bots"><button type="button" class="rafk-b rafk-cocinar">Empezar en modo cocina</button></div><p class="rafk-pie">Cálculo orientativo nuestro, por litros y tipo de freidora.</p>';
		}
		caja.querySelector( '.rafk-elegir' ).onclick = elegir;
		caja.querySelector( '.rafk-cocinar' ).onclick = cocinar;
		marcarTarjetas();
	}
	/** En las tarjetas de Amazon de arriba, avisa si el papel o el molde no es de la medida del lector. */
	function marcarTarjetas() {
		document.querySelectorAll( '.rafk-medida' ).forEach( function ( m ) { m.remove(); } );
		if ( ! mia ) { return; }
		ACC.forEach( function ( x ) {
			document.querySelectorAll( '#necesitas a.raf2-ver[href*="' + x.a + '"] .raf2-nom' ).forEach( function ( n ) {
				var ok = vale( x );
				n.appendChild( el( '<span class="rafk-medida' + ( ok ? '' : ' rafk-no' ) + '">' + ( ok ? 'De tu medida' : 'Para cestas de ' + coma( x.d ) + ' a ' + coma( x.h ) + ' L' ) + '</span>' ) );
			} );
		} );
	}
	var modelos = null;
	function ventana( titulo, clase ) {
		var d = el( '<dialog class="rafk-dlg ' + ( clase || '' ) + '" aria-label="' + esc( titulo ) + '"><div class="rafk-dlg-cab"><strong>' + esc( titulo ) + '</strong><button type="button" class="rafk-x" aria-label="Cerrar">×</button></div><div class="rafk-dlg-c"></div></dialog>' );
		document.body.appendChild( d );
		d.querySelector( '.rafk-x' ).onclick = function () { d.close(); };
		d.addEventListener( 'close', function () { d.remove(); } );
		d.showModal();
		return d;
	}
	function elegir() {
		var d = ventana( 'Mi freidora' ), c = d.querySelector( '.rafk-dlg-c' );
		c.innerHTML = '<label class="rafk-lab" for="rafk-q">Marca o modelo</label><input id="rafk-q" type="search" autocomplete="off" placeholder="Por ejemplo, Cosori 5,5"><div class="rafk-lista" aria-live="polite"></div>'
			+ '<details class="rafk-otra"><summary>No la encuentro o no sé el modelo</summary><div class="rafk-tipos" role="group" aria-label="Tipo de freidora"></div><label class="rafk-lab" for="rafk-l">Litros: <b></b></label><input id="rafk-l" type="range" min="1.5" max="15" step="0.5" value="5.5"><button type="button" class="rafk-b">Guardar esta</button></details>'
			+ '<p class="rafk-pie">Se guarda solo en este navegador.' + ( mia ? ' <button type="button" class="rafk-olvidar">Borrar mi freidora</button>' : '' ) + '</p>';
		var q = c.querySelector( '#rafk-q' ), lista = c.querySelector( '.rafk-lista' ), l = c.querySelector( '#rafk-l' ), tipo = 'una', tipos = c.querySelector( '.rafk-tipos' );
		function poner( f ) { mia = f; guardar( CLAVE, f ); d.close(); pintar(); }
		function buscar() {
			var p = sinTildes( q.value ).replace( /(\d),(\d)/g, '$1.$2' ).split( /\s+/ ).filter( Boolean );
			lista.textContent = '';
			if ( ! modelos ) { return; }
			var hay = p.length ? modelos.filter( function ( m ) { var s = sinTildes( m[ 1 ] ) + ' ' + m[ 2 ] + 'l ' + m[ 2 ] + ' l'; return p.every( function ( x ) { return s.indexOf( x ) >= 0; } ); } ) : [];
			hay.slice( 0, 40 ).forEach( function ( m ) {
				var b = el( '<button type="button"><span>' + esc( m[ 1 ] ) + '</span><small>' + coma( m[ 2 ] ) + ' L, ' + TIPOS[ m[ 3 ] ] + '</small></button>' );
				b.onclick = function () { poner( { id: m[ 0 ], nombre: m[ 1 ] + ( m[ 1 ].indexOf( coma( m[ 2 ] ) ) < 0 ? ' (' + coma( m[ 2 ] ) + ' L)' : '' ), litros: m[ 2 ], tipo: m[ 3 ] } ); };
				lista.appendChild( b );
			} );
			if ( p.length && ! hay.length ) { lista.innerHTML = '<p>No tengo ese modelo. Dime los litros aquí abajo y sirve igual.</p>'; c.querySelector( 'details' ).open = true; }
		}
		if ( modelos ) { buscar(); } else {
			fetch( D.modelos ).then( function ( r ) { return r.json(); } ).then( function ( j ) { modelos = j; buscar(); } ).catch( function () { c.querySelector( 'details' ).open = true; } );
		}
		q.oninput = buscar;
		Object.keys( TIPOS ).forEach( function ( t ) {
			var b = el( '<button type="button" aria-pressed="' + ( t === tipo ) + '">' + TIPOS[ t ].charAt( 0 ).toUpperCase() + TIPOS[ t ].slice( 1 ) + '</button>' );
			b.onclick = function () { tipo = t; [].forEach.call( tipos.children, function ( x ) { x.setAttribute( 'aria-pressed', x === b ); } ); };
			tipos.appendChild( b );
		} );
		function litros() { c.querySelector( 'label[for=rafk-l] b' ).textContent = coma( l.value ) + ' L'; }
		l.oninput = litros; litros();
		c.querySelector( 'details .rafk-b' ).onclick = function () { poner( { id: 'otra-' + tipo + '-' + ( +l.value ), nombre: 'Freidora de ' + coma( +l.value ) + ' L, ' + TIPOS[ tipo ], litros: +l.value, tipo: tipo } ); };
		var o = c.querySelector( '.rafk-olvidar' );
		if ( o ) { o.onclick = function () { mia = null; guardar( CLAVE, null ); d.close(); pintar(); }; }
	}

	/* ---------- temporizadores ---------- */
	var relojes = [], tic = null, audio = null;
	var pildora = el( '<button type="button" class="rafk-pildora" hidden></button>' );
	document.body.appendChild( pildora );
	pildora.onclick = function () { cocinar(); };
	function reloj( s ) { s = Math.max( 0, Math.ceil( s ) ); return Math.floor( s / 60 ) + ':' + ( '0' + s % 60 ).slice( -2 ); }
	function quedan( t ) { return t.pausa !== null ? t.pausa : ( t.fin - Date.now() ) / 1000; }
	function sonar() {
		if ( navigator.vibrate ) { navigator.vibrate( [ 400, 200, 400, 200, 400 ] ); }
		if ( ! audio ) { return; }
		for ( var i = 0; i < 6; i++ ) {
			var o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime + i * 0.45;
			o.frequency.value = i % 2 ? 660 : 880; g.gain.setValueAtTime( 0.35, t ); g.gain.exponentialRampToValueAtTime( 0.001, t + 0.35 );
			o.connect( g ); g.connect( audio.destination ); o.start( t ); o.stop( t + 0.36 );
		}
	}
	function ponerReloj( min, nombre ) {
		try { audio = audio || new ( window.AudioContext || window.webkitAudioContext )(); audio.resume(); } catch ( e ) {}
		relojes.push( { fin: Date.now() + min * 60000, pausa: null, nombre: nombre, sono: false } );
		if ( ! tic ) { tic = setInterval( latido, 500 ); }
		pintarRelojes();
	}
	function latido() {
		relojes.forEach( function ( t ) {
			var q = quedan( t );
			if ( q <= 0 && t.pausa === null && ( ! t.sono || Date.now() - t.sono > 8000 ) ) { t.sono = Date.now(); sonar(); }
		} );
		if ( ! relojes.length ) { clearInterval( tic ); tic = null; }
		document.querySelectorAll( '.rafk-reloj' ).forEach( function ( n ) {
			var t = relojes[ +n.dataset.i ];
			if ( t ) { n.querySelector( 'b' ).textContent = quedan( t ) <= 0 ? '¡Ya!' : reloj( quedan( t ) ); n.classList.toggle( 'rafk-ya', quedan( t ) <= 0 ); }
		} );
		pintarPildora();
	}
	function pintarPildora() {
		var t = relojes.slice().sort( function ( a, b ) { return quedan( a ) - quedan( b ); } )[ 0 ];
		pildora.hidden = ! t || !! cocina;
		if ( t ) { pildora.textContent = '⏱ ' + ( quedan( t ) <= 0 ? '¡Ya! ' + t.nombre : reloj( quedan( t ) ) ); pildora.classList.toggle( 'rafk-ya', quedan( t ) <= 0 ); }
	}
	function pintarRelojes() {
		var b = cocina && cocina.querySelector( '.rafk-relojes' );
		if ( b ) {
			b.textContent = '';
			relojes.forEach( function ( t, i ) {
				var n = el( '<div class="rafk-reloj" data-i="' + i + '"><span>' + esc( t.nombre ) + '</span><b></b><button type="button" class="rafk-p" aria-label="Pausar o seguir">' + ( t.pausa === null ? '❚❚' : '►' ) + '</button><button type="button" class="rafk-mas">+1</button><button type="button" class="rafk-q" aria-label="Quitar temporizador">×</button></div>' );
				n.querySelector( '.rafk-p' ).onclick = function () { if ( t.pausa === null ) { t.pausa = Math.max( 0, quedan( t ) ); } else { t.fin = Date.now() + t.pausa * 1000; t.pausa = null; } pintarRelojes(); };
				n.querySelector( '.rafk-mas' ).onclick = function () { if ( t.pausa !== null ) { t.pausa += 60; } else { t.fin = Math.max( t.fin, Date.now() ) + 60000; } t.sono = false; latido(); };
				n.querySelector( '.rafk-q' ).onclick = function () { relojes.splice( relojes.indexOf( t ), 1 ); pintarRelojes(); };
				b.appendChild( n );
			} );
		}
		latido();
	}
	/** Tiempos que salen en el texto de un paso: el botón pone el más corto del intervalo. */
	function tiempos( p ) {
		// Fuera los tiempos de horno de casa que se citan: «(conversión de los 4 + 2 minutos de horno de la fuente)».
		var t = p.parrafos.join( ' ' ).replace( /conversión de(sde)? [^.)]*/gi, '' ), re = /(\d+)(?:\s*(?:-|–|a|o|y)\s*(\d+))?\s*(minutos?|min\b|horas?|h\b)/gi, m, l = [];
		while ( ( m = re.exec( t ) ) && l.length < 4 ) {
			var h = /^h/i.test( m[ 3 ] ) ? 60 : 1, n = m[ 1 ] * h, x = m[ 2 ] ? m[ 2 ] * h : 0;
			// «de 10 en 10 minutos» y tiempos muy largos (marinados) no son para un temporizador de cocina.
			if ( n < 1 || n > 180 || /^(\s+a\s+\d+\s*[º°]\s*C?)?\s+(de|en (el|un)) horno/i.test( t.slice( re.lastIndex ) ) || / en $/.test( t.slice( Math.max( 0, m.index - 4 ), m.index ) ) || l.some( function ( y ) { return y.n === n; } ) ) { continue; }
			l.push( { n: n, x: x } );
		}
		return l;
	}

	/* ---------- modo cocina ---------- */
	var cocina = null, donde = 0, bloqueo = null, hechos = {};
	function despierta() {
		if ( navigator.wakeLock && cocina && document.visibilityState === 'visible' ) {
			navigator.wakeLock.request( 'screen' ).then( function ( w ) {
				if ( ! cocina ) { w.release(); return; }
				bloqueo = w; cocina.querySelector( '.rafk-luz' ).hidden = false;
			} ).catch( function () {} );
		}
	}
	document.addEventListener( 'visibilitychange', despierta );
	function cocinar() {
		if ( cocina ) { return; }
		cocina = ventana( R.titulo, 'rafk-cocina' );
		cocina.querySelector( '.rafk-dlg-cab' ).appendChild( cocina.querySelector( '.rafk-x' ) );
		cocina.appendChild( el( '<div class="rafk-relojes"></div>' ) );
		cocina.appendChild( el( '<div class="rafk-nav"><button type="button" class="rafk-ant">Atrás</button><span class="rafk-cuenta"></span><button type="button" class="rafk-sig">Siguiente</button></div>' ) );
		cocina.querySelector( '.rafk-dlg-cab strong' ).insertAdjacentHTML( 'afterend', '<span class="rafk-luz" hidden>Pantalla encendida</span>' );
		cocina.querySelector( '.rafk-ant' ).onclick = function () { ir( donde - 1 ); };
		cocina.querySelector( '.rafk-sig' ).onclick = function () { if ( donde > pasos.length ) { cocina.close(); irVoto(); } else { ir( donde + 1 ); } };
		cocina.addEventListener( 'keydown', function ( e ) { if ( /INPUT/.test( e.target.tagName ) ) { return; } if ( e.key === 'ArrowRight' ) { ir( donde + 1 ); } if ( e.key === 'ArrowLeft' ) { ir( donde - 1 ); } } );
		var x0 = null, y0 = 0;
		cocina.addEventListener( 'touchstart', function ( e ) { x0 = e.touches[ 0 ].clientX; y0 = e.touches[ 0 ].clientY; }, { passive: true } );
		cocina.addEventListener( 'touchend', function ( e ) {
			var dx = e.changedTouches[ 0 ].clientX - x0, dy = e.changedTouches[ 0 ].clientY - y0;
			if ( x0 !== null && Math.abs( dx ) > 70 && Math.abs( dy ) < 50 ) { ir( donde + ( dx < 0 ? 1 : -1 ) ); }
			x0 = null;
		}, { passive: true } );
		cocina.addEventListener( 'close', function () {
			cocina = null; document.documentElement.classList.remove( 'rafk-quieto' );
			if ( bloqueo ) { bloqueo.release(); bloqueo = null; }
			pintarPildora();
		} );
		document.documentElement.classList.add( 'rafk-quieto' );
		despierta(); ir( donde > pasos.length ? 0 : donde ); pintarRelojes();
	}
	function ir( n ) {
		if ( n < 0 || n > pasos.length + 1 ) { return; }
		donde = n;
		var c = cocina.querySelector( '.rafk-dlg-c' ), p = pasos[ n - 1 ];
		c.textContent = '';
		if ( n === 0 ) {
			c.appendChild( el( '<h2>Ten esto a mano</h2>' ) );
			if ( R.raciones ) { c.appendChild( contador() ); }
			if ( mia ) { c.appendChild( el( '<p class="rafk-pista">' + tandas() + '</p>' ) ); }
			var ul = el( '<ul class="rafk-ing"></ul>' );
			ingredientes.forEach( function ( i, k ) {
				var li = el( '<li><label><input type="checkbox"><span></span></label></li>' ), ch = li.querySelector( 'input' );
				li.querySelector( 'span' ).textContent = escalar( i.t, factor() );
				ch.checked = !! hechos[ k ]; ch.onchange = function () { hechos[ k ] = ch.checked; };
				ul.appendChild( li );
			} );
			c.appendChild( ul );
		} else if ( p ) {
			if ( p.foto ) { c.appendChild( el( '<img src="' + esc( p.foto ) + '" alt="">' ) ); }
			c.appendChild( el( '<h2>' + esc( p.titulo ) + '</h2>' ) );
			p.parrafos.forEach( function ( t ) { c.appendChild( el( '<p>' + esc( t ) + '</p>' ) ); } );
			if ( factor() !== 1 && /\d\s*(g|gr|kg|ml|l)\b|cucharad|vasos?\b|tazas?\b/i.test( p.parrafos.join( ' ' ) ) ) { c.appendChild( el( '<p class="rafk-pista">Las cantidades de este paso son las de la receta original para ' + R.raciones + ' ' + esc( R.unidad ) + '.</p>' ) ); }
			var ts = tiempos( p ), v = votados();
			if ( ts.length ) {
				var g = el( '<div class="rafk-poner"></div>' );
				ts.forEach( function ( t ) {
					var b = el( '<button type="button">⏱ ' + t.n + ' min' + ( t.x ? '<small>de ' + t.n + ' a ' + t.x + '</small>' : '' ) + '</button>' );
					b.onclick = function () { ponerReloj( t.n, p.titulo ); };
					g.appendChild( b );
				} );
				c.appendChild( g );
			}
			// La pista de «tu freidora» solo en el paso que lleva el tiempo principal de cocción.
			if ( mia && R.min && ts.some( function ( t ) { return t.n === R.min; } ) ) {
				c.appendChild( el( '<p class="rafk-pista"><b>En tu ' + esc( mia.nombre ) + ':</b> ' + ( v ? 'lo habitual son ' + v.m + ' min, según ' + v.n + ' votos.' : 'empieza a mirar en el minuto ' + mirar() + '.' ) + '</p>' ) );
			}
		} else {
			c.appendChild( el( '<h2>¡A la mesa!</h2>' ) );
			c.appendChild( el( '<p>¿Me dices cuántos minutos tardó en tu freidora? Le sirve a quien tenga la misma que tú.</p>' ) );
		}
		cocina.querySelector( '.rafk-cuenta' ).textContent = n === 0 ? 'Ingredientes' : p ? 'Paso ' + n + ' de ' + pasos.length : 'Listo';
		cocina.querySelector( '.rafk-ant' ).disabled = n === 0;
		cocina.querySelector( '.rafk-sig' ).textContent = n === 0 ? 'Empezar' : p ? ( n === pasos.length ? 'Terminar' : 'Siguiente' ) : 'Decir mis minutos';
		c.scrollTop = 0; pintarRaciones();
	}

	/* ---------- minutos reales ---------- */
	var voto = el( '<section class="rafk-caja rafk-voto" id="minutos-reales" aria-label="Minutos reales"></section>' ), kVoto = 'raf_voto_' + D.receta;
	function irVoto() { voto.scrollIntoView( { block: 'center' } ); }
	function pintarVoto( aviso ) {
		var ya = leer( kVoto ), v = votados(), n = ya || R.min || 15;
		var h = '<strong>¿Cuántos minutos tardó en la tuya?</strong>';
		if ( v ) { h += '<p><b>' + v.m + ' min</b> es lo habitual ' + v.de + ' (' + v.n + ' votos).</p>'; }
		if ( ya ) {
			voto.innerHTML = h + '<p>Anotado: ' + ya + ' min en tu freidora. ¡Gracias!</p>';
			return;
		}
		if ( ! mia ) {
			voto.innerHTML = h + '<p>Primero dime qué freidora tienes.</p><div class="rafk-bots"><button type="button" class="rafk-b rafk-b2">Elegir mi freidora</button></div>';
			voto.querySelector( 'button' ).onclick = elegir;
			return;
		}
		voto.innerHTML = h + '<p>En tu ' + esc( mia.nombre ) + ', solo el tiempo de freidora.</p><div class="rafk-votar"><button type="button" aria-label="Un minuto menos">−</button><input type="number" inputmode="numeric" min="1" max="240" value="' + n + '" aria-label="Minutos"><button type="button" aria-label="Un minuto más">+</button><button type="button" class="rafk-b">Enviar</button></div><p class="rafk-pie" role="status">' + ( aviso || 'Voto anónimo: solo guardamos el modelo y los minutos.' ) + '</p>';
		var i = voto.querySelector( 'input' ), b = voto.querySelectorAll( 'button' );
		b[ 0 ].onclick = function () { i.value = Math.max( 1, i.value - 1 ); };
		b[ 1 ].onclick = function () { i.value = Math.min( 240, +i.value + 1 ); };
		b[ 2 ].onclick = function () {
			var m = Math.round( +i.value );
			if ( ! ( m >= 1 && m <= 240 ) ) { i.focus(); return; }
			b[ 2 ].disabled = true;
			fetch( D.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify( { receta: D.receta, minutos: m, freidora: mia.id, litros: mia.litros, tipo: mia.tipo } ) } )
				.then( function ( r ) { if ( ! r.ok ) { throw r; } return r.json(); } )
				.then( function ( j ) { D.votos = j.votos; guardar( kVoto, m ); pintar(); } )
				.catch( function () { pintarVoto( 'No se ha podido guardar. Prueba otra vez en un rato.' ); } );
		};
	}

	/* ---------- colocar ---------- */
	function pintar() { pintarRaciones(); pintarCaja(); pintarVoto(); if ( cocina && donde === 0 ) { ir( 0 ); } }
	var heroe = art.querySelector( '.raf-hero-modern' ), pasosSec = pasosDom[ 0 ].closest( 'section' ) || pasosDom[ 0 ].parentNode;
	if ( heroe ) { heroe.insertAdjacentElement( 'afterend', caja ); } else { art.insertBefore( caja, art.firstChild ); }
	var titulo = pasosSec.querySelector( 'h2' ), bot = el( '<div class="rafk-bots rafk-centro"><button type="button" class="rafk-b">Cocinar paso a paso</button></div>' );
	bot.firstChild.onclick = cocinar;
	if ( titulo ) { titulo.insertAdjacentElement( 'afterend', bot ); }
	pasosSec.insertAdjacentElement( 'afterend', voto );
	pintar();
	art.dispatchEvent( new CustomEvent( 'rafk-lista', { bubbles: true, detail: { R: R, escalar: escalar, tiempos: tiempos, pasos: pasos } } ) ); // Para las pruebas.
}() );
