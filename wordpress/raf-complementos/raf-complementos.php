<?php
/**
 * Plugin Name: RAF Complementos (accesorios en las recetas)
 * Description: En las tarjetas «Lo que necesitas para esta receta» pone los accesorios que usa cada receta (termómetro, molde, papel, aceitera…) en vez de otra freidora. Va aparte de RAF Chollo: al desactivarlo vuelven las tarjetas de antes.
 * Version: 1.2.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFC_ETIQUETA = 'freidorasreceta-21';
const RAFC_TARJETAS = 4;
const RAFC_DATOS    = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';

/** Accesorios que se pueden enseñar: ASIN => [nombre, foto]. Los precios se leen cada día, no se escriben aquí. */
function rafc_catalogo() {
	return array(
		'B01LXI5HYH' => array( 'Termómetro de cocina con sonda, lectura en segundos', '31C4TH0CIHL' ),
		'B0B1M6LKGK' => array( 'Termómetro digital con sonda de alambre', '' ),
		'B000T5I364' => array( 'Termómetro digital de horno con sonda Lacor', '' ),
		'B0DYDG6KPH' => array( 'Molde de silicona reutilizable para freidora de 19-23 cm', '41WPRUwmqdL' ),
		'B01FGIMMWO' => array( '12 moldes individuales de acero inoxidable, 8 cm', '41i1nTztvSL' ),
		'B004NIH6T8' => array( '6 moldes de silicona para magdalenas Lékué, 7 cm', '21b-9ayMr8L' ),
		'B0G1N2HB36' => array( 'Manga pastelera con boquillas de acero', '51nRNLynQ2L' ),
		'B0D3VCV459' => array( 'Papel para freidora de aire, 100 unidades, 20-24 cm', '51f9MRtEYrL' ),
		'B0D25YFS8F' => array( 'Aceitera 2 en 1: pulveriza y vierte, 470 ml', '41QialnOKlL' ),
		'B0F8BDDSHD' => array( 'Pulverizador de aceite de vidrio, 100 ml', '' ),
		'B07MQ2CT98' => array( 'Pinzas de cocina con puntas de silicona', '41FOZT1YflL' ),
	);
}

/**
 * Recetas con los accesorios elegidos a mano (23/12/2026: solo lo que la receta usa de verdad), por slug.
 * «tras_lista»: las tarjetas bajan de encima de la receta a debajo del apartado «Lo que necesitas» del texto.
 */
function rafc_fijos() {
	return array(
		'cochinillo-en-freidora-de-aire'         => array( 'asins' => array( 'B01LXI5HYH', 'B07MQ2CT98', 'B0D25YFS8F' ) ),
		'zamburinas-en-freidora-de-aire'         => array( 'asins' => array( 'B07MQ2CT98' ), 'tras_lista' => true ),
		'almendras-tostadas-en-freidora-de-aire' => array( 'asins' => array( 'B0D3VCV459', 'B0D25YFS8F' ) ),
		// 24/12/2026, carnes: el papel solo sale donde la receta lo usa (paletilla).
		'entrecot-de-ternera-en-freidora-de-aire' => array( 'asins' => array( 'B01LXI5HYH', 'B07MQ2CT98', 'B0D25YFS8F' ) ),
		'lomo-relleno-en-freidora-de-aire'       => array( 'asins' => array( 'B01LXI5HYH', 'B07MQ2CT98' ) ),
		'paletilla-de-cordero-en-freidora-de-aire' => array( 'asins' => array( 'B01LXI5HYH', 'B07MQ2CT98', 'B0D3VCV459' ) ),
		'pierna-de-cordero-en-freidora-de-aire'  => array( 'asins' => array( 'B01LXI5HYH', 'B07MQ2CT98' ) ),
	);
}

/** Precios del día por ASIN; vacío si no son de hoy o no se pueden leer (la tarjeta sale sin precio). */
function rafc_precios() {
	$datos = get_transient( 'rafc_datos' );
	if ( ! is_array( $datos ) ) {
		$datos = array( 'f' => '', 'p' => array() );
		$r     = wp_remote_get( RAFC_DATOS, array( 'timeout' => 4 ) );
		$json  = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $json['f'], $json['productos'] ) && is_array( $json['productos'] ) ) {
			$catalogo   = rafc_catalogo();
			$datos['f'] = (string) $json['f'];
			foreach ( $json['productos'] as $x ) {
				if ( isset( $x['a'], $catalogo[ $x['a'] ] ) ) {
					$datos['p'][ $x['a'] ] = $x;
				}
			}
		}
		set_transient( 'rafc_datos', $datos, wp_date( 'Y-m-d' ) === $datos['f'] ? 3 * HOUR_IN_SECONDS : 20 * MINUTE_IN_SECONDS );
	}
	return $datos;
}

/** Accesorios de la receta: primero los que ya enlaza su texto y después los que sirven para casi todo. */
function rafc_elegir( $contenido, $disponibles, $maximo = RAFC_TARJETAS ) {
	preg_match_all( '~/dp/(B0\w{8})~', $contenido, $m );
	$suyos = array_values( array_unique( $m[1] ) );
	// Un solo producto de cada clase: nadie necesita dos aceiteras ni dos termómetros.
	$clases = array(
		'B0B1M6LKGK' => 'termometro',
		'B000T5I364' => 'termometro',
		'B01LXI5HYH' => 'termometro',
		'B0D25YFS8F' => 'aceite',
		'B0F8BDDSHD' => 'aceite',
	);
	$catalogo = rafc_catalogo();
	$usadas   = array();
	$salen    = array();
	foreach ( array_merge( $suyos, array( 'B0D3VCV459', 'B0D25YFS8F', 'B07MQ2CT98', 'B0DYDG6KPH' ) ) as $asin ) {
		$clase = $clases[ $asin ] ?? $asin;
		$foto  = $disponibles[ $asin ]['img'] ?? ( $catalogo[ $asin ][1] ?? '' );
		if ( ! isset( $catalogo[ $asin ] ) || isset( $usadas[ $clase ] ) || '' === $foto ) {
			continue;
		}
		$usadas[ $clase ] = true;
		$salen[]          = $asin;
		if ( count( $salen ) >= $maximo ) {
			break;
		}
	}
	return $salen;
}

function rafc_euros( $centimos ) {
	return number_format( $centimos / 100, 2, ',', '.' ) . ' €';
}

/** Tarjeta con el mismo HTML que las de RAF Chollo. */
function rafc_tarjeta( $asin, $dato, $carrito ) {
	$ficha  = rafc_catalogo()[ $asin ];
	$foto   = $dato['img'] ?? 'https://m.media-amazon.com/images/I/' . $ficha[1] . '._SL500_.jpg';
	$precio = (int) ( $dato['p'] ?? 0 );
	$antes  = (int) ( $dato['antes'] ?? 0 );
	$bajada = (int) ( $dato['d'] ?? 0 );
	$attrs  = ' target="_blank" rel="nofollow sponsored noopener"';
	$h      = '<div class="raf2-card"><a class="raf2-ver" href="https://www.amazon.es/dp/' . $asin . '?tag=' . RAFC_ETIQUETA . '"' . $attrs . ' data-pos="receta-arriba">';
	if ( $precio && $bajada >= 5 && $antes > $precio ) {
		$h .= '<span class="raf2-desc">-' . $bajada . ' %</span>';
	}
	$h .= '<span class="raf2-foto"><img data-no-lazy="1" loading="lazy" width="500" height="500" src="' . esc_url( $foto ) . '" alt="' . esc_attr( $ficha[0] ) . '"></span>'
		. '<span class="raf2-nom">' . esc_html( $ficha[0] ) . '</span>';
	if ( $precio ) {
		$h .= '<span class="raf2-precio"><b>' . rafc_euros( $precio ) . '</b>' . ( $antes > $precio ? ' <s>' . rafc_euros( $antes ) . '</s>' : '' ) . '</span>';
	}
	$h .= '<span class="raf2-btn">' . ( $precio ? 'Ver en Amazon' : 'Ver precio en Amazon' ) . '</span></a>'
		. '<a class="raf2-cesta" href="https://www.amazon.es/gp/aws/cart/add.html?AssociateTag=' . RAFC_ETIQUETA . '&amp;ASIN.1=' . $asin . '&amp;Quantity.1=1"' . $attrs . ' data-pos="receta-arriba-cesta">' . $carrito . 'Añadir a la cesta</a></div>';
	return $h;
}

/** Cambia las tarjetas del bloque «Lo que necesitas»; si el HTML no es el esperado, lo deja igual. */
function rafc_cambiar( $html, $contenido, $datos, $fijo = array() ) {
	$seccion = strpos( $html, 'id="necesitas"' );
	$inicio  = false === $seccion ? false : strpos( $html, '<div class="raf2-grid">', $seccion );
	if ( false === $inicio || $inicio - $seccion > 600 ) {
		return $html;
	}
	$fin   = 0;
	$nivel = 0;
	$desde = $inicio;
	while ( preg_match( '~<(/?)div\b[^>]*>~', $html, $m, PREG_OFFSET_CAPTURE, $desde ) ) {
		$nivel += '/' === $m[1][0] ? -1 : 1;
		$desde  = $m[0][1] + strlen( $m[0][0] );
		if ( 0 === $nivel ) {
			$fin = $desde;
			break;
		}
	}
	$asins = $fin ? ( $fijo['asins'] ?? rafc_elegir( $contenido, $datos['p'] ) ) : array();
	if ( count( $asins ) < ( $fijo ? 1 : 2 ) ) {
		return $html;
	}
	$viejo   = substr( $html, $inicio, $fin - $inicio );
	$carrito = preg_match( '~class="raf2-cesta"[^>]*>(<svg.*?</svg>)~s', $viejo, $m ) ? $m[1] : '';
	$hoy     = wp_date( 'Y-m-d' ) === $datos['f'];
	$nuevo   = '<div class="raf2-grid">';
	foreach ( $asins as $asin ) {
		$dato = $datos['p'][ $asin ] ?? array();
		if ( ! $hoy ) {
			unset( $dato['p'] ); // Un precio de otro día no se enseña.
		}
		$nuevo .= rafc_tarjeta( $asin, $dato, $carrito );
	}
	$nuevo .= '</div>';
	$bajada = empty( $fijo['tras_lista'] ) ? null : rafc_bajar( $html, $nuevo, $seccion, $fin, count( $asins ) );
	return $bajada ?? substr_replace( $html, $nuevo, $inicio, $fin - $inicio );
}

/** Quita el bloque de arriba y pone sus tarjetas debajo del «Lo que necesitas» del texto; null si el HTML no es el esperado. */
function rafc_bajar( $html, $tarjetas, $seccion, $fin, $cuantas ) {
	$abre = '<div class="raf2"><div class="raf2-sec" ';
	$ini  = $seccion - strlen( $abre );
	if ( $ini < 0 || substr( $html, $ini, strlen( $abre ) ) !== $abre || ! preg_match( '~\G\s*</div>\s*</div>~', $html, $m, 0, $fin ) ) {
		return null;
	}
	$resto = substr( $html, $fin + strlen( $m[0] ) );
	if ( ! preg_match( '~<h2[^>]*>[^<]*Lo que necesitas\s*</h2>.*?</section>~s', $resto, $lista, PREG_OFFSET_CAPTURE ) ) {
		return null;
	}
	$donde  = $lista[0][1] + strlen( $lista[0][0] );
	$estilo = 1 === $cuantas ? '<style>#necesitas .raf2-grid{grid-template-columns:minmax(0,320px)!important}</style>' : '';
	return substr( $html, 0, $ini ) . substr_replace( $resto, $estilo . $abre . 'id="necesitas">' . $tarjetas . '</div></div>', $donde, 0 );
}

// Misma prioridad que RAF Movimiento, que se carga después y añade «Ahorras X €».
add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || false === strpos( $html, 'Lo que necesitas para esta receta' ) ) {
			return $html;
		}
		$post = get_post();
		return $post ? rafc_cambiar( $html, $post->post_content, rafc_precios(), rafc_fijos()[ $post->post_name ] ?? array() ) : $html;
	},
	PHP_INT_MAX
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafc_vaciar_cache() {
	delete_transient( 'rafc_datos' );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafc_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafc_vaciar_cache' );
