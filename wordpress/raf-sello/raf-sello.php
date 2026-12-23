<?php
/**
 * Plugin Name: RAF Sello (hora de los precios de Amazon)
 * Description: Amazon Afiliados pide la fecha y la hora junto a los precios y una declaración. Este plugin las añade al mostrar la página, encima de cada grupo de tarjetas con precio y en el pie. También cambia la cuenta atrás de las ofertas por «Ofertas revisadas hoy». No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.1.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFH_DATOS = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';

/** Fecha, hora (puede faltar) y precio en céntimos de cada ASIN, tal como los dio Amazon. */
function rafh_datos() {
	$d = get_transient( 'rafh_datos' );
	if ( ! is_array( $d ) ) {
		$d    = array( 'f' => '', 'h' => '', 'p' => array() );
		$r    = wp_remote_get( RAFH_DATOS, array( 'timeout' => 4 ) );
		$json = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $json['f'], $json['productos'] ) && is_array( $json['productos'] ) ) {
			$d['f'] = (string) $json['f'];
			$d['h'] = (string) ( $json['h'] ?? '' );
			foreach ( $json['productos'] as $x ) {
				if ( isset( $x['a'], $x['p'] ) ) {
					$d['p'][ $x['a'] ] = (int) $x['p'];
				}
			}
		}
		// GitHub sirve una copia de hasta 5 minutos: si los datos aún son de ayer, se vuelve a mirar pronto.
		set_transient( 'rafh_datos', $d, wp_date( 'Y-m-d' ) === $d['f'] ? HOUR_IN_SECONDS : 5 * MINUTE_IN_SECONDS );
	}
	return $d;
}

/** «23/12/2026 a las 9:04 (hora peninsular)», o vacío si los datos no traen una fecha válida. */
function rafh_cuando( $d ) {
	if ( ! preg_match( '~^(\d{4})-(\d\d)-(\d\d)$~', $d['f'], $m ) ) {
		return '';
	}
	$hora = preg_match( '~^\d{1,2}:\d\d$~', $d['h'] ) ? " a las {$d['h']} (hora peninsular)" : '';
	return "$m[3]/$m[2]/$m[1]$hora";
}

/** ¿Todos los precios de este trozo son los de los datos? Si alguno no cuadra, no se le pone una hora que no es la suya. */
function rafh_cuadran( $trozo, $precios ) {
	preg_match_all( '~/dp/(\w{10})(?:(?!</a>).)*?class="raf2-precio"><b>([\d.]+),(\d\d)~s', $trozo, $m, PREG_SET_ORDER );
	foreach ( $m as $x ) {
		if ( (int) ( str_replace( '.', '', $x[2] ) . $x[3] ) !== ( $precios[ $x[1] ] ?? -1 ) ) {
			return false;
		}
	}
	return (bool) $m;
}

/** Añade el sello encima de cada grupo de tarjetas con precio y la declaración de Amazon en el pie. */
function rafh_pagina( $html, $d ) {
	$trozos = explode( '<div class="raf2-grid">', $html );
	$cuando = rafh_cuando( $d );
	$salida = array_shift( $trozos );
	$hay    = false;
	foreach ( $trozos as $t ) {
		if ( false !== strpos( $t, 'class="raf2-precio"><b>' ) ) {
			$hay     = true;
			$texto   = $cuando && rafh_cuadran( $t, $d['p'] ) ? "Precios de Amazon.es del $cuando." : 'Precios de Amazon.es; pueden haber cambiado.';
			$salida .= '<p class="raf-sello" style="margin:0 0 8px;font-size:12px;line-height:1.4;color:#6b6560">' . $texto . ' <a href="#aviso-precios" style="color:inherit;text-decoration:underline">Detalles</a></p>';
		}
		$salida .= '<div class="raf2-grid">' . $t;
	}
	$fin = strripos( $salida, '</footer>' );
	if ( ! $hay || false === $fin ) {
		return $html;
	}
	$aviso = '<p id="aviso-precios" style="max-width:900px;margin:0 auto;padding:12px 16px;font-size:12px;line-height:1.5;text-align:center;scroll-margin-top:90px">Los precios y la disponibilidad del producto son precisos en la fecha y hora indicadas y están sujetos a cambios. Se aplicará a la compra el precio y la disponibilidad que aparezcan en Amazon.es en el momento de la compra.</p>';
	return substr_replace( $salida, $aviso, $fin, 0 );
}

/**
 * RAF Chollo pone «solo valen hoy · terminan en» con una cuenta atrás, pero Amazon no asegura que las ofertas acaben hoy.
 * El texto servido lleva la fecha, porque la página puede quedar en caché; su script pone «hoy» solo si los datos son de hoy.
 */
function rafh_sin_cuenta_atras( $html ) {
	$cambios = array(
		'~⏱ Ofertas de HOY \((\d\d/\d\d)\): solo valen hoy · terminan en <b class="raf2-cuenta">[^<]*</b>~u' => '✅ Ofertas revisadas el $1',
		'~p\.innerHTML\s*=\s*\'⏱ Ofertas de HOY[^;}]*~u' => "p.textContent='✅ Ofertas revisadas hoy ('+dm+')'",
		'~(tic\(\);\s*)setInterval\(\s*tic\s*,\s*1000\s*\);~' => '$1',
	);
	return preg_replace( array_keys( $cambios ), array_values( $cambios ), $html ) ?? $html;
}

add_action(
	'template_redirect',
	function () {
		if ( is_feed() || is_robots() || is_trackback() ) {
			return;
		}
		ob_start(
			function ( $html ) {
				$html = rafh_sin_cuenta_atras( $html );
				return false === strpos( $html, 'class="raf2-precio"><b>' ) ? $html : rafh_pagina( $html, rafh_datos() );
			}
		);
	},
	1
);

/** Cuando GitHub avisa de que hay datos nuevos, se vuelven a leer. */
add_filter(
	'rest_pre_dispatch',
	function ( $r, $servidor, $peticion ) {
		if ( '/raf2/v1/refrescar' === $peticion->get_route() ) {
			delete_transient( 'rafh_datos' );
		}
		return $r;
	},
	10,
	3
);

function rafh_vaciar_cache() {
	delete_transient( 'rafh_datos' );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafh_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafh_vaciar_cache' );
