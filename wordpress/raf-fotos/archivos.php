<?php
/**
 * Herramientas > RAF Fotos: quita del servidor las copias ya guardadas. Cada archivo se cambia por un dibujo neutro con el
 * mismo nombre (así no se rompe ningún enlace) y el original se aparta en una carpeta cerrada hasta que se borre o se devuelva.
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFF_TANDA = 40; // Productos por petición, para no agotar el tiempo del servidor.

/** Carpeta de los originales apartados: nombre imposible de adivinar y cerrada a la web. */
function raff_carpeta() {
	$nombre = get_option( 'raff_carpeta' );
	if ( ! $nombre ) {
		$nombre = 'raf-fotos-' . strtolower( wp_generate_password( 20, false ) );
		update_option( 'raff_carpeta', $nombre, false );
	}
	$ruta = WP_CONTENT_DIR . '/' . $nombre;
	if ( ! is_dir( $ruta ) && wp_mkdir_p( $ruta ) ) {
		file_put_contents( $ruta . '/.htaccess', "Require all denied\n" );
		file_put_contents( $ruta . '/index.php', "<?php\n" );
	}
	return $ruta;
}

/** Todos los archivos de una foto: original, medidas y versiones webp o avif, también las de Converter for Media. */
function raff_archivos( $clave, $raiz ) {
	$salen  = array();
	$nombre = basename( $clave );
	foreach ( array( 'uploads', 'uploads-webpc/uploads' ) as $sub ) {
		$dir = $sub . '/' . dirname( $clave );
		if ( ! is_dir( $raiz . '/' . $dir ) ) {
			continue;
		}
		foreach ( scandir( $raiz . '/' . $dir ) as $a ) {
			if ( 0 === strpos( $a, $nombre ) && preg_match( '~^(?:-scaled)?(?:-\d+x\d+)?(?:\.bk)?\.(?:jpe?g|png|webp|avif)(?:\.(?:webp|avif))?$~i', substr( $a, strlen( $nombre ) ) ) ) {
				$salen[] = $dir . '/' . $a;
			}
		}
	}
	return $salen;
}

/** Aparta los originales de unas fotos y deja el dibujo en su sitio. Repetirlo no hace nada. Devuelve [cambiados, fallos]. */
function raff_apartar( $claves ) {
	$copia  = raff_carpeta();
	$dibujo = __DIR__ . '/neutra.jpg';
	$hechos = 0;
	$fallos = 0;
	foreach ( $claves as $clave ) {
		foreach ( raff_archivos( $clave, WP_CONTENT_DIR ) as $a ) {
			$origen  = WP_CONTENT_DIR . '/' . $a;
			$destino = $copia . '/' . $a;
			if ( file_exists( $destino ) || filesize( $origen ) === filesize( $dibujo ) && md5_file( $origen ) === md5_file( $dibujo ) ) {
				continue;
			}
			if ( ! wp_mkdir_p( dirname( $destino ) ) || ! rename( $origen, $destino ) ) {
				++$fallos;
				continue;
			}
			if ( copy( $dibujo, $origen ) ) {
				++$hechos;
			} else {
				rename( $destino, $origen );
				++$fallos;
			}
		}
	}
	return array( $hechos, $fallos );
}

/** Devuelve los originales a su sitio. */
function raff_devolver( $claves ) {
	$copia  = raff_carpeta();
	$hechos = 0;
	$fallos = 0;
	foreach ( $claves as $clave ) {
		foreach ( raff_archivos( $clave, $copia ) as $a ) {
			rename( $copia . '/' . $a, WP_CONTENT_DIR . '/' . $a ) ? ++$hechos : ++$fallos;
		}
	}
	return array( $hechos, $fallos );
}

/** Borra para siempre los originales apartados. */
function raff_borrar( $claves ) {
	$copia  = raff_carpeta();
	$hechos = 0;
	$fallos = 0;
	foreach ( $claves as $clave ) {
		foreach ( raff_archivos( $clave, $copia ) as $a ) {
			unlink( $copia . '/' . $a ) ? ++$hechos : ++$fallos;
		}
	}
	return array( $hechos, $fallos );
}

function raff_claves_archivo() {
	return array_values(
		array_filter(
			array_keys( raff_mapa() ),
			static function ( $k ) {
				return 0 !== strpos( $k, 'AMZ/' );
			}
		)
	);
}

add_action(
	'admin_menu',
	function () {
		add_management_page( 'RAF Fotos', 'RAF Fotos', 'manage_options', 'raf-fotos', 'raff_pantalla' );
	}
);

function raff_pantalla() {
	$claves   = raff_claves_archivo();
	$apartados = 0;
	$copia    = raff_carpeta();
	foreach ( $claves as $clave ) {
		$apartados += count( raff_archivos( $clave, $copia ) );
	}
	$botones = array(
		'apartar'  => array( 'Quitar las copias de la web', 'Cambia los archivos por un dibujo neutro y aparta los originales. Se puede deshacer.', '' ),
		'devolver' => array( 'Devolver los originales', 'Deja los archivos como estaban.', '' ),
		'borrar'   => array( 'Borrar los originales apartados', 'No se puede deshacer.', '¿Borrar para siempre los originales?' ),
	);
	echo '<div class="wrap"><h1>RAF Fotos</h1><p>' . count( $claves ) . ' fotos de producto en la lista. Originales apartados ahora mismo: <strong>' . (int) $apartados . '</strong> archivos.</p><p id="raff-aviso" role="status"></p>';
	foreach ( $botones as $que => $b ) {
		echo '<p><button class="button" data-raff="' . esc_attr( $que ) . '" data-pregunta="' . esc_attr( $b[2] ) . '">' . esc_html( $b[0] ) . '</button> ' . esc_html( $b[1] ) . '</p>';
	}
	echo '</div>';
	$datos = wp_json_encode(
		array(
			'url'   => admin_url( 'admin-ajax.php' ),
			'nonce' => wp_create_nonce( 'raff' ),
			'total' => count( $claves ),
			'tanda' => RAFF_TANDA,
		)
	);
	?>
	<script>
	( function () {
		var d = <?php echo $datos; // phpcs:ignore WordPress.Security.EscapeOutput ?>, aviso = document.getElementById( 'raff-aviso' ), botones = document.querySelectorAll( '[data-raff]' );
		botones.forEach( function ( b ) {
			b.addEventListener( 'click', async function () {
				if ( b.dataset.pregunta && ! confirm( b.dataset.pregunta ) ) { return; }
				botones.forEach( function ( x ) { x.disabled = true; } );
				var hechos = 0, fallos = 0;
				try {
					for ( var i = 0; i < d.total; i += d.tanda ) {
						aviso.textContent = 'Van ' + i + ' de ' + d.total + '. No cierres esta página.';
						var r = await fetch( d.url, { method: 'POST', credentials: 'same-origin', body: new URLSearchParams( { action: 'raff', _ajax_nonce: d.nonce, que: b.dataset.raff, desde: i, ultima: i + d.tanda >= d.total ? 1 : 0 } ) } );
						var j = await r.json();
						if ( ! j.success ) { throw new Error( j.data || r.status ); }
						hechos += j.data[0]; fallos += j.data[1];
					}
					aviso.textContent = 'Hecho: ' + hechos + ' archivos' + ( fallos ? ', ' + fallos + ' con error.' : '.' );
				} catch ( e ) {
					aviso.textContent = 'Se ha parado (' + e.message + '). Puedes volver a pulsar: sigue por donde iba.';
				}
				botones.forEach( function ( x ) { x.disabled = false; } );
			} );
		} );
	} )();
	</script>
	<?php
}

add_action(
	'wp_ajax_raff',
	function () {
		check_ajax_referer( 'raff' );
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_send_json_error( 'sin permiso', 403 );
		}
		$que       = sanitize_key( $_POST['que'] ?? '' );
		$funciones = array( 'apartar' => 'raff_apartar', 'devolver' => 'raff_devolver', 'borrar' => 'raff_borrar' );
		if ( ! isset( $funciones[ $que ] ) ) {
			wp_send_json_error( 'acción desconocida', 400 );
		}
		$res = $funciones[ $que ]( array_slice( raff_claves_archivo(), absint( $_POST['desde'] ?? 0 ), RAFF_TANDA ) );
		if ( ! empty( $_POST['ultima'] ) ) {
			raff_vaciar_cache();
		}
		wp_send_json_success( $res );
	}
);
