<?php
/**
 * Plugin Name: RAF Mi freidora (receta adaptada, modo cocina y kit)
 * Description: En cada receta añade un panel para elegir tu freidora (raciones que caben, tandas, minuto en el que mirar y accesorios de su medida), las raciones, el modo cocina con cronómetros y un botón que manda todo lo necesario a la cesta de Amazon. Al desactivarlo, las recetas vuelven a como estaban.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFF_VERSION  = '1.0.0';
const RAFF_ETIQUETA = 'freidorasreceta-21';

/** El panel va antes de los ingredientes. Lo rellena mi-freidora.js: la página se guarda en caché y es la misma para todos. */
function raff_panel() {
	return '<section class="raff" id="mi-freidora" data-nosnippet aria-label="Adapta la receta"'
		. ' data-modelos="' . esc_url( plugins_url( 'modelos.json', __FILE__ ) . '?v=' . RAFF_VERSION ) . '" data-etiqueta="' . RAFF_ETIQUETA . '" data-web="' . esc_url( home_url( '/' ) ) . '">'
		. '<div class="raff-freidora"><p class="raff-titulo">🍟 Adapta la receta a tu freidora</p>'
		. '<p>Dinos tu modelo y te decimos cuánto cabe, cuándo mirar y qué accesorios son de su medida.</p></div>'
		. '<div class="raff-botones"><button type="button" class="raff-boton" data-raff="elegir">Elegir mi freidora</button>'
		. '<button type="button" class="raff-boton raff-claro" data-raff="cocinar">👩‍🍳 Modo cocina</button></div>'
		. '</section>';
}

/** Mete el panel delante de la sección que tiene la lista de ingredientes. */
function raff_poner_panel( $html ) {
	$lista = strpos( $html, 'class="raf-ingredient-card"' );
	$corte = false === $lista ? false : strrpos( substr( $html, 0, $lista ), '<section' );
	return false === $corte ? $html : substr_replace( $html, raff_panel(), $corte, 0 );
}

/** Fin del <div> que empieza en $inicio, o 0 si no se cierra. */
function raff_fin_div( $html, $inicio ) {
	$nivel = 0;
	$desde = $inicio;
	while ( preg_match( '~<(/?)div\b[^>]*>~', $html, $m, PREG_OFFSET_CAPTURE, $desde ) ) {
		$nivel += '/' === $m[1][0] ? -1 : 1;
		$desde  = $m[0][1] + strlen( $m[0][0] );
		if ( 0 === $nivel ) {
			return $desde;
		}
	}
	return 0;
}

/** Productos de las tarjetas «Lo que necesitas»: [asin, nombre, precio en céntimos o 0]. */
function raff_productos( $tarjetas ) {
	$salen = array();
	foreach ( array_slice( explode( '<div class="raf2-card', $tarjetas ), 1 ) as $t ) {
		if ( ! preg_match( '~/dp/([A-Z0-9]{10})~', $t, $a ) || ! preg_match( '~class="raf2-nom"[^>]*>(.*?)</span>~s', $t, $n ) ) {
			continue;
		}
		$precio          = preg_match( '~class="raf2-precio"[^>]*>\s*<b>([\d.]+),(\d\d)~', $t, $p ) ? (int) str_replace( '.', '', $p[1] ) * 100 + (int) $p[2] : 0;
		$salen[ $a[1] ] = array( $a[1], trim( html_entity_decode( wp_strip_all_tags( $n[1] ), ENT_QUOTES, 'UTF-8' ) ), $precio );
	}
	return array_values( $salen );
}

/** Todo lo de las tarjetas a la cesta con un botón. Sin JavaScript funciona igual, pero no se puede quitar nada. */
function raff_kit( $productos ) {
	$url   = 'https://www.amazon.es/gp/aws/cart/add.html?AssociateTag=' . RAFF_ETIQUETA;
	$filas = '';
	$total = 0;
	$todos = true;
	foreach ( $productos as $i => $p ) {
		$url   .= '&ASIN.' . ( $i + 1 ) . '=' . $p[0] . '&Quantity.' . ( $i + 1 ) . '=1';
		$total += $p[2];
		$todos  = $todos && $p[2];
		$filas .= '<li><label><input type="checkbox" checked value="' . esc_attr( $p[0] ) . '" data-precio="' . (int) $p[2] . '"> <span>' . esc_html( $p[1] ) . '</span></label></li>';
	}
	return '<div class="raff-kit"><p class="raff-titulo">🧺 Todo a la cesta de una vez</p><p>Desmarca lo que ya tengas.</p><ul>' . $filas . '</ul>'
		. '<p class="raff-kit-pie"><span class="raff-total" aria-live="polite">' . ( $todos ? 'Total: <b>' . number_format( $total / 100, 2, ',', '.' ) . ' €</b>' : '' ) . '</span>'
		. '<a class="raff-cesta" href="' . esc_url( $url ) . '" target="_blank" rel="nofollow sponsored noopener" data-pos="receta-kit">Añadir las ' . count( $productos ) . ' cosas a la cesta de Amazon</a></p></div>';
}

/** Pone el kit debajo de las tarjetas; si el HTML no es el esperado, no toca nada. */
function raff_poner_kit( $html ) {
	$seccion = strpos( $html, 'id="necesitas"' );
	$inicio  = false === $seccion ? false : strpos( $html, '<div class="raf2-grid">', $seccion );
	$fin     = false === $inicio ? 0 : raff_fin_div( $html, $inicio );
	if ( ! $fin ) {
		return $html;
	}
	$productos = raff_productos( substr( $html, $inicio, $fin - $inicio ) );
	return count( $productos ) < 2 ? $html : substr_replace( $html, raff_kit( $productos ), $fin, 0 );
}

function raff_es_receta( $html ) {
	return ! is_admin() && ! is_feed() && is_singular( 'post' ) && false !== strpos( $html, 'id="af-pasos"' ) && false !== strpos( $html, 'class="raf-ingredient-card"' );
}

// Después de RAF Complementos, que tiene la misma prioridad y se carga antes: así el kit lleva los accesorios de la receta.
add_filter(
	'the_content',
	function ( $html ) {
		if ( ! raff_es_receta( $html ) ) {
			return $html;
		}
		$GLOBALS['raff_receta'] = true;
		return raff_poner_kit( raff_poner_panel( $html ) );
	},
	PHP_INT_MAX
);

add_action(
	'wp_footer',
	function () {
		if ( empty( $GLOBALS['raff_receta'] ) ) {
			return;
		}
		echo '<style id="raff-css">' . file_get_contents( plugin_dir_path( __FILE__ ) . 'mi-freidora.css' ) . '</style>'; // phpcs:ignore
		echo '<script id="raff-js" defer src="' . esc_url( plugins_url( 'mi-freidora.js', __FILE__ ) . '?v=' . RAFF_VERSION ) . '"></script>'; // phpcs:ignore
	}
);

/** La política de cookies cuenta qué se guarda en el navegador. */
add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || ! is_page( 'politica-de-cookies' ) ) {
			return $html;
		}
		return $html . '<h2>Mi freidora</h2><p>Si eliges tu freidora en una receta, el modelo y tu ajuste de tiempos se guardan solo en tu navegador (almacenamiento local, clave «raff»), para no preguntártelo otra vez. No se envían a ningún sitio. Se borran con el botón «Quitar» del panel o al borrar los datos del navegador.</p>';
	},
	20
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function raff_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'raff_vaciar_cache' );
register_deactivation_hook( __FILE__, 'raff_vaciar_cache' );
