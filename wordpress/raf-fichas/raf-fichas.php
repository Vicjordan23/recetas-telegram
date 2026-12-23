<?php
/**
 * Plugin Name: RAF Fichas (recuadros de las recetas con el estilo de la web)
 * Description: En las recetas, «Dato rápido de cocción», «Lo que dicen las fuentes» y las demás tablas salen con el granate, la letra y la cabecera de la portada. En el móvil, las tablas anchas se leen como fichas, sin arrastrar de lado. No modifica el contenido guardado: al desactivarlo vuelven los recuadros de antes.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFICH_VERSION = '1.0.0';

/** Recetas (categorías dentro de «Recetas») y artículos con «Dato rápido de cocción». */
function rafich_toca() {
	static $toca = null;
	if ( null !== $toca || ! did_action( 'wp' ) ) {
		return (bool) $toca;
	}
	$toca = false;
	if ( is_singular( 'post' ) ) {
		$post = get_queried_object_id();
		$toca = false !== strpos( (string) get_post_field( 'post_content', $post ), 'raf-temperature-card' );
		$raiz = get_category_by_slug( 'recetas' );
		foreach ( $raiz && ! $toca ? get_the_category( $post ) : array() as $cat ) {
			$toca = $toca || $cat->term_id === $raiz->term_id || cat_is_ancestor_of( $raiz, $cat );
		}
	}
	return $toca;
}

/** Separa el emoji inicial de un título para pintarlo en un círculo blanco. */
function rafich_titulo( $texto ) {
	$nuevo = preg_replace( '/^\s*([\x{203C}-\x{3299}\x{1F000}-\x{1FAFF}][\x{FE0F}\x{200D}\x{1F3FB}-\x{1F3FF}\x{2640}\x{2642}]*)\s*/u', '<span class="rafich-ico" aria-hidden="true">$1</span>', $texto );
	return null === $nuevo ? $texto : $nuevo;
}

/** Marca la fila de títulos y pone en cada celda el nombre de su columna, que es lo que se lee en el móvil. */
function rafich_tabla( $m ) {
	if ( ! preg_match_all( '/<tr\b[^>]*>.*?<\/tr>/is', $m[2], $filas ) ) {
		return $m[0];
	}
	preg_match_all( '/<(th|td)\b[^>]*>(.*?)<\/\1>/is', $filas[0][0], $c );
	$columnas = count( $c[0] );
	$cabecera = $columnas && ! in_array( 'td', array_map( 'strtolower', $c[1] ), true );
	$nombres  = $cabecera ? array_map( 'trim', array_map( 'wp_strip_all_tags', $c[2] ) ) : array();
	$n        = 0;
	$cuerpo   = preg_replace_callback(
		'/<tr\b([^>]*)>(.*?)<\/tr>/is',
		function ( $f ) use ( &$n, $cabecera, $nombres ) {
			if ( 1 === ++$n && $cabecera ) {
				return '<tr class="rafich-cab"' . preg_replace( '/\sclass="[^"]*"/i', '', $f[1] ) . '>' . $f[2] . '</tr>';
			}
			$i      = 0;
			$celdas = preg_replace_callback(
				'/<(th|td)\b/i',
				function ( $t ) use ( &$i, $nombres ) {
					$nombre = $nombres[ $i++ ] ?? '';
					return $t[0] . ( $i > 1 && '' !== $nombre ? ' data-col="' . esc_attr( $nombre ) . '"' : '' );
				},
				$f[2]
			);
			return '<tr' . $f[1] . '>' . $celdas . '</tr>';
		},
		$m[2]
	);
	$clase = 'rafich-tabla ' . ( $columnas > 2 ? 'rafich-ancha' : 'rafich-dos' );
	$attrs = preg_match( '/\sclass="/i', $m[1] ) ? preg_replace( '/\sclass="/i', ' class="' . $clase . ' ', $m[1], 1 ) : $m[1] . ' class="' . $clase . '"';
	return '<table' . $attrs . '>' . $cuerpo . '</table>';
}

function rafich_contenido( $html ) {
	$nuevo = preg_replace_callback( '/<table\b([^>]*)>(.*?)<\/table>/is', 'rafich_tabla', $html );
	// Título pegado a su tabla: pasa a ser la cabecera del recuadro.
	$nuevo = preg_replace_callback(
		'/<h2\b([^>]*)>((?:(?!<\/h2>).)*)<\/h2>(?=\s*<div class="(?:af-specs|raf-table-wrap)"[^>]*>\s*<table)/is',
		function ( $m ) {
			$attrs = preg_match( '/\sclass="/i', $m[1] ) ? preg_replace( '/\sclass="/i', ' class="rafich-t ', $m[1], 1 ) : $m[1] . ' class="rafich-t"';
			return '<h2' . $attrs . '>' . rafich_titulo( $m[2] ) . '</h2>';
		},
		(string) $nuevo
	);
	$nuevo = preg_replace_callback(
		'/(<div class="raf-temperature-card"[^>]*>\s*<h3\b[^>]*>)(.*?)(<\/h3>)/is',
		function ( $m ) {
			return $m[1] . rafich_titulo( $m[2] ) . $m[3];
		},
		(string) $nuevo
	);
	return $nuevo ? $nuevo : $html;
}

add_filter(
	'the_content',
	function ( $html ) {
		return rafich_toca() && in_the_loop() && is_main_query() ? rafich_contenido( $html ) : $html;
	},
	99
);

add_filter(
	'body_class',
	function ( $clases ) {
		if ( rafich_toca() ) {
			$clases[] = 'rafich';
		}
		return $clases;
	}
);

add_action(
	'wp_enqueue_scripts',
	function () {
		if ( rafich_toca() ) {
			wp_enqueue_style( 'raf-fichas', plugins_url( 'fichas.css', __FILE__ ), array(), RAFICH_VERSION );
		}
	}
);

/** La caché guarda las páginas enteras: al activar o quitar el plugin hay que vaciarla. */
function rafich_vaciar_cache() {
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafich_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafich_vaciar_cache' );
