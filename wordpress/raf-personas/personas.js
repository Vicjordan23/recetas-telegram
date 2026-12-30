( function () {
	document.addEventListener( 'click', function ( e ) {
		var b = e.target.closest( '[data-rafpe]' );
		if ( ! b ) {
			return;
		}
		if ( 'imprimir' === b.dataset.rafpe ) {
			window.print();
			return;
		}
		var t = '🛒 Mi compra de la semana';
		document.querySelectorAll( '.rafpe-compra fieldset' ).forEach( function ( f ) {
			var faltan = [].filter.call( f.querySelectorAll( 'label' ), function ( l ) {
				return ! l.querySelector( 'input' ).checked;
			} );
			if ( faltan.length ) {
				t += '\n\n*' + f.querySelector( 'legend' ).textContent + '*';
				faltan.forEach( function ( l ) {
					t += '\n- ' + l.textContent.trim();
				} );
			}
		} );
		t += '\n\nEl menú: ' + location.origin + location.pathname;
		window.open( 'https://wa.me/?text=' + encodeURIComponent( t ), '_blank', 'noopener' );
	} );
}() );
