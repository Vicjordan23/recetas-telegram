( function () {
	var caja = document.querySelector( '.rafsu' );
	if ( ! caja ) {
		return;
	}
	var lista = caja.querySelector( '.rafsu-lista ul' ), barra = caja.querySelector( '.rafsu-barra' ), platos = [], compra = {};

	function pintar() {
		platos = [];
		compra = {};
		caja.querySelectorAll( '.rafsu-quiero input:checked' ).forEach( function ( i ) {
			platos.push( i.value );
			i.closest( '.rafsu-plato' ).querySelectorAll( 'li' ).forEach( function ( l ) {
				( compra[ l.dataset.p ] = compra[ l.dataset.p ] || [] ).push( l.dataset.c );
			} );
		} );
		lista.textContent = '';
		Object.keys( compra ).forEach( function ( p ) {
			var li = document.createElement( 'li' ), b = document.createElement( 'strong' ), s = document.createElement( 'span' );
			b.textContent = p;
			s.textContent = ' ' + compra[ p ].join( ' + ' );
			li.append( b, s );
			lista.append( li );
		} );
		caja.querySelector( '.rafsu-vacia' ).hidden = platos.length > 0;
		caja.querySelector( '.rafsu-botones' ).hidden = barra.hidden = ! platos.length;
		barra.textContent = '🛒 Mi compra: ' + platos.length + ( 1 === platos.length ? ' plato' : ' platos' );
	}
	caja.addEventListener( 'change', pintar );
	caja.addEventListener( 'click', function ( e ) {
		var b = e.target.closest( '[data-rafsu]' );
		if ( ! b ) {
			return;
		}
		if ( 'vaciar' === b.dataset.rafsu ) {
			caja.querySelectorAll( '.rafsu-quiero input' ).forEach( function ( i ) {
				i.checked = false;
			} );
			pintar();
			return;
		}
		var t = '🛒 *Mi compra en ' + caja.dataset.tienda + '*';
		Object.keys( compra ).forEach( function ( p ) {
			t += '\n- ' + p + ': ' + compra[ p ].join( ' + ' );
		} );
		t += '\n\n*Para hacer*\n- ' + platos.join( '\n- ' ) + '\n\nLas recetas: ' + location.origin + location.pathname;
		window.open( 'https://wa.me/?text=' + encodeURIComponent( t ), '_blank', 'noopener' );
	} );
	pintar(); // El navegador puede recordar las casillas al volver atrás.
}() );
