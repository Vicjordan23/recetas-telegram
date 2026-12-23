/* RAF Menú: «todo listo a la vez» y «¿qué cocino con lo que tengo?». */
( function () {
	'use strict';
	var cajas = document.querySelectorAll( '[data-rafn]' );
	if ( ! cajas.length ) { return; }
	var CARNE = 1, PAN = 3, PESCADO = 4, POSTRE = 5, APERITIVO = 0;

	function el( html ) { var t = document.createElement( 'template' ); t.innerHTML = html.trim(); return t.content.firstElementChild; }
	function esc( s ) { return String( s ).replace( /[&<>"']/g, function ( c ) { return '&#' + c.charCodeAt( 0 ) + ';'; } ); }
	function llano( s ) { return s.normalize( 'NFD' ).replace( /[\u0300-\u036f]/g, '' ).toLowerCase(); }
	function leer( k ) { try { return JSON.parse( localStorage.getItem( k ) ); } catch ( e ) { return null; } }
	function guardar( k, v ) { try { localStorage.setItem( k, JSON.stringify( v ) ); } catch ( e ) {} }
	function receta( r ) { return { n: r[ 0 ], u: r[ 1 ], f: r[ 2 ], c: r[ 3 ], min: r[ 4 ], max: r[ 5 ], prep: r[ 6 ], t: r[ 7 ], ing: r[ 8 ], antes: r[ 9 ], b: llano( r[ 0 ] ) }; }
	function tiempo( r ) { return ( r.min === r.max ? r.min : r.min + '-' + r.max ) + ' min' + ( r.t ? ' a ' + r.t + ' °C' : '' ); }

	/* ---------- todo listo a la vez ---------- */
	function vez( caja, recetas ) {
		var puestas = [], mia = leer( 'raf_mi_freidora' ), dos = !! mia && ( mia.tipo === 'doble' || mia.tipo === 'flex' ), aviso = null, h = new Date().getHours();
		caja.innerHTML = '<label class="rafn-lab" for="rafn-q">1. Elige 2 o 3 platos</label><div class="rafn-puestas"></div><input id="rafn-q" type="search" autocomplete="off" placeholder="Busca: patatas, pollo, salmón…"><div class="rafn-lista" aria-live="polite"></div>'
			+ '<div class="rafn-dos"><div><label class="rafn-lab" for="rafn-h">2. ¿A qué hora coméis?</label><input id="rafn-h" type="time" value="' + ( h >= 15 && h < 22 ? '21:00' : '14:00' ) + '"></div>'
			+ '<div><span class="rafn-lab" id="rafn-z">3. Tu freidora</span><div class="rafn-zonas" role="group" aria-labelledby="rafn-z"><button type="button">Una cesta</button><button type="button">Dos zonas</button></div></div></div><div class="rafn-plan" aria-live="polite"></div>';
		var q = caja.querySelector( '#rafn-q' ), lista = caja.querySelector( '.rafn-lista' ), hora = caja.querySelector( '#rafn-h' ), plan = caja.querySelector( '.rafn-plan' ), z = caja.querySelectorAll( '.rafn-zonas button' );
		function zonas() { z[ 0 ].setAttribute( 'aria-pressed', ! dos ); z[ 1 ].setAttribute( 'aria-pressed', dos ); }
		z[ 0 ].onclick = function () { dos = false; zonas(); calcular(); };
		z[ 1 ].onclick = function () { dos = true; zonas(); calcular(); };
		hora.onchange = calcular;
		q.oninput = function () {
			var p = llano( q.value ).split( /\s+/ ).filter( Boolean );
			lista.textContent = '';
			if ( ! p.length ) { return; }
			var hay = recetas.filter( function ( r ) { return puestas.indexOf( r ) < 0 && p.every( function ( x ) { return r.b.indexOf( x ) >= 0; } ); } );
			hay.slice( 0, 8 ).forEach( function ( r ) {
				var b = el( '<button type="button"><span>' + esc( r.n ) + '</span><small>' + tiempo( r ) + '</small></button>' );
				b.onclick = function () { puestas.push( r ); q.value = ''; lista.textContent = ''; pintar(); };
				lista.appendChild( b );
			} );
			if ( ! hay.length ) { lista.appendChild( el( '<p>No hay ninguna receta con ese nombre.</p>' ) ); }
		};
		function pintar() {
			var c = caja.querySelector( '.rafn-puestas' );
			c.textContent = '';
			puestas.forEach( function ( r ) {
				var b = el( '<div class="rafn-puesta"><span>' + esc( r.n ) + '<small>' + tiempo( r ) + '</small></span><button type="button" aria-label="Quitar ' + esc( r.n ) + '">×</button></div>' );
				b.querySelector( 'button' ).onclick = function () { puestas.splice( puestas.indexOf( r ), 1 ); pintar(); };
				c.appendChild( b );
			} );
			q.hidden = puestas.length >= 3;
			calcular();
		}
		function reloj( m ) { m = ( ( Math.round( m ) % 1440 ) + 1440 ) % 1440; return Math.floor( m / 60 ) + ':' + ( '0' + m % 60 ).slice( -2 ); }
		function calcular() {
			if ( aviso ) { aviso(); aviso = null; }
			plan.textContent = '';
			if ( puestas.length < 2 || ! hora.value ) { if ( puestas.length === 1 ) { plan.innerHTML = '<p class="rafn-nota">Añade otro plato y te hago el plan.</p>'; } return; }
			var mesa = hora.value.split( ':' )[ 0 ] * 60 + +hora.value.split( ':' )[ 1 ], ev = [], notas = [];
			var postres = puestas.filter( function ( r ) { return r.c === POSTRE; } ), platos = puestas.filter( function ( r ) { return r.c !== POSTRE; } );
			if ( ! platos.length ) { platos = postres; postres = []; }
			// Lo que se reblandece o se seca al esperar entra el último; la carne, primero, porque le viene bien reposar.
			var espera = function ( r ) { return r.c === CARNE ? 0 : r.c === PAN ? 1 : r.c === PESCADO ? 4 : r.c === APERITIVO ? 3 : 2; };
			var turnos = [];
			if ( dos ) {
				var orden = platos.slice().sort( function ( a, b ) { return b.max - a.max; } ), libre = [ mesa, mesa ];
				if ( orden.length === 3 ) { orden = [ orden[ 0 ] ].concat( orden.slice( 1 ).sort( function ( a, b ) { return espera( b ) - espera( a ); } ) ); }
				orden.forEach( function ( r ) {
					var i = libre[ 0 ] > libre[ 1 ] ? 0 : libre[ 1 ] > libre[ 0 ] ? 1 : turnos.length % 2;
					turnos.push( { r: r, fin: libre[ i ], ini: libre[ i ] - r.max, zona: i + 1 } );
					libre[ i ] -= r.max + 2;
				} );
			} else {
				var fin = mesa;
				platos.slice().sort( function ( a, b ) { return espera( b ) - espera( a ) || a.max - b.max; } ).forEach( function ( r ) {
					turnos.push( { r: r, fin: fin, ini: fin - r.max } ); fin -= r.max + 2;
				} );
			}
			postres.forEach( function ( r, i ) { turnos.push( { r: r, ini: mesa + i * 40, fin: mesa + i * 40 + r.max, zona: dos ? 1 : 0, postre: true } ); } );
			// Una sola persona prepara: cada preparación acaba antes de que empiece la siguiente.
			var tope = Infinity;
			turnos.slice().sort( function ( a, b ) { return b.ini - a.ini; } ).forEach( function ( t ) {
				var dura = t.r.prep || 10, hasta = Math.min( t.ini, tope );
				if ( t.postre ) { hasta = Math.min( hasta, Math.min.apply( null, turnos.map( function ( x ) { return x.ini; } ) ) ); }
				t.prep = hasta - dura; tope = t.prep;
				ev.push( { m: t.prep, o: 1, h: 'Prepara <a href="' + esc( t.r.u ) + '">' + esc( t.r.n ) + '</a>', d: ( t.r.prep ? '' : 'unos ' ) + dura + ' min' + ( t.postre ? ' y guárdalo hasta el postre' : '' ) } );
				ev.push( { m: t.ini, o: 3, h: 'Mete ' + esc( t.r.n ) + ( t.zona && ! t.postre ? ' en la zona ' + t.zona : '' ), d: tiempo( t.r ) + ( t.r.max > 12 ? '. Dale la vuelta o agita a mitad' : '' ) } );
				if ( t.fin !== mesa || t.postre ) { ev.push( { m: t.fin, o: 2, h: 'Saca ' + esc( t.r.n ), d: t.postre ? '' : 'Déjalo sin tapar del todo para que no se reblandezca' } ); }
			} );
			var primero = Math.min.apply( null, turnos.map( function ( t ) { return t.ini; } ) );
			ev.push( { m: primero - 3, o: 0, h: 'Precalienta la freidora', d: '3 min' } );
			var esperan = turnos.some( function ( t ) { return ! t.postre && mesa - t.fin > 8; } );
			ev.push( { m: mesa, o: 0, h: '¡A la mesa!', d: esperan ? 'Si lo primero se ha enfriado, 2 min más en la freidora mientras sirves' : '' , fin: true } );
			ev.sort( function ( a, b ) { return a.m - b.m || a.o - b.o; } );
			var grados = platos.map( function ( r ) { return r.t; } );
			if ( ! dos && Math.min.apply( null, grados ) && Math.max.apply( null, grados ) - Math.min.apply( null, grados ) <= 10 ) { notas.push( 'Van casi a los mismos grados: si te caben sin amontonar, pueden ir juntos y empiezas más tarde.' ); }
			if ( dos ) { notas.push( 'Con las dos zonas llenas suele tardar algo más: mira al final y dale 2 o 3 minutos si hace falta.' ); }
			var ya = new Date(), ahora = ya.getHours() * 60 + ya.getMinutes(), falta = ( ev[ 0 ].m - ahora + 1440 ) % 1440, hastaMesa = ( mesa - ahora + 1440 ) % 1440;
			var tarde = falta > hastaMesa;
			var ol = el( '<ol></ol>' );
			ev.forEach( function ( e ) { e.li = el( '<li' + ( e.fin ? ' class="rafn-mesa"' : '' ) + '><time>' + reloj( e.m ) + '</time><div><b>' + e.h + '</b>' + ( e.d ? '<span>' + esc( e.d ) + '</span>' : '' ) + '</div></li>' ); ol.appendChild( e.li ); } );
			plan.appendChild( el( '<h3>' + ( tarde ? 'Para comer a esa hora ya vas tarde' : 'Empieza a las ' + reloj( ev[ 0 ].m ) ) + '</h3>' ) );
			if ( tarde ) {
				var total = mesa - ev[ 0 ].m, b = el( '<button type="button" class="rafn-b">Si empiezo ahora, comemos a las ' + reloj( ahora + total + 1 ) + '</button>' );
				b.onclick = function () { var r = reloj( ahora + total + 1 ); hora.value = ( r.length < 5 ? '0' : '' ) + r; calcular(); };
				plan.appendChild( b );
			}
			plan.appendChild( ol );
			puestas.forEach( function ( r ) { if ( r.antes ) { notas.unshift( '<b>Ojo:</b> ' + esc( r.n ) + ' lleva un reposo largo antes (marinado, frío o levado) que no está en este horario. Míralo en <a href="' + esc( r.u ) + '">la receta</a>.' ); } } );
			notas.push( 'El plan usa el tiempo más largo de cada receta. Comprueba el centro antes de servir.' );
			notas.forEach( function ( n ) { plan.appendChild( el( '<p class="rafn-nota">' + n + '</p>' ) ); } );
			if ( ! tarde ) {
				var a = el( '<button type="button" class="rafn-b rafn-b2">Avísame en cada paso</button>' );
				a.onclick = function () { a.disabled = true; a.textContent = 'Te aviso con sonido. Deja esta página abierta.'; aviso = avisar( ev ); };
				plan.appendChild( a );
			}
		}
		function avisar( ev ) {
			var son = null, luz = null, dichos = {}, ini = new Date(), base = ini.getHours() * 60 + ini.getMinutes();
			try { son = new ( window.AudioContext || window.webkitAudioContext )(); } catch ( e ) {}
			function encender() { if ( navigator.wakeLock && document.visibilityState === 'visible' ) { navigator.wakeLock.request( 'screen' ).then( function ( w ) { luz = w; } ).catch( function () {} ); } }
			encender(); document.addEventListener( 'visibilitychange', encender );
			ev.forEach( function ( e, i ) { if ( ( e.m - base + 1440 ) % 1440 > 720 ) { dichos[ i ] = true; } } );
			var id = setInterval( function () {
				var d = new Date(), m = d.getHours() * 60 + d.getMinutes();
				ev.forEach( function ( e, i ) {
					if ( dichos[ i ] || ( m - e.m + 1440 ) % 1440 > 60 ) { return; }
					dichos[ i ] = true;
					ev.forEach( function ( x ) { x.li.classList.remove( 'rafn-toca' ); } );
					e.li.classList.add( 'rafn-toca' ); e.li.scrollIntoView( { block: 'center' } );
					if ( navigator.vibrate ) { navigator.vibrate( [ 400, 200, 400 ] ); }
					for ( var k = 0; son && k < 4; k++ ) {
						var o = son.createOscillator(), g = son.createGain(), t = son.currentTime + k * 0.45;
						o.frequency.value = k % 2 ? 660 : 880; g.gain.setValueAtTime( 0.35, t ); g.gain.exponentialRampToValueAtTime( 0.001, t + 0.35 );
						o.connect( g ); g.connect( son.destination ); o.start( t ); o.stop( t + 0.36 );
					}
				} );
			}, 1000 );
			return function () { clearInterval( id ); document.removeEventListener( 'visibilitychange', encender ); if ( luz ) { luz.release(); } if ( son ) { son.close(); } };
		}
		zonas();
		// Enlace directo con platos puestos: ?platos=slug,slug
		( new URLSearchParams( location.search ).get( 'platos' ) || '' ).split( ',' ).slice( 0, 3 ).forEach( function ( s ) {
			var r = s && recetas.filter( function ( x ) { return x.u === '/' + s + '/'; } )[ 0 ];
			if ( r ) { puestas.push( r ); }
		} );
		pintar();
	}

	/* ---------- qué cocino con lo que tengo ---------- */
	function cocino( caja, recetas, ing ) {
		var KEY = 'raf_mi_nevera', tengo = ( leer( KEY ) || [] ).filter( function ( k ) { return ing[ k ]; } ), rapido = false, ver = 12, grupos = {};
		Object.keys( ing ).forEach( function ( k ) { ( grupos[ ing[ k ][ 2 ] ] = grupos[ ing[ k ][ 2 ] ] || [] ).push( k ); } );
		caja.innerHTML = '<p class="rafn-lab">Toca lo que tienes en casa</p><div class="rafn-grupos"></div><p class="rafn-nota">Doy por hecho que tienes aceite, sal, ajo y especias.</p><div class="rafn-filtros"><label><input type="checkbox"> 20 minutos o menos de freidora</label><button type="button" class="rafn-borrar">Vaciar</button></div><button type="button" class="rafn-b rafn-ir" hidden></button><div class="rafn-res" aria-live="polite"></div>';
		var irA = caja.querySelector( '.rafn-ir' );
		irA.onclick = function () { res.scrollIntoView( { behavior: 'smooth' } ); };
		var g = caja.querySelector( '.rafn-grupos' ), res = caja.querySelector( '.rafn-res' );
		Object.keys( grupos ).forEach( function ( n, i ) {
			var d = el( '<details' + ( n === 'Carne' || n === 'Verdura' ? ' open' : '' ) + '><summary>' + esc( n ) + '</summary><div class="rafn-chips"></div></details>' );
			grupos[ n ].forEach( function ( k ) {
				var b = el( '<button type="button" data-k="' + k + '"><i aria-hidden="true">' + ing[ k ][ 1 ] + '</i> ' + esc( ing[ k ][ 0 ] ) + '</button>' );
				b.onclick = function () { var p = tengo.indexOf( k ); if ( p < 0 ) { tengo.push( k ); } else { tengo.splice( p, 1 ); } ver = 12; pintar(); };
				d.lastChild.appendChild( b );
			} );
			g.appendChild( d );
		} );
		caja.querySelector( '.rafn-filtros input' ).onchange = function () { rapido = this.checked; pintar(); };
		caja.querySelector( '.rafn-borrar' ).onclick = function () { tengo = []; pintar(); };
		function pintar() {
			guardar( KEY, tengo );
			g.querySelectorAll( 'button' ).forEach( function ( b ) { b.setAttribute( 'aria-pressed', tengo.indexOf( b.dataset.k ) >= 0 ); } );
			caja.querySelector( '.rafn-borrar' ).hidden = ! tengo.length;
			res.textContent = ''; irA.hidden = true;
			if ( ! tengo.length ) { return; }
			var l = recetas.map( function ( r ) {
				var si = r.ing.filter( function ( k ) { return tengo.indexOf( k ) >= 0; } ).length;
				return { r: r, si: si, no: r.ing.filter( function ( k ) { return tengo.indexOf( k ) < 0; } ) };
			} ).filter( function ( x ) { return x.si && x.no.length <= 3 && ( ! rapido || x.r.max <= 20 ); } );
			l.sort( function ( a, b ) { return a.no.length - b.no.length || b.si - a.si || a.r.max - b.r.max; } );
			var todo = l.filter( function ( x ) { return ! x.no.length; } ).length;
			res.appendChild( el( '<h3>' + ( todo ? ( todo === 1 ? 'Tienes todo para 1 receta' : 'Tienes todo para ' + todo + ' recetas' ) : l.length ? 'Casi: te falta muy poco para estas' : 'Con eso solo no me sale ninguna. Añade algo más.' ) + '</h3>' ) );
			irA.hidden = ! l.length; irA.textContent = todo ? 'Ver ' + todo + ( todo === 1 ? ' receta' : ' recetas' ) + ' que ya puedes hacer' : 'Ver recetas a las que les falta poco';
			var ul = el( '<ul class="rafn-tarjetas"></ul>' );
			l.slice( 0, ver ).forEach( function ( x ) {
				ul.appendChild( el( '<li><a href="' + esc( x.r.u ) + '">' + ( x.r.f ? '<img loading="lazy" width="300" height="200" src="' + esc( x.r.f ) + '" alt="">' : '' ) + '<strong>' + esc( x.r.n ) + '</strong><span>' + tiempo( x.r ) + '</span><em' + ( x.no.length ? '' : ' class="rafn-si"' ) + '>' + ( x.no.length ? 'Te falta: ' + esc( x.no.map( function ( k ) { return ing[ k ][ 0 ].toLowerCase(); } ).join( ', ' ) ) : 'Lo tienes todo' ) + '</em></a></li>' ) );
			} );
			res.appendChild( ul );
			if ( l.length > ver ) { var m = el( '<button type="button" class="rafn-b rafn-b2">Ver más recetas</button>' ); m.onclick = function () { ver += 12; pintar(); }; res.appendChild( m ); }
		}
		pintar();
	}

	fetch( cajas[ 0 ].dataset.api ).then( function ( r ) { if ( ! r.ok ) { throw r; } return r.json(); } ).then( function ( j ) {
		var recetas = j.recetas.map( receta );
		cajas.forEach( function ( c ) { if ( c.dataset.rafn === 'vez' ) { vez( c, recetas ); } else { cocino( c, recetas, j.ingredientes ); } } );
	} ).catch( function () { cajas.forEach( function ( c ) { c.textContent = 'No se han podido cargar las recetas. Prueba a recargar la página.'; } ); } );
}() );
