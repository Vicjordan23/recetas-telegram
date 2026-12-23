/* RAF Comparador: dos o tres freidoras, una al lado de otra. */
( function () {
	'use strict';
	var caja = document.getElementById( 'rafcmp' ), nodo = document.getElementById( 'rafcmp-datos' );
	if ( ! caja || ! nodo ) { return; }
	var D = JSON.parse( nodo.textContent ), res = caja.querySelector( '.rafcmp-res' ), campos = [].slice.call( caja.querySelectorAll( 'select' ) ), M = {};
	D.modelos.forEach( function ( m ) { M[ m.s ] = m; } );
	var TIPOS = { una: 'Una cesta', doble: 'Dos cajones', flex: 'Cesta con divisor', horno: 'Horno de sobremesa' };

	function esc( s ) { return String( s ).replace( /[&<>"']/g, function ( c ) { return '&#' + c.charCodeAt( 0 ) + ';'; } ); }
	function n( x ) { return String( Math.round( x * 10 ) / 10 ).replace( '.', ',' ); }
	var FILAS = [
		[ 'Capacidad', function ( m ) { return m.l ? n( m.l ) + ' L' : null; } ],
		[ 'Formato', function ( m ) { return TIPOS[ m.t ]; } ],
		[ 'Potencia', function ( m ) { return m.w ? m.w.toLocaleString( 'es-ES', { useGrouping: 'always' } ) + ' W' : null; } ],
		[ 'Temperatura', function ( m ) { return m.g; } ],
		[ 'Programas', function ( m ) { return m.p; } ],
		[ 'Medidas', function ( m ) { return Array.isArray( m.m ) ? n( m.m[ 0 ] ) + ' cm de fondo, ' + n( m.m[ 1 ] ) + ' de ancho y ' + n( m.m[ 2 ] ) + ' de alto' : m.m; } ],
		[ 'Peso', function ( m ) { return m.k ? n( m.k ) + ' kg' : null; } ],
		[ 'Lavavajillas', function ( m ) { return m.v; } ],
		[ 'Ventana', function ( m ) { return m.c; } ],
		[ 'Doble resistencia', function ( m ) { return m.d; } ]
	];

	/** Lo que cambia de verdad entre dos modelos, solo con cifras que dan las dos fichas. */
	function diferencias( a, b ) {
		var f = [];
		function mas( x, y, minimo, frase ) {
			if ( ! x || ! y || Math.abs( x - y ) < minimo ) { return; }
			f.push( x > y ? frase( a, b, x - y ) : frase( b, a, y - x ) );
		}
		mas( a.l, b.l, 0.3, function ( g, p, d ) { return '<b>' + esc( g.n ) + '</b> tiene ' + n( d ) + ' L más.'; } );
		if ( a.t !== b.t ) { f.push( '<b>' + esc( a.n ) + '</b>: ' + TIPOS[ a.t ].toLowerCase() + '. <b>' + esc( b.n ) + '</b>: ' + TIPOS[ b.t ].toLowerCase() + '.' ); }
		if ( Array.isArray( a.m ) && Array.isArray( b.m ) ) {
			mas( a.m[ 1 ], b.m[ 1 ], 1, function ( g, p, d ) { return '<b>' + esc( p.n ) + '</b> ocupa ' + n( d ) + ' cm menos de ancho en la encimera.'; } );
			mas( a.m[ 2 ], b.m[ 2 ], 3, function ( g, p, d ) { return '<b>' + esc( g.n ) + '</b> es ' + n( d ) + ' cm más alta: mira si cabe bajo el mueble.'; } );
		}
		mas( a.w, b.w, 150, function ( g, p, d ) { return '<b>' + esc( g.n ) + '</b> tiene ' + d + ' W más de potencia.'; } );
		mas( a.k, b.k, 1, function ( g, p, d ) { return '<b>' + esc( p.n ) + '</b> pesa ' + n( d ) + ' kg menos.'; } );
		return f;
	}

	function pintar() {
		var vistos = {}, ms = campos.map( function ( c ) { return M[ c.value ]; } ).filter( function ( m ) {
			if ( ! m || vistos[ m.s ] ) { return false; }
			return ( vistos[ m.s ] = true );
		} );
		if ( ms.length < 2 ) {
			res.innerHTML = '<p>' + ( ms.length ? 'Elige otra freidora distinta para compararla con la <b>' + esc( ms[ 0 ].n ) + '</b>.' : 'Elige dos freidoras para compararlas.' ) + '</p>';
			return;
		}
		var h = '', dif = ms.length === 2 ? diferencias( ms[ 0 ], ms[ 1 ] ) : [];
		if ( dif.length ) { h += '<div class="rafcmp-dif"><h2>En qué se diferencian</h2><ul><li>' + dif.join( '</li><li>' ) + '</li></ul></div>'; }
		h += '<table style="--n:' + ms.length + '"><thead><tr><th scope="col">Dato</th>' + ms.map( function ( m ) { return '<th scope="col">' + esc( m.n ) + '</th>'; } ).join( '' ) + '</tr></thead><tbody>';
		FILAS.forEach( function ( f ) {
			var v = ms.map( f[ 1 ] );
			if ( v.every( function ( x ) { return ! x; } ) ) { return; }
			var distinto = v.every( Boolean ) && v.some( function ( x ) { return x !== v[ 0 ]; } );
			h += '<tr' + ( distinto ? ' class="distinto"' : '' ) + '><th scope="row">' + f[ 0 ] + '</th>' + v.map( function ( x ) { return x ? '<td>' + esc( x ) + '</td>' : '<td class="falta">Sin confirmar</td>'; } ).join( '' ) + '</tr>';
		} );
		h += '</tbody><tfoot><tr><td></td>' + ms.map( function ( m ) {
			return '<td>' + ( m.a ? '<a class="rafcmp-amazon" href="https://www.amazon.es/dp/' + m.a + '?tag=' + D.etiqueta + '" target="_blank" rel="nofollow sponsored noopener" data-pos="comparador">Ver en Amazon</a>' : '' )
				+ '<a class="rafcmp-analisis" href="' + esc( D.web + m.s ) + '/">Leer el análisis</a></td>';
		} ).join( '' ) + '</tr></tfoot></table>';
		res.innerHTML = h;
	}

	function direccion() {
		var q = new URLSearchParams( location.search );
		campos.forEach( function ( c ) { if ( c.value ) { q.set( c.dataset.letra, c.value ); } else { q.delete( c.dataset.letra ); } } );
		history.replaceState( null, '', location.pathname + ( q.toString() ? '?' + q : '' ) + location.hash );
	}

	var q = new URLSearchParams( location.search ), pedido = campos.some( function ( c ) { return M[ q.get( c.dataset.letra ) ]; } );
	campos.forEach( function ( c, i ) {
		var s = pedido ? q.get( c.dataset.letra ) : D.primera[ i ];
		c.value = M[ s ] ? s : '';
		c.addEventListener( 'change', function () { pintar(); direccion(); } );
	} );
	pintar();
}() );
