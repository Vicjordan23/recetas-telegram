/* RAF Votos: nota de los lectores. */
( function () {
	'use strict';
	var caja = document.getElementById( 'rafvot' );
	if ( ! caja ) { return; }
	var grupo = caja.querySelector( '.rafvot-estrellas' ), botones = [].slice.call( grupo.querySelectorAll( 'button' ) );
	var nota = caja.querySelector( '.rafvot-nota' ), clave = 'raf_nota_' + caja.dataset.receta, media = nota.textContent;
	var marcar = function ( v ) {
		grupo.classList.add( 'hecho' );
		botones.forEach( function ( b ) { b.classList.toggle( 'puesta', +b.dataset.v <= v ); b.disabled = true; } );
		nota.textContent = 'Le diste ' + v + ( v === 1 ? ' estrella.' : ' estrellas.' ) + ( media ? ' Nota: ' + media + '.' : ' ¡Gracias!' );
	};
	var suya = 0;
	try { suya = +localStorage.getItem( clave ); } catch ( e ) {}
	if ( suya ) { marcar( suya ); }
	grupo.addEventListener( 'click', function ( ev ) {
		var b = ev.target.closest( 'button' );
		if ( ! b || b.disabled ) { return; }
		var v = +b.dataset.v;
		botones.forEach( function ( x ) { x.disabled = true; } );
		fetch( caja.dataset.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify( { receta: +caja.dataset.receta, estrellas: v } ) } )
			.then( function ( r ) { if ( ! r.ok ) { throw r.status; } return r.json(); } )
			.then( function ( d ) {
				media = d.texto;
				try { localStorage.setItem( clave, v ); } catch ( e ) {}
				marcar( v );
			} )
			.catch( function () {
				botones.forEach( function ( x ) { x.disabled = false; } );
				nota.textContent = 'No se ha podido guardar. Prueba otra vez en un momento.';
			} );
	} );
}() );
