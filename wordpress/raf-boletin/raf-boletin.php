<?php
/**
 * Plugin Name: RAF Boletín (menú de la semana por correo)
 * Description: Formulario de alta al menú semanal en la portada, las recetas, las páginas «Para quién cocinas» y donde se ponga [raf_boletin]. Usa la newsletter de Jetpack: confirma cada alta por correo y pone la baja en cada envío. Solo se manda por correo la categoría «Boletín»; las demás entradas, nunca. No modifica nada guardado. OJO: antes de desactivarlo, pasa a borrador la página /menu-semanal-por-correo/ para que no salgan más boletines.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFBO_CATEGORIA = 'boletin';
const RAFBO_PAGINA    = 'menu-semanal-por-correo';
const RAFBO_PERSONAS  = array( 'recetas-freidora-de-aire-para-cada-persona', 'recetas-freidora-de-aire-para-estudiantes', 'recetas-freidora-de-aire-para-una-persona', 'recetas-freidora-de-aire-para-dos-personas', 'recetas-freidora-de-aire-para-personas-mayores' );
/** Cómo llegan los correos: sin nombre ni foto de autor, y las respuestas no se publican como comentarios. */
const RAFBO_OPCIONES = array(
	'jetpack_author_in_email'        => 0,
	'jetpack_gravatar_in_email'      => 0,
	'jetpack_subscriptions_reply_to' => 'no-reply',
);

/* ---------- Solo el boletín llega por correo ---------- */

add_filter(
	'jetpack_subscriptions_exclude_all_categories_except',
	function () {
		return array( RAFBO_CATEGORIA );
	}
);

/** Los boletines no son recetas: fuera de portada, listados y canales RSS (Pinterest). Su categoría y su dirección siguen funcionando. */
add_action(
	'pre_get_posts',
	function ( $q ) {
		if ( is_admin() || $q->is_singular() || $q->is_category() || $q->get( 'post__in' ) || $q->get( 'post_name__in' ) || $q->get( 'name' ) || $q->get( 'p' ) ) {
			return;
		}
		$tipo = $q->get( 'post_type' );
		if ( $tipo && 'post' !== $tipo && 'any' !== $tipo && ! ( is_array( $tipo ) && in_array( 'post', $tipo, true ) ) ) {
			return;
		}
		$cat = get_category_by_slug( RAFBO_CATEGORIA );
		if ( $cat && ! in_array( $cat->term_id, array_map( 'intval', (array) $q->get( 'category__in' ) ), true ) && (int) $q->get( 'cat' ) !== $cat->term_id ) {
			$q->set( 'category__not_in', array_merge( (array) $q->get( 'category__not_in' ), array( $cat->term_id ) ) );
		}
	}
);

/** Google no los indexa: repiten los menús que ya están en sus páginas. */
add_filter(
	'rank_math/frontend/robots',
	function ( $robots ) {
		if ( ( is_single() && in_category( RAFBO_CATEGORIA ) ) || is_category( RAFBO_CATEGORIA ) ) {
			$robots['index'] = 'noindex';
		}
		return $robots;
	}
);
add_filter(
	'rank_math/sitemap/entry',
	function ( $url, $tipo, $objeto ) {
		return 'post' === $tipo && isset( $objeto->ID ) && in_category( RAFBO_CATEGORIA, $objeto->ID ) ? false : $url;
	},
	10,
	3
);

/* ---------- Formulario ---------- */

function rafbo_formulario( $sitio ) {
	if ( ! shortcode_exists( 'jetpack_subscription_form' ) && ! class_exists( 'Jetpack' ) ) {
		return '';
	}
	$bloque = do_blocks( '<!-- wp:jetpack/subscriptions {"subscribePlaceholder":"Tu correo","submitButtonText":"Quiero el menú","submitButtonTextSubscribed":"Ya te llega","buttonOnNewLine":false,"successMessage":"¡Casi está! Te hemos mandado un correo: ábrelo y pulsa confirmar."} /-->' );
	if ( false === strpos( $bloque, 'type="email"' ) && false === strpos( $bloque, 'subscribe-submit' ) ) {
		return ''; // Jetpack no ha pintado el formulario: mejor nada que un recuadro vacío.
	}
	return '<aside class="rafbo" data-nosnippet data-boletin="' . esc_attr( $sitio ) . '" aria-label="Menú semanal por correo"><div class="rafbo-txt"><p class="rafbo-tit">📬 El menú de la semana, en tu correo</p>'
		. '<p>Cada sábado: comidas y cenas de lunes a domingo, la lista de la compra y las recetas nuevas. Gratis.</p></div>'
		. '<div class="rafbo-form">' . $bloque . '<p class="rafbo-legal">Un correo a la semana. Te pediremos que confirmes el alta y puedes darte de baja en cada correo. <a href="' . esc_url( home_url( '/privacy-policy/' ) ) . '">Privacidad</a></p></div></aside>';
}

add_shortcode(
	'raf_boletin',
	function () {
		return rafbo_formulario( 'pagina' );
	}
);

/** Los boletines ya enviados. */
add_shortcode(
	'raf_boletines',
	function () {
		$cat = get_category_by_slug( RAFBO_CATEGORIA );
		$h   = '';
		foreach ( $cat ? get_posts( array( 'category' => $cat->term_id, 'numberposts' => 8 ) ) : array() as $p ) {
			$h .= '<li><a href="' . esc_url( get_permalink( $p ) ) . '">' . esc_html( get_the_title( $p ) ) . '</a></li>';
		}
		return $h ? '<h2>Últimos menús enviados</h2><ul>' . $h . '</ul>' : '';
	}
);

/** En las recetas, detrás del último paso; en «Para quién cocinas», detrás de la lista de la compra. */
function rafbo_en_contenido( $html ) {
	if ( is_page() ) {
		$botones = strpos( $html, '<p class="rafpe-botones">' );
		$fin     = false === $botones ? false : strpos( $html, '</p>', $botones );
		return false === $fin ? $html . $GLOBALS['rafbo_form'] : substr_replace( $html, $GLOBALS['rafbo_form'], $fin + 4, 0 );
	}
	$paso = strrpos( $html, 'class="raf-step"' );
	$fin  = false === $paso ? false : strpos( $html, '</section>', $paso );
	return false === $fin ? $html : substr_replace( $html, $GLOBALS['rafbo_form'], $fin + strlen( '</section>' ), 0 );
}
add_filter(
	'the_content',
	function ( $html ) {
		return empty( $GLOBALS['rafbo_form'] ) || is_front_page() || ! in_the_loop() || ! is_main_query() ? $html : rafbo_en_contenido( $html );
	},
	PHP_INT_MAX - 2 // Antes que RAF Votos, que usa el mismo sitio: así las estrellas quedan pegadas a la receta.
);

/** Portada: detrás de «Recetas más vistas». Menú lateral: debajo del canal de Telegram. */
function rafbo_pagina( $html ) {
	$form = is_front_page() ? ( $GLOBALS['rafbo_form'] ?? '' ) : '';
	if ( $form ) {
		foreach ( array( 'para-quien', 'otros-aparatos', 'guias' ) as $id ) {
			$sitio = strpos( $html, '<div class="raf2-sec" id="' . $id . '"' );
			if ( false !== $sitio ) {
				$html = substr_replace( $html, $form, $sitio, 0 );
				break;
			}
		}
	}
	$lado = strpos( $html, '<aside class="raf2 raf2-lado"' );
	$tg   = false === $lado ? false : strpos( $html, 'Canal de Telegram</a>', $lado );
	if ( false !== $tg && $GLOBALS['rafbo_url'] && $tg < strpos( $html, '</aside>', $lado ) ) {
		$html = substr_replace( $html, '<a href="' . esc_url( $GLOBALS['rafbo_url'] ) . '">📬 Menú semanal por correo</a>', $tg + strlen( 'Canal de Telegram</a>' ), 0 );
	}
	return $html;
}

add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		$pagina = get_page_by_path( RAFBO_PAGINA );
		// Mientras la página no esté publicada no se ofrece el alta en ningún sitio.
		$GLOBALS['rafbo_url'] = $pagina && 'publish' === $pagina->post_status ? get_permalink( $pagina ) : '';
		if ( ! $GLOBALS['rafbo_url'] ) {
			return;
		}
		$sitio = is_front_page() ? 'portada' : ( is_page( RAFBO_PERSONAS ) ? 'personas' : ( is_singular( 'post' ) && ! in_category( RAFBO_CATEGORIA ) && false !== strpos( (string) get_queried_object()->post_content, 'class="raf-step"' ) ? 'receta' : '' ) );
		// Aquí, antes de la cabecera, para que Jetpack añada sus estilos a tiempo.
		$GLOBALS['rafbo_form'] = $sitio ? rafbo_formulario( $sitio ) : '';
		ob_start( 'rafbo_pagina' );
	},
	0 // Por fuera de todos: así ya están puestos los recuadros de los demás.
);

add_action(
	'wp_head',
	function () {
		if ( ! empty( $GLOBALS['rafbo_form'] ) || is_page( RAFBO_PAGINA ) ) {
			echo '<style>' . file_get_contents( __DIR__ . '/boletin.css' ) . '</style>'; // phpcs:ignore
		}
	},
	99
);

/** La política de privacidad lo explica mientras el plugin esté activo. */
add_filter(
	'the_content',
	function ( $html ) {
		if ( ! is_page( 'privacy-policy' ) || ! in_the_loop() || empty( $GLOBALS['rafbo_url'] ) ) {
			return $html;
		}
		return $html . '<h2>Menú semanal por correo</h2><p>Si te apuntas, usamos tu correo solo para mandarte el menú semanal. La base legal es tu consentimiento, que confirmas desde el primer correo. La lista y los envíos los gestiona Automattic (WordPress.com y Jetpack), que puede tratar los datos fuera de la Unión Europea; lo explica en <a href="https://automattic.com/privacy/" rel="noopener" target="_blank">su política de privacidad</a>. También cuenta aperturas y clics de los correos. Guardamos tu correo hasta que te das de baja, con el enlace que va en cada envío. Puedes pedir ver, corregir o borrar tus datos desde la página de <a href="/contacto/">contacto</a>, y reclamar ante la Agencia Española de Protección de Datos.</p>';
	},
	50
);

/* ---------- Activar y desactivar ---------- */

register_activation_hook(
	__FILE__,
	function () {
		if ( ! get_category_by_slug( RAFBO_CATEGORIA ) ) {
			wp_insert_term( 'Boletín', 'category', array( 'slug' => RAFBO_CATEGORIA ) );
		}
		if ( false === get_option( 'rafbo_antes' ) ) {
			$antes = array();
			foreach ( RAFBO_OPCIONES as $o => $v ) {
				$antes[ $o ] = get_option( $o, null );
			}
			update_option( 'rafbo_antes', $antes, false );
		}
		foreach ( RAFBO_OPCIONES as $o => $v ) {
			update_option( $o, $v );
		}
		do_action( 'litespeed_purge_all' );
	}
);
register_deactivation_hook(
	__FILE__,
	function () {
		foreach ( (array) get_option( 'rafbo_antes', array() ) as $o => $v ) {
			null === $v ? delete_option( $o ) : update_option( $o, $v );
		}
		delete_option( 'rafbo_antes' );
		do_action( 'litespeed_purge_all' );
	}
);
