<?php
/**
 * Plugin Name: RAF Supermercados (dónde compras)
 * Description: Apartado «¿Dónde compras?»: qué comprar y qué cocinar con la freidora en Mercadona, Carrefour, Lidl, Dia y Alcampo. [raf_super tienda="mercadona|carrefour|lidl|dia|alcampo"] pinta los platos por tipo de comida y la lista de la compra; [raf_supers] pinta las cinco puertas. Añade el grupo al menú lateral y un recuadro a la portada. No modifica nada guardado: al desactivarlo, menú y portada vuelven a ser los de antes (pasa antes a borrador sus seis páginas).
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFSU_VERSION = '1.0.0';
const RAFSU_PORTADA = 'recetas-por-supermercado';
const RAFSU_GRUPOS  = array(
	'sano'      => array( '🥗', 'Sano y ligero' ),
	'eco'       => array( '🌱', 'Ecológico' ),
	'fritos'    => array( '🍟', 'Fritos sin sartén' ),
	'desayunos' => array( '☕', 'Desayunos' ),
	'ninos'     => array( '🧒', 'Para niños' ),
	'cenas'     => array( '🌙', 'Cenas fáciles' ),
	'familia'   => array( '🍲', 'Para toda la familia' ),
	'postres'   => array( '🍰', 'Postres' ),
);

function rafsu_datos() {
	static $datos = null;
	if ( null === $datos ) {
		$datos = require __DIR__ . '/datos.php';
	}
	return $datos;
}

function rafsu_tiempo( $slug ) {
	static $tiempos = null;
	if ( null === $tiempos ) {
		$tiempos = require __DIR__ . '/tiempos.php';
	}
	return $tiempos[ $slug ] ?? null;
}

/** Dirección de una página o entrada publicada, o cadena vacía. */
function rafsu_url( $slug, $tipo = 'page' ) {
	$p = get_page_by_path( $slug, OBJECT, $tipo );
	return $p && 'publish' === $p->post_status ? get_permalink( $p ) : '';
}

/** Receta publicada a partir del nombre corto de datos.php, o null. */
function rafsu_receta( $slug ) {
	$entero = preg_match( '~freidora-(de-)?aire~', $slug ) ? $slug : $slug . '-en-freidora-de-aire';
	$p      = get_page_by_path( $entero, OBJECT, 'post' );
	return $p && 'publish' === $p->post_status ? $p : null;
}

function rafsu_nombre( $p ) {
	$t = html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' );
	return preg_replace( '~\s*(:|\s(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b).*$~iu', '', $t );
}

function rafsu_plato( $plato ) {
	$p = rafsu_receta( $plato[0] );
	if ( ! $p ) {
		return '';
	}
	$compra = '';
	foreach ( $plato[1] as $producto => $cantidad ) {
		$compra .= '<li data-p="' . esc_attr( $producto ) . '" data-c="' . esc_attr( $cantidad ) . '"><strong>' . esc_html( $producto ) . '</strong> <span>' . esc_html( $cantidad ) . '</span></li>';
	}
	$t      = rafsu_tiempo( $p->post_name );
	$t      = isset( $plato[3] ) ? array( $plato[3], '' ) : $t;
	$nombre = rafsu_nombre( $p );
	return '<article class="rafsu-plato"><div class="rafsu-compras"><h4>🛒 Compras esto</h4><ul>' . $compra . '</ul></div>'
		. '<a class="rafsu-haces" href="' . esc_url( get_permalink( $p ) ) . '">' . get_the_post_thumbnail( $p, 'medium_large', array( 'alt' => '', 'loading' => 'lazy' ) )
		. '<span><small>Y haces</small><strong>' . esc_html( $nombre ) . '</strong>'
		. ( $t ? '<em>⏱️ ' . (int) $t[0] . ' min' . ( $t[1] ? ' · ' . esc_html( $t[1] ) : '' ) . '</em>' : '' )
		. '<b>Ver la receta</b></span></a>'
		. ( empty( $plato[2] ) ? '' : '<p class="rafsu-nota">💡 ' . esc_html( $plato[2] ) . '</p>' )
		. '<label class="rafsu-quiero"><input type="checkbox" value="' . esc_attr( $nombre ) . '"> <span>Añadir a mi compra</span></label></article>';
}

/** Las cinco puertas. $actual marca la página en la que ya estás. */
function rafsu_puertas( $actual = '' ) {
	$h = '';
	foreach ( rafsu_datos() as $tienda => $d ) {
		$url = rafsu_url( $d['pagina'] );
		if ( $url ) {
			$dentro = '<strong>' . $d['nombre'] . '</strong><span>' . esc_html( $d['corto'] ) . '</span>';
			$h     .= $tienda === $actual ? '<span class="rafsu-puerta" aria-current="page">' . $dentro . '</span>' : '<a class="rafsu-puerta" href="' . esc_url( $url ) . '">' . $dentro . '</a>';
		}
	}
	return $h ? '<nav class="rafsu-puertas" aria-label="Elige tu supermercado">' . $h . '</nav>' : '';
}

function rafsu_tienda( $atributos ) {
	$tienda = shortcode_atts( array( 'tienda' => '' ), $atributos )['tienda'];
	$d      = rafsu_datos()[ $tienda ] ?? null;
	if ( ! $d ) {
		return '';
	}
	$indice = '';
	$cuerpo = '';
	foreach ( RAFSU_GRUPOS as $id => $g ) {
		$platos = implode( '', array_map( 'rafsu_plato', $d['platos'][ $id ] ) );
		if ( ! $platos ) {
			continue;
		}
		$titulo  = 'eco' === $id ? $d['eco'][0] : $g[1];
		$indice .= '<a href="#' . $id . '">' . $g[0] . ' ' . $titulo . '</a>';
		$cuerpo .= '<section class="rafsu-grupo" id="' . $id . '"><h2>' . $g[0] . ' ' . $titulo . '</h2>'
			. ( 'eco' === $id ? '<p class="rafsu-aviso">' . esc_html( $d['eco'][1] ) . '</p>' : '' ) . '<div class="rafsu-platos">' . $platos . '</div></section>';
	}
	$guia = rafsu_url( $d['guia'][0], 'post' );
	$h    = '<div class="rafsu" data-tienda="' . $d['nombre'] . '"><nav class="rafsu-indice" aria-label="Tipo de comida">' . $indice . '</nav>' . $cuerpo
		. '<section class="rafsu-lista" id="mi-compra"><h2>🛒 Mi compra en ' . $d['nombre'] . '</h2><p class="rafsu-vacia">Marca «Añadir a mi compra» en los platos que te apetezcan y aquí saldrá la lista junta.</p><ul></ul>'
		. '<p class="rafsu-casa">Damos por hecho que en casa hay aceite, sal y especias.</p><p class="rafsu-botones" hidden><button type="button" data-rafsu="whatsapp">📲 Enviármela por WhatsApp</button><button type="button" data-rafsu="vaciar">Empezar de nuevo</button></p></section>'
		. '<a class="rafsu-barra" href="#mi-compra" hidden></a></div>';
	$h .= $guia ? '<p class="rafsu-sigue"><a href="' . esc_url( $guia ) . '">' . esc_html( $d['guia'][1] ) . '</a></p>' : '';
	return $h . '<h2>¿Compras en otro sitio?</h2>' . rafsu_puertas( $tienda ) . '<p class="rafsu-pie">'
		. ( isset( $d['mira'] ) ? 'Los productos con marca los vimos en la tienda en línea de ' . $d['nombre'] . ' el ' . $d['mira'] . '. Pueden cambiar o no estar en tu tienda.' : 'Ponemos los productos por su nombre común, sin marca, porque no hemos podido comprobar su catálogo en línea.' )
		. ' Recetas de Airfryer no tiene relación con ' . $d['nombre'] . ' ni cobra por nombrarlo.</p>';
}
add_shortcode( 'raf_super', 'rafsu_tienda' );
add_shortcode(
	'raf_supers',
	function () {
		return rafsu_puertas();
	}
);

/* ---------- Menú lateral y portada ---------- */

/** Cambios sobre la página ya montada, como hace RAF Personas. Si algo no se encuentra, se deja igual. */
function rafsu_pagina( $html ) {
	$enlaces = $GLOBALS['rafsu_enlaces'] ?? '';
	$lado    = strpos( $html, '<aside class="raf2 raf2-lado"' );
	if ( $enlaces && false !== $lado ) {
		$todas = strpos( $html, '<a href="' . home_url( '/todas-las-recetas/' ) . '">📋', $lado );
		$antes = strpos( $html, '<div class="rafsec-dietas">', $lado );
		$fin   = strpos( $html, '</aside>', $lado );
		$sitio = false !== $antes && $antes < $fin ? $antes : $todas;
		if ( false !== $sitio && $sitio < $fin ) {
			$html = substr_replace( $html, '<div class="rafsec-dietas"><b>Dónde compras</b>' . $enlaces . '</div>', $sitio, 0 );
		}
	}
	$panel = $GLOBALS['rafsu_panel'] ?? '';
	if ( $panel ) {
		foreach ( array( 'para-quien', 'otros-aparatos', 'guias' ) as $id ) {
			$sitio = strpos( $html, '<div class="raf2-sec" id="' . $id . '"' );
			if ( false !== $sitio ) {
				return substr_replace( $html, $panel, $sitio, 0 );
			}
		}
	}
	return $html;
}

add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		// Se preparan antes: dentro del búfer no conviene consultar la base de datos.
		$enlaces = '';
		foreach ( rafsu_datos() as $d ) {
			$url      = rafsu_url( $d['pagina'] );
			$enlaces .= $url ? '<a href="' . esc_url( $url ) . '">🛒 ' . $d['nombre'] . '</a>' : '';
		}
		$puertas                  = is_front_page() ? rafsu_puertas() : '';
		$GLOBALS['rafsu_enlaces'] = $enlaces;
		$GLOBALS['rafsu_panel']   = $puertas ? '<div class="raf2-sec" id="donde-compras"><div class="raf2-h"><h2>🛒 ¿Dónde compras?</h2></div>' . $puertas . '</div>' : '';
		ob_start( 'rafsu_pagina' );
	},
	0 // Por fuera de RAF Personas: así encuentra ya puesto su grupo y su recuadro.
);

add_action(
	'wp_enqueue_scripts',
	function () {
		$paginas = array_column( rafsu_datos(), 'pagina' );
		if ( is_front_page() || is_page( array_merge( $paginas, array( RAFSU_PORTADA ) ) ) ) {
			wp_enqueue_style( 'raf-supermercados', plugins_url( 'supermercados.css', __FILE__ ), array(), RAFSU_VERSION );
		}
		if ( is_page( $paginas ) ) {
			wp_enqueue_script( 'raf-supermercados', plugins_url( 'supermercados.js', __FILE__ ), array(), RAFSU_VERSION, true );
		}
	}
);

/** Al activarlo o desactivarlo, las páginas en caché llevarían todavía el menú anterior. */
function rafsu_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafsu_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafsu_vaciar_cache' );
