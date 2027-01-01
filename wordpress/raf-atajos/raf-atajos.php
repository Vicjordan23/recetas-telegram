<?php
/**
 * Plugin Name: RAF Atajos (del artículo al producto, sin rodeos)
 * Description: 1) En las guías con el primer botón de Amazon muy abajo, pone arriba los modelos de la propia guía. 2) Bajo un producto sin oferta en Amazon enseña uno parecido que sí la tiene. 3) Del 25 de diciembre al 31 de enero, ayuda a quien estrena freidora. 4) Las tablas anchas ya no se salen en el móvil. 5) Hasta el 31 de enero, la portada enlaza la guía de rebajas. 6) El aviso de enlaces de afiliado sale arriba, antes del primer enlace a Amazon. 7) En las guías con varios modelos, el botón dice cuál abre. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.2.2
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFAT_OFERTAS = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';
const RAFAT_AVISO   = '<p class="rafat-aviso" data-nosnippet>Esta página tiene enlaces de afiliado de Amazon: si compras desde ellos, la web gana una comisión y tú pagas lo mismo.</p>';
const RAFAT_MODELOS = 4; // Los que salen arriba en cada guía.

function rafat_datos() {
	static $d = null;
	if ( null === $d ) {
		$d = json_decode( (string) file_get_contents( __DIR__ . '/datos.json' ), true );
		$d = is_array( $d ) ? $d : array( 'modelos' => array(), 'guias' => array() );
	}
	return $d;
}

/** Productos con precio y stock en la última revisión: [asin => true], y cuándo fue. Vacío si no se sabe o es de hace más de un día. */
function rafat_ofertas() {
	static $o = null;
	if ( null !== $o ) {
		return $o;
	}
	$o = get_transient( 'rafat_ofertas' );
	if ( ! is_array( $o ) ) {
		$o = array( 'f' => '', 'a' => array() );
		$r = wp_remote_get( RAFAT_OFERTAS, array( 'timeout' => 4 ) );
		$j = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $j['f'], $j['productos'] ) && is_array( $j['productos'] ) ) {
			$o = array( 'f' => (string) $j['f'], 'a' => array_fill_keys( array_filter( array_column( $j['productos'], 'a' ) ), true ) );
		}
		set_transient( 'rafat_ofertas', $o, 10 * MINUTE_IN_SECONDS );
	}
	$dia = DateTimeImmutable::createFromFormat( '!Y-m-d', $o['f'], wp_timezone() );
	if ( ! $dia || time() - $dia->getTimestamp() > 2 * DAY_IN_SECONDS ) {
		$o = array( 'f' => '', 'a' => array() );
	}
	return $o;
}

function rafat_enlace( $asin, $etiqueta, $pos, $nombre ) {
	return '<a class="rafat-btn" href="https://www.amazon.es/dp/' . $asin . '?tag=' . $etiqueta . '" target="_blank" rel="nofollow sponsored noopener" data-pos="' . $pos . '" aria-label="' . esc_attr( 'Ver ' . $nombre . ' en Amazon' ) . '">Ver en Amazon</a>';
}

/** «6 L · doble cesta», sin repetir los litros si ya van en el nombre. */
function rafat_dato( $asin, $nombre ) {
	$m = rafat_datos()['modelos'][ $asin ] ?? null;
	if ( ! $m ) {
		return '';
	}
	$tipos = array(
		'una'   => 'una cesta',
		'doble' => 'doble cesta',
		'flex'  => 'cajón divisible',
		'horno' => 'tipo horno',
	);
	$dato  = array();
	if ( ! preg_match( '/\d\s*L\b/', $nombre ) ) {
		$dato[] = str_replace( '.', ',', (string) $m[1] ) . ' L';
	}
	if ( isset( $tipos[ $m[2] ] ) && ! preg_match( '/doble cesta|cajones|horno/i', $nombre ) ) {
		$dato[] = $tipos[ $m[2] ];
	}
	return implode( ' · ', $dato );
}

/** Recuadro de arriba: modelos de la propia guía, solo los que tienen oferta. */
function rafat_arriba( $html, $slug ) {
	$hay   = rafat_ofertas()['a'];
	$lista = array_filter(
		rafat_datos()['guias'][ $slug ] ?? array(),
		function ( $x ) use ( $hay, $html ) {
			return isset( $hay[ $x[0] ] ) && false !== strpos( $html, $x[0] );
		}
	);
	$hero  = strpos( $html, '<section class="raf-hero-modern' );
	$fin   = false === $hero ? false : strpos( $html, '</section>', $hero );
	if ( count( $lista ) < 2 || false === $fin ) {
		return $html;
	}
	$li = '';
	foreach ( array_slice( $lista, 0, RAFAT_MODELOS ) as $x ) {
		$dato = rafat_dato( $x[0], $x[1] );
		$li  .= '<li><span class="rafat-nom"><b>' . esc_html( $x[1] ) . '</b>' . ( $dato ? '<small>' . esc_html( $dato ) . '</small>' : '' ) . '</span>' . rafat_enlace( $x[0], 'freidorasguia-21', 'atajo-guia', $x[1] ) . '</li>';
	}
	$caja = '<aside class="rafat-caja" data-nosnippet aria-label="Modelos de esta guía"><p class="rafat-tit"><span class="rafat-ico" aria-hidden="true">🛒</span>De esta guía, en Amazon</p><ul>' . $li
		. '</ul><p class="rafat-pie">Enlaces de afiliado. Más abajo tienes para quién es cada uno.</p></aside>';
	return substr_replace( $html, $caja, $fin + strlen( '</section>' ), 0 );
}

/** El modelo con oferta más parecido: mismo tipo, litros cercanos y, a igualdad, la misma marca. */
function rafat_parecida( $asin ) {
	$todos = rafat_datos()['modelos'];
	$hay   = rafat_ofertas()['a'];
	if ( ! isset( $todos[ $asin ] ) ) {
		return null;
	}
	list( $nombre, $litros, $tipo ) = $todos[ $asin ];
	$marca = strtok( strtolower( $nombre ), ' ' );
	$mejor = null;
	$menos = INF;
	foreach ( $todos as $otro => $m ) {
		$dif = abs( $m[1] - $litros );
		if ( $otro === $asin || $m[2] !== $tipo || ! isset( $hay[ $otro ] ) || $dif > max( 1, $litros * 0.15 ) ) {
			continue;
		}
		$puntos = $dif + ( strtok( strtolower( $m[0] ), ' ' ) === $marca ? 0 : 0.6 );
		if ( $puntos < $menos ) {
			$menos = $puntos;
			$mejor = array( $otro, $m );
		}
	}
	return $mejor;
}

/** Bajo el botón de un producto sin oferta, una vez por página y producto. */
function rafat_sin_oferta( $html ) {
	$o = rafat_ofertas();
	if ( ! $o['a'] ) {
		return $html;
	}
	$vistos = array();
	$nuevo  = preg_replace_callback(
		'~<p class="raf-btn-wrap">\s*<a\b[^>]*amazon\.es/dp/([A-Z0-9]{10})[^>]*>.*?</a>\s*</p>~s',
		function ( $m ) use ( $o, &$vistos ) {
			if ( isset( $o['a'][ $m[1] ] ) || isset( $vistos[ $m[1] ] ) ) {
				return $m[0];
			}
			$vistos[ $m[1] ] = true;
			$otra            = rafat_parecida( $m[1] );
			if ( ! $otra ) {
				return $m[0];
			}
			list( $asin, $d ) = $otra;
			$dia              = gmdate( 'd/m', strtotime( $o['f'] ) );
			$dato             = rafat_dato( $asin, $d[0] );
			return $m[0] . '<aside class="rafat-caja rafat-otra" data-nosnippet><p>El ' . $dia . ' no vimos oferta de este modelo en Amazon. <b>De tamaño parecido y con oferta:</b></p><ul><li><span class="rafat-nom"><b><a href="'
				. esc_url( home_url( '/' . $d[3] . '/' ) ) . '">' . esc_html( $d[0] ) . '</a></b>' . ( $dato ? '<small>' . esc_html( $dato ) . '</small>' : '' ) . '</span>'
				. rafat_enlace( $asin, has_category( 'guias' ) ? 'freidorasguia-21' : 'freidorasresena-21', 'atajo-parecida', $d[0] ) . '</li></ul></aside>';
		},
		$html
	);
	return null === $nuevo ? $html : $nuevo;
}

/** Del 25 de diciembre al 31 de enero: quien estrena freidora busca una receta, no una guía. */
function rafat_es_estreno() {
	$d = (int) wp_date( 'nd' );
	return $d >= 1225 || $d <= 131;
}

function rafat_estreno() {
	$pasos = array(
		'me-han-regalado-una-freidora-de-aire-primera-semana' => array( '📅', 'La primera semana, día a día' ),
		'accesorios-primera-semana-freidora-de-aire'          => array( '🧰', 'Qué accesorios hacen falta y cuáles no' ),
		'tiempos-freidora-de-aire-por-marca-manuales'         => array( '⏱️', 'Los tiempos de tu marca' ),
	);
	$li    = '';
	foreach ( $pasos as $slug => $p ) {
		$li .= '<li><a href="' . esc_url( home_url( "/$slug/" ) ) . '"><span aria-hidden="true">' . $p[0] . '</span>' . $p[1] . '</a></li>';
	}
	return '<aside class="rafat-caja rafat-estreno" data-nosnippet aria-label="Ayuda para estrenar la freidora"><p class="rafat-tit"><span class="rafat-ico" aria-hidden="true">🎁</span>¿Estrenas freidora?</p><ul>' . $li . '</ul></aside>';
}

/** En recetas va detrás de los pasos, para no estorbar a quien está cocinando. */
function rafat_poner_estreno( $html ) {
	$pasos = strpos( $html, 'id="af-pasos"' );
	$fin   = false === $pasos ? false : strpos( $html, '</section>', $pasos );
	return false === $fin ? $html : substr_replace( $html, rafat_estreno(), $fin + strlen( '</section>' ), 0 );
}

/** Las tablas se deslizan dentro de su hueco en vez de ensanchar la página. */
function rafat_tablas( $html ) {
	$nuevo = preg_replace( '~<table\b.*?</table>~s', '<div class="rafat-tabla">$0</div>', $html );
	return null === $nuevo ? $html : $nuevo;
}

/** Hasta el 7 de enero de 2027 se miden los clics de estas guías: no se les cambia el botón. */
function rafat_congelada( $slug ) {
	return wp_date( 'Ymd' ) < '20270107' && preg_match( '~moulinex-vs-ninja|ninja-vs-cosori|empotrab|libros~', $slug );
}

/** En una guía con varios productos, «Ver en Amazon» pasa a «Ver Cosori TwinFry en Amazon». Con uno solo no hay duda y se queda igual. */
function rafat_botones( $html ) {
	$boton = '~(<a\b[^>]*\braf-amazon-btn\b[^>]*amazon\.es/dp/([A-Z0-9]{10})[^>]*>)\s*Ver en Amazon\s*</a>~';
	if ( ! preg_match_all( $boton, $html, $m ) || count( array_unique( $m[2] ) ) < 2 ) {
		return $html;
	}
	$nuevo = preg_replace_callback(
		$boton,
		function ( $x ) {
			$datos  = rafat_datos();
			$nombre = $datos['modelos'][ $x[2] ][0] ?? $datos['nombres'][ $x[2] ] ?? '';
			return '' !== $nombre ? $x[1] . 'Ver ' . esc_html( $nombre ) . ' en Amazon</a>' : $x[0];
		},
		$html
	);
	return null === $nuevo ? $html : $nuevo;
}

/** El aviso de afiliado tiene que verse antes del primer enlace, no al final del artículo. */
function rafat_aviso( $html ) {
	if ( ! preg_match( '~href="[^"]*(?:amazon\.|amzn\.)~', $html ) ) {
		return $html;
	}
	$aviso = RAFAT_AVISO;
	$hero  = strpos( $html, '<section class="raf-hero-modern' );
	$fin   = false === $hero ? false : strpos( $html, '</section>', $hero );
	return false === $fin ? $aviso . $html : substr_replace( $html, $aviso, $fin + strlen( '</section>' ), 0 );
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || is_front_page() || ! is_singular( array( 'post', 'page' ) ) || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		return rafat_aviso( has_category( 'guias' ) && ! rafat_congelada( get_post_field( 'post_name' ) ) ? rafat_botones( $html ) : $html );
	},
	9999 // Después de que los demás plugins pongan sus tarjetas.
);

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ) {
			return $html;
		}
		if ( ! has_category( array( 'guias', 'reviews' ) ) ) {
			return rafat_es_estreno() ? rafat_poner_estreno( $html ) : $html;
		}
		return rafat_arriba( rafat_sin_oferta( rafat_tablas( $html ) ), get_post_field( 'post_name' ) );
	},
	45
);

add_action(
	'wp_head',
	function () {
		if ( is_singular( array( 'post', 'page' ) ) ) {
			echo '<style id="raf-atajos">' . file_get_contents( __DIR__ . '/atajos.css' ) . '</style>'; // phpcs:ignore
		}
	},
	99
);

/** El aviso sale en toda la web. El de cookies va por encima del botón de subir, que tapaba «Rechazar» en el móvil. */
add_action(
	'wp_head',
	function () {
		echo '<style id="raf-atajos-aviso">.rafat-aviso{margin:10px 0 12px!important;padding:0 14px!important;font-size:13px!important;line-height:1.45!important;color:#6b5a56}#raf-cc{z-index:1000000!important}</style>';
	},
	99
);

/** Enlace de la portada a la guía de rebajas, solo mientras duran y si la guía está publicada. */
function rafat_rebajas() {
	if ( ! rafat_es_estreno() ) {
		return '';
	}
	$guia = get_page_by_path( 'rebajas-de-enero-freidoras-de-aire', OBJECT, 'post' );
	if ( ! $guia || 'publish' !== $guia->post_status ) {
		return '';
	}
	return '<a class="rafat-rebajas" href="' . esc_url( get_permalink( $guia ) ) . '"><span aria-hidden="true">🏷️</span><span><b>Rebajas de enero</b> Cuándo empiezan y cómo saber si el descuento es real</span><span aria-hidden="true">→</span></a>'
		. '<style>.raf2 a.rafat-rebajas{display:flex;align-items:center;gap:10px;min-height:48px;margin:0 0 14px;padding:8px 14px;border:2px solid #7c1d14;border-radius:14px;background:#fff;color:#2b2422!important;font-size:15px;line-height:1.3;text-decoration:none}.raf2 a.rafat-rebajas b{display:block;color:#7c1d14}.raf2 a.rafat-rebajas span:nth-child(2){flex:1}.raf2 a.rafat-rebajas:hover,.raf2 a.rafat-rebajas:focus-visible{background:#fbf1f0}</style>';
}

add_action(
	'template_redirect',
	function () {
		$enlace = is_front_page() && ! is_feed() ? RAFAT_AVISO . rafat_rebajas() : ''; // Antes del búfer: dentro no conviene consultar la base de datos.
		if ( $enlace ) {
			ob_start(
				function ( $html ) use ( $enlace ) {
					$ofertas = strpos( $html, '<div class="raf2-sec" id="ofertas"' );
					return false === $ofertas ? $html : substr_replace( $html, $enlace, $ofertas, 0 );
				}
			);
		}
	},
	2
);

/** Cuando GitHub avisa de que hay datos nuevos, se vuelven a leer. */
add_filter(
	'rest_pre_dispatch',
	function ( $r, $servidor, $peticion ) {
		if ( '/raf2/v1/refrescar' === $peticion->get_route() ) {
			delete_transient( 'rafat_ofertas' );
		}
		return $r;
	},
	10,
	3
);

function rafat_vaciar_cache() {
	delete_transient( 'rafat_ofertas' );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafat_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafat_vaciar_cache' );
