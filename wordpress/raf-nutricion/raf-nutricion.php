<?php
/**
 * Plugin Name: RAF Nutrición (calorías por ración)
 * Description: Calorías, proteína, hidratos y grasa de cada receta en un recuadro y en los datos para Google; [raf_objetivo tipo="proteina|hidratos|ligeras"] hace las listas por objetivo; y el menú semanal gana recetas, calorías y filtro por objetivo. No modifica el contenido guardado: al desactivarlo desaparece todo (pasa antes a borrador sus tres páginas).
 * Version: 1.0.3
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFNU_VERSION = '1.0.3';
const RAFNU_MENU    = 'menu-semanal-freidora-de-aire';
const RAFNU_PAGINAS = array(
	'proteina' => array( 'recetas-altas-en-proteina-en-freidora-de-aire', '💪', 'Con mucha proteína' ),
	'hidratos' => array( 'recetas-con-pocos-hidratos-en-freidora-de-aire', '🥑', 'Con pocos hidratos' ),
	'ligeras'  => array( 'recetas-ligeras-en-freidora-de-aire', '🍃', 'Ligeras' ),
);
const RAFNU_EN_MENU = 180; // Recetas que suman la página y menu.json.
const RAFNU_CARNE   = 222;
const RAFNU_PESCADO = 223;
const RAFNU_DULCES  = 221;

/** Slug => [kcal, proteína, hidratos, grasa, «ración» o «unidad», raciones]. Lo crea generar.py. */
function rafnu_datos() {
	static $datos = null;
	if ( null === $datos ) {
		$datos = json_decode( (string) file_get_contents( __DIR__ . '/nutricion.json' ), true );
		$datos = is_array( $datos ) ? $datos : array();
	}
	return $datos;
}

function rafnu_de( $post ) {
	return rafnu_datos()[ (string) get_post_field( 'post_name', $post ) ] ?? null;
}

/** Dirección de la página de un objetivo, o vacío si no está publicada. */
function rafnu_pagina( $tipo ) {
	$p = get_page_by_path( RAFNU_PAGINAS[ $tipo ][0] );
	return $p && 'publish' === $p->post_status ? get_permalink( $p ) : '';
}

/** ¿Entra la receta en la lista? Los mismos límites que explica cada página y que usa menu.js. */
function rafnu_cumple( $tipo, $n ) {
	if ( 'ración' !== $n[4] ) {
		return false;
	}
	switch ( $tipo ) {
		case 'proteina':
			return $n[1] >= 25 && $n[1] * 4 >= $n[0] * 0.2;
		case 'hidratos':
			return $n[2] <= 12;
		case 'ligeras':
			return $n[0] <= 300;
	}
	return false;
}

/* ---------- Recuadro y datos para Google en cada receta ---------- */

function rafnu_caja( $n ) {
	$filas = '';
	foreach ( array( 'Proteína' => $n[1], 'Hidratos' => $n[2], 'Grasa' => $n[3] ) as $que => $g ) {
		$filas .= '<li><strong>' . (int) $g . ' g</strong><span>' . $que . '</span></li>';
	}
	$mas = '';
	foreach ( RAFNU_PAGINAS as $tipo => $p ) {
		$url = rafnu_cumple( $tipo, $n ) ? rafnu_pagina( $tipo ) : '';
		if ( $url ) {
			$mas .= '<a href="' . esc_url( $url ) . '">' . $p[1] . ' ' . $p[2] . '</a>';
		}
	}
	return '<section class="rafnu" id="nutricion"><h2><span aria-hidden="true">🍽️</span>Calorías por ' . $n[4] . '</h2><div class="rafnu-cuerpo">'
		. '<ul><li class="rafnu-kcal"><strong>' . (int) $n[0] . '</strong><span>kcal</span></li>' . $filas . '</ul>'
		. ( $mas ? '<p class="rafnu-mas">Más recetas: ' . $mas . '</p>' : '' )
		. '<p class="rafnu-nota">Cálculo aproximado con los ingredientes de esta receta y las tablas del USDA. No cuenta lo opcional ni lo que añadas al servir. Cambia con las marcas y el tamaño de la ' . $n[4] . '.</p></div></section>';
}

function rafnu_montar( $html, $n ) {
	$datos = wp_json_encode(
		array(
			'@type'               => 'NutritionInformation',
			'servingSize'         => '1 ' . $n[4],
			'calories'            => (int) $n[0] . ' kcal',
			'proteinContent'      => (int) $n[1] . ' g',
			'carbohydrateContent' => (int) $n[2] . ' g',
			'fatContent'          => (int) $n[3] . ' g',
		),
		JSON_UNESCAPED_UNICODE
	);
	if ( false === strpos( $html, '"nutrition"' ) ) {
		$html = preg_replace( '~("@type"\s*:\s*"Recipe"\s*,)~', '$1"nutrition":' . $datos . ',', $html, 1 );
	}
	// Detrás de la sección que tiene el último paso.
	$paso = strrpos( $html, 'class="raf-step"' );
	$fin  = false === $paso ? false : strpos( $html, '</section>', $paso );
	return false === $fin ? $html : substr_replace( $html, rafnu_caja( $n ), $fin + strlen( '</section>' ), 0 );
}
add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		if ( is_page( RAFNU_MENU ) ) {
			return rafnu_menu( $html );
		}
		$n = is_singular( 'post' ) ? rafnu_de( get_queried_object_id() ) : null;
		return $n ? rafnu_montar( $html, $n ) : $html;
	},
	PHP_INT_MAX - 2 // Antes que RAF Votos, que así queda justo detrás de los pasos.
);

/* ---------- Menú semanal ---------- */

/** Cambia el programa de la página por el del plugin y añade el objetivo. Si la página ya no es como se espera, no toca nada. */
function rafnu_menu( $html ) {
	$tiempo = '<div><label for="mn-time">';
	$guion  = '~<script(?![^>]*application/json)[^>]*>(?:(?!</script>).)*menuData(?:(?!</script>).)*</script>~s';
	if ( 1 !== substr_count( $html, $tiempo ) || 1 !== preg_match_all( $guion, $html ) || 1 !== substr_count( $html, '<div id="mn-print">' ) ) {
		return $html;
	}
	$objetivo = '<div><label for="mn-goal">Objetivo</label><select id="mn-goal"><option value="" selected>Cualquiera</option><option value="proteina">Mucha proteína</option><option value="hidratos">Pocos hidratos</option><option value="ligeras">Ligeros: hasta 300 kcal</option></select></div>';
	$html     = preg_replace( $guion, '', $html );
	$html     = str_replace( $tiempo, $objetivo . $tiempo, $html );
	// La hoja y el botón de imprimir compartían id: el botón no hacía nada y se imprimía al marcar la lista.
	$html = str_replace( array( '<div id="mn-print">', '#mn-print' ), array( '<div id="mn-hoja">', '#mn-hoja' ), $html );
	$html = preg_replace( '~ \(\d+ recetas\)~', ' (unas ' . RAFNU_EN_MENU . ' recetas)', $html, 1 );
	return $html . '<p class="rafnu-nota">Las calorías son por ración y aproximadas: salen de los ingredientes de cada receta y de las tablas del USDA. El objetivo «Mucha proteína» son 25 g o más por ración; «Pocos hidratos», 12 g o menos.</p>';
}

/* ---------- Listas por objetivo ---------- */

/** Título del grupo de una receta dentro de la lista. */
function rafnu_grupo( $tipo, $n, $cats ) {
	if ( 'ligeras' === $tipo ) {
		return $n[1] >= 12 && $n[0] >= 150 ? '🍽️ Platos' : '🥗 Guarniciones y picoteo';
	}
	return in_array( RAFNU_CARNE, $cats, true ) ? '🥩 Carne' : ( in_array( RAFNU_PESCADO, $cats, true ) ? '🐟 Pescado y marisco' : '🥚 Verduras, huevos y más' );
}

function rafnu_lista( $atributos ) {
	$tipo = shortcode_atts( array( 'tipo' => 'proteina' ), $atributos )['tipo'];
	if ( ! isset( RAFNU_PAGINAS[ $tipo ] ) ) {
		return '';
	}
	wp_enqueue_style( 'raf-nutricion', plugins_url( 'nutricion.css', __FILE__ ), array(), RAFNU_VERSION );
	$valen = array_filter(
		rafnu_datos(),
		function ( $n ) use ( $tipo ) {
			return rafnu_cumple( $tipo, $n );
		}
	);
	// De más a menos proteína por caloría, de menos a más hidratos o de menos a más calorías.
	uasort(
		$valen,
		function ( $a, $b ) use ( $tipo ) {
			if ( 'proteina' === $tipo ) {
				return $b[1] / $b[0] <=> $a[1] / $a[0];
			}
			$k = 'hidratos' === $tipo ? 2 : 0;
			return array( $a[ $k ], $a[0] ) <=> array( $b[ $k ], $b[0] );
		}
	);
	$grupos = 'ligeras' === $tipo ? array( '🍽️ Platos' => '', '🥗 Guarniciones y picoteo' => '' ) : array( '🥩 Carne' => '', '🐟 Pescado y marisco' => '', '🥚 Verduras, huevos y más' => '' );
	$posts  = array();
	foreach ( get_posts( array( 'post_type' => 'post', 'post_status' => 'publish', 'post_name__in' => array_keys( $valen ), 'posts_per_page' => -1, 'category__not_in' => array( RAFNU_DULCES ) ) ) as $p ) {
		$posts[ $p->post_name ] = $p;
	}
	foreach ( $valen as $slug => $n ) {
		$p = $posts[ $slug ] ?? null;
		if ( ! $p ) {
			continue;
		}
		$titulo = preg_replace( '~\s+(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b.*$~iu', '', get_the_title( $p ) );
		$grupos[ rafnu_grupo( $tipo, $n, wp_get_post_categories( $p->ID ) ) ] .= '<li><a href="' . esc_url( get_permalink( $p ) ) . '">' . get_the_post_thumbnail( $p, 'medium', array( 'alt' => '', 'loading' => 'lazy' ) )
			. '<strong>' . esc_html( html_entity_decode( $titulo, ENT_QUOTES, 'UTF-8' ) ) . '</strong><span><b>' . (int) $n[0] . ' kcal</b> · ' . (int) $n[1] . ' g proteína · ' . (int) $n[2] . ' g hidratos</span></a></li>';
	}
	$menu = '';
	foreach ( RAFNU_PAGINAS as $t => $p ) {
		$url   = $t === $tipo ? '' : rafnu_pagina( $t );
		$menu .= $t === $tipo ? '<span aria-current="page">' . $p[1] . ' ' . $p[2] . '</span>' : ( $url ? '<a href="' . esc_url( $url ) . '">' . $p[1] . ' ' . $p[2] . '</a>' : '' );
	}
	$h = '<nav class="rafnu-menu" aria-label="Objetivos">' . $menu . '</nav>';
	foreach ( $grupos as $nombre => $fichas ) {
		$h .= $fichas ? '<h2>' . $nombre . '</h2><ul class="rafnu-lista">' . $fichas . '</ul>' : '';
	}
	return $h . '<p class="rafnu-nota">Valores por ración, aproximados: salen de los ingredientes de cada receta y de las tablas del USDA. No son un consejo médico.</p>';
}
add_shortcode( 'raf_objetivo', 'rafnu_lista' );

/** Enlaces a las listas publicadas en el menú lateral, encima de «Todas las recetas»; si no encuentra el sitio, no toca nada. */
add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		$enlaces = '';
		foreach ( RAFNU_PAGINAS as $tipo => $p ) {
			$url      = rafnu_pagina( $tipo );
			$enlaces .= $url ? '<a href="' . esc_url( $url ) . '">' . $p[1] . ' ' . $p[2] . '</a>' : '';
		}
		if ( ! $enlaces ) {
			return;
		}
		ob_start(
			function ( $html ) use ( $enlaces ) {
				$todas = '<a href="' . home_url( '/todas-las-recetas/' ) . '">';
				$lado  = strpos( $html, '<aside class="raf2 raf2-lado"' );
				$sitio = false === $lado ? false : strpos( $html, $todas, $lado );
				return false === $sitio || $sitio > strpos( $html, '</aside>', $lado ) ? $html : substr_replace( $html, '<div class="rafsec-dietas"><b>Por objetivo</b>' . $enlaces . '</div>', $sitio, 0 );
			}
		);
	},
	2
);

add_action(
	'wp_enqueue_scripts',
	function () {
		$menu = is_page( RAFNU_MENU );
		if ( $menu || ( is_singular( 'post' ) && rafnu_de( get_queried_object_id() ) ) ) {
			wp_enqueue_style( 'raf-nutricion', plugins_url( 'nutricion.css', __FILE__ ), array(), RAFNU_VERSION );
		}
		if ( $menu ) {
			wp_enqueue_script( 'raf-nutricion-menu', plugins_url( 'menu.js', __FILE__ ), array(), RAFNU_VERSION, true );
			wp_localize_script( 'raf-nutricion-menu', 'rafnu', array( 'recetas' => plugins_url( 'menu.json', __FILE__ ) . '?v=' . RAFNU_VERSION ) );
		}
	}
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafnu_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafnu_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafnu_vaciar_cache' );
