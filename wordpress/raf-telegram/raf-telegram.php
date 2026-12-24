<?php
/**
 * Plugin Name: RAF Telegram (invitación al canal)
 * Description: Añade un botón visible al canal de Telegram en recetas, guías y opiniones, y una tarjeta pequeña que sale una vez por visita cuando la persona se va. También pone, al final, un enlace para elegir la web entre las favoritas de Google. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.2.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFT_CANAL  = 'https://t.me/recetasdeairfryer_es';
const RAFT_GOOGLE = 'https://www.google.com/preferences/source?q=recetasdeairfryer.com';

function raft_boton( $pos ) {
	return '<a class="raft-boton" href="' . RAFT_CANAL . '" target="_blank" rel="noopener" data-raf="telegram" data-telegram="' . $pos . '">'
		. '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M21.9 4.3 18.7 19.4c-.2 1.1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9.1-8.2c.4-.4-.1-.6-.6-.2L6.2 13.1l-4.8-1.5c-1.1-.3-1.1-1 .2-1.6l18.8-7.2c.9-.3 1.7.2 1.5 1.5z"/></svg>Unirme gratis</a>';
}

/** El bloque no sale en los fragmentos de Google (data-nosnippet): es una invitación, no parte de la receta. */
function raft_bloque( $pos ) {
	return '<aside class="raft-bloque" data-nosnippet aria-label="Canal de Telegram"><div><p class="raft-titulo">¿Y mañana qué cocinas?</p>'
		. '<p>Cada día te mandamos recetas de freidora de aire por Telegram, y también ofertas. Al entrar tienes un PDF gratis con los tiempos de Cosori, Cecotec, Philips y Moulinex.</p></div>'
		. raft_boton( $pos ) . '</aside>';
}

/** Enlace a la página de Google donde cada persona elige sus webs favoritas. */
function raft_google() {
	return '<p class="raft-google" data-nosnippet>¿Te ha servido? <a href="' . RAFT_GOOGLE . '" target="_blank" rel="noopener" data-raf="google-favoritos">Añádenos a tus favoritos de Google</a> para encontrarnos más fácil la próxima vez.</p>';
}

/** Un bloque arriba (antes de los pasos, o de la segunda sección si no hay pasos) y otro al terminar. */
function raft_poner( $html ) {
	$seccion = '<section class="raf-section';
	$pasos   = strpos( $html, $seccion . '" id="af-pasos"' );
	$primera = strpos( $html, $seccion );
	if ( false === $primera ) {
		return $html;
	}
	// Con los pasos en primer lugar (guías de tiempos) el bloque va después, para no tapar lo que se busca.
	$arriba = false !== $pasos && $pasos > $primera ? $pasos : strpos( $html, $seccion, $primera + 1 );
	// Una entrada puede marcar su sitio con <!--raft-aqui--> (p. ej. para no cortar una lista de modelos).
	$marca  = strpos( $html, '<!--raft-aqui-->' );
	$arriba = false !== $marca ? $marca : $arriba;
	$final  = strpos( $html, '<section class="raf-final-text' );
	if ( false !== $final && ( false === $arriba || $final > $arriba ) ) {
		$html = substr_replace( $html, raft_bloque( 'final' ), $final, 0 );
	}
	return false === $arriba ? $html : substr_replace( $html, raft_bloque( 'arriba' ), $arriba, 0 );
}

add_filter(
	'the_content',
	function ( $html ) {
		return is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ? $html : raft_poner( $html ) . raft_google();
	},
	50
);

/** La barra azul de arriba sale de un fragmento de código de la web: aquí solo se le cambia el texto, para que ofrezca recetas. */
add_action(
	'template_redirect',
	function () {
		ob_start(
			static function ( $html ) {
				return str_replace(
					array( '<span class="raf-tgbar-t">ÚNETE AL CANAL DE TELEGRAM</span>', '<span class="raf-tgbar-s">Las mejores ofertas del día para tu freidora</span>' ),
					array( '<span class="raf-tgbar-t">RECETAS CADA DÍA EN TELEGRAM</span>', '<span class="raf-tgbar-s">Y las ofertas del día para tu freidora</span>' ),
					$html
				);
			}
		);
	},
	1
);

add_action(
	'wp_footer',
	function () {
		if ( ! is_singular() && ! is_front_page() && ! is_archive() ) {
			return;
		}
		echo '<style>' . file_get_contents( __DIR__ . '/telegram.css' ) . '</style>'; // phpcs:ignore
		echo '<template id="raft-salida"><aside class="raft-salida" data-nosnippet aria-label="Invitación al canal de Telegram">'
			. '<button type="button" class="raft-cerrar" aria-label="Cerrar">×</button>'
			. '<p class="raft-titulo">¿Te mandamos recetas para mañana?</p>'
			. '<p>Recetas de freidora de aire cada día en nuestro Telegram, y también ofertas. Es gratis y puedes silenciarlo.</p>'
			. '<div class="raft-fila">' . raft_boton( 'salida' ) . '<button type="button" class="raft-dentro">Ya estoy dentro</button></div></aside></template>'; // phpcs:ignore
		echo '<script>' . file_get_contents( __DIR__ . '/telegram.js' ) . '</script>'; // phpcs:ignore
	},
	99
);

/** La política de cookies explica lo que guarda la tarjeta mientras el plugin esté activo. */
add_filter(
	'the_content',
	function ( $html ) {
		if ( ! is_page( 'politica-de-cookies' ) || ! in_the_loop() ) {
			return $html;
		}
		return $html . '<h2>Invitación al canal de Telegram</h2><p>Para no enseñar la invitación más de una vez, tu navegador guarda <code>telegram-visto</code> (se borra al cerrar la pestaña) y, si pulsas «Unirme gratis» o «Ya estoy dentro», <code>telegram-dentro</code> (se queda hasta que borres los datos de la web). No llevan datos personales, no se envían a nadie y no sirven para seguirte.</p>';
	},
	50
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function raft_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'raft_vaciar_cache' );
register_deactivation_hook( __FILE__, 'raft_vaciar_cache' );
