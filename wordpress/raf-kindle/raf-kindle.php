<?php
/**
 * Plugin Name: RAF Kindle (prueba de Kindle Unlimited en los libros)
 * Description: En las guías y análisis de libros de recetas añade un recuadro con la prueba gratuita de Kindle Unlimited, con la etiqueta de afiliado. No modifica nada guardado: al desactivarlo desaparece.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFKIN_ETIQUETA = 'freidoras002-21';

/** Detrás de la primera tabla o, si no hay, de la segunda sección. */
function rafkin_montar( $html ) {
	$tabla = strpos( $html, '</table>' );
	$desde = false === $tabla ? strpos( $html, '</section>' ) : $tabla;
	$fin   = false === $desde ? false : strpos( $html, '</section>', $desde + 10 );
	if ( false === $fin ) {
		return $html;
	}
	$caja = '<div style="margin:24px 0;padding:18px 20px;border:1px solid #DFD2BD;border-radius:16px;background:#FFFAF0;color:#2B241C">'
		. '<p style="margin:0 0 4px;font-size:14px;color:#6B5D4B">Publicidad</p>'
		. '<p style="margin:0 0 8px;font-size:20px;font-weight:700">¿Prefieres leer las recetas en el móvil o la tablet?</p>'
		. '<p style="margin:0 0 14px">Con Kindle Unlimited lees los libros digitales de su catálogo por una cuota al mes, y Amazon suele dar un periodo de prueba gratis a los clientes nuevos. No entran todos los libros: busca antes el que te interesa. Si no quieres seguir, cancela antes de que acabe la prueba, porque después se cobra.</p>'
		. '<a href="' . esc_url( 'https://www.amazon.es/kindleunlimited?tag=' . RAFKIN_ETIQUETA ) . '" target="_blank" rel="nofollow sponsored noopener" data-pos="kindle-unlimited" style="display:inline-block;padding:12px 22px;border:2px solid #000;border-radius:99px;background:#FFA41C;color:#000!important;font-weight:700;text-decoration:none!important">Ver la prueba en Amazon</a></div>';
	return substr_replace( $html, $caja, $fin + strlen( '</section>' ), 0 );
}
add_filter(
	'the_content',
	fn( $html ) => is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() || ! preg_match( '~(^|-)libros?(-|$)~', get_post_field( 'post_name', get_queried_object_id() ) ) ? $html : rafkin_montar( $html ),
	PHP_INT_MAX
);

function rafkin_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafkin_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafkin_vaciar_cache' );
