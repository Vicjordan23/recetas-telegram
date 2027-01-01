<?php
/**
 * Plugin Name: RAF Ligera (fotos principales menos pesadas)
 * Description: Cientos de fotos de cabecera pesan más de 300 KB porque se sirven a tamaño original. Este plugin ofrece también la copia de 1024 px que WordPress ya tiene, y el navegador elige. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** «url 1024w, url 1600w», o vacío si la foto no tiene copia de 1024. Se guarda un mes: buscar el adjunto por su dirección es lento. */
function raflig_srcset( $url ) {
	$clave = 'raflig_' . md5( $url );
	$s     = get_transient( $clave );
	if ( false === $s ) {
		$s  = '';
		$id = attachment_url_to_postid( $url );
		$c  = $id ? image_get_intermediate_size( $id, 'large' ) : false;
		$m  = $id ? wp_get_attachment_metadata( $id ) : false;
		if ( $c && ! empty( $c['url'] ) && 1024 === (int) $c['width'] && ! empty( $m['width'] ) && $m['width'] > 1024 ) {
			$s = esc_url( $c['url'] ) . ' 1024w, ' . esc_url( $url ) . ' ' . (int) $m['width'] . 'w';
		}
		set_transient( $clave, $s, MONTH_IN_SECONDS );
	}
	return $s;
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular() || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		$nuevo = preg_replace_callback(
			'~(<div class="raf-hero-image">\s*)(<img\b[^>]*>)~',
			function ( $m ) {
				if ( false !== strpos( $m[2], 'srcset' ) || ! preg_match( '~\ssrc="([^"]+/wp-content/uploads/[^"]+)"~', $m[2], $u ) ) {
					return $m[0];
				}
				$s = raflig_srcset( $u[1] );
				return $s ? $m[1] . str_replace( '<img', '<img srcset="' . $s . '" sizes="(max-width:767px) 340px, 1056px"', $m[2] ) : $m[0];
			},
			$html,
			1
		);
		return null === $nuevo ? $html : $nuevo;
	},
	9999
);

function raflig_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'raflig_vaciar_cache' );
register_deactivation_hook( __FILE__, 'raflig_vaciar_cache' );
