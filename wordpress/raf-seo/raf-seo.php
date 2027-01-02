<?php
/**
 * Plugin Name: RAF SEO (páginas parecidas y textos para Google)
 * Description: 1) Al final de cada receta, guía y análisis enlaza seis páginas parecidas, para que ninguna se quede sin enlaces. 2) Corrige el título y la descripción para Google de páginas que no recibían visitas. 3) Pone título e introducción a los listados de categoría. No modifica nada guardado: al desactivarlo la web queda como antes.
 * Version: 1.1.1
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFSEO_INDICE   = 'rafseo_indice_1';
const RAFSEO_GUIAS    = 31;
const RAFSEO_ANALISIS = 40;

/* ---------- Título y descripción ---------- */

/** Título (0) o descripción (1) propios de la página que se está viendo, o '' si no los tiene. */
function rafseo_texto( $cual ) {
	static $textos = null;
	if ( null === $textos ) {
		$textos = require __DIR__ . '/textos.php';
	}
	if ( is_category() ) {
		$clave = is_paged() ? '' : 'categoria:' . get_queried_object()->slug;
	} else {
		$clave = is_singular() ? get_post_field( 'post_name', get_queried_object_id() ) : '';
	}
	return $textos[ $clave ][ $cual ] ?? '';
}

foreach ( array( 'title', 'description' ) as $rafseo_n => $rafseo_campo ) {
	$rafseo_f = function ( $t ) use ( $rafseo_n ) {
		$nuevo = rafseo_texto( $rafseo_n );
		return $nuevo ? $nuevo : $t;
	};
	add_filter( "rank_math/frontend/$rafseo_campo", $rafseo_f, 20 );
	add_filter( "rank_math/opengraph/facebook/$rafseo_campo", $rafseo_f, 20 );
	add_filter( "rank_math/opengraph/twitter/$rafseo_campo", $rafseo_f, 20 );
}

/**
 * Costilla de ternera: los datos para Google que guarda Rank Math decían «costillar (short ribs)», una pieza que pide
 * una hora o más, y la receta es de tiras finas en 25-30 minutos.
 */
add_filter(
	'rank_math/json_ld',
	function ( $datos ) {
		if ( ! is_array( $datos ) || ! is_singular( 'post' ) || 'costilla-de-ternera-en-freidora-de-aire' !== get_post_field( 'post_name', get_queried_object_id() ) ) {
			return $datos;
		}
		foreach ( $datos as $k => $x ) {
			if ( is_array( $x ) && 'Recipe' === ( $x['@type'] ?? '' ) && is_array( $x['recipeIngredient'] ?? null ) ) {
				foreach ( $x['recipeIngredient'] as $i => $t ) {
					if ( false !== strpos( (string) $t, 'short ribs' ) ) {
						$datos[ $k ]['recipeIngredient'][ $i ] = 'Costilla de ternera en tiras finas';
					}
				}
			}
		}
		return $datos;
	},
	999
);

/* ---------- Título e introducción de las categorías ---------- */

add_action(
	'loop_start',
	function ( $consulta ) {
		static $hecho = false;
		if ( $hecho || ! $consulta->is_main_query() || ! is_category() || is_feed() ) {
			return;
		}
		$hecho = true;
		$c     = get_queried_object();
		$h1    = array(
			'guias'                  => 'Guías de freidora de aire',
			'reviews'                => 'Análisis de freidoras de aire',
			'aperitivos-y-picoteo'   => 'Aperitivos y picoteo en freidora de aire',
			'carne'                  => 'Recetas de carne en freidora de aire',
			'desayunos-y-meriendas'  => 'Desayunos y meriendas en freidora de aire',
			'panes-y-masas'          => 'Panes y masas en freidora de aire',
			'pescado-y-marisco'      => 'Pescado y marisco en freidora de aire',
			'postres'                => 'Postres en freidora de aire',
			'verduras-y-vegetariano' => 'Verduras y recetas vegetarianas en freidora de aire',
			'olla-lenta'             => 'Recetas en olla lenta',
			'ninja-creami'           => 'Recetas para Ninja Creami',
		);
		$intro = is_paged() ? '' : ( $c->description ? wp_kses_post( $c->description ) : esc_html( rafseo_texto( 1 ) ) );
		echo rafseo_css(); // phpcs:ignore
		echo '<header class="rafseo-cat"><h1>' . esc_html( $h1[ $c->slug ] ?? $c->name ) . '</h1>' . ( $intro ? '<p>' . $intro . '</p>' : '' ) . '</header>'; // phpcs:ignore
	}
);

/* ---------- Páginas parecidas ---------- */

/** Palabras que distinguen un título: sin las que salen en casi todos y sin plural. */
function rafseo_palabras( $titulo ) {
	static $fuera = null;
	if ( null === $fuera ) {
		$fuera = array_flip( explode( ' ', 'freidora aire airfryer fryer air para con sin que del los las una uno unos por como cual segun mas menos entre sus tus min minuto hora hacer receta casero casera caseros caseras facil crujiente jugoso jugosa jugosos rapido rapida mejor mejore analisi opinion opinione review ficha elegir comprar modelo guia tiempo temperatura litro vatio programa mitad vuelta punto paso cuanto queda quede salga cada desde hasta tambien 2026 2027' ) );
	}
	$t   = strtolower( remove_accents( html_entity_decode( $titulo, ENT_QUOTES, 'UTF-8' ) ) );
	$res = array();
	foreach ( preg_split( '/[^a-z0-9]+/', $t ) as $p ) {
		if ( strlen( $p ) < 3 || preg_match( '/^\d/', $p ) ) {
			continue;
		}
		$p = strlen( $p ) > 4 ? preg_replace( '/s$/', '', $p ) : $p;
		if ( ! isset( $fuera[ $p ] ) ) {
			$res[ $p ] = 1;
		}
	}
	return array_keys( $res );
}

/** Todas las entradas publicadas, por orden de dirección: id => [slug, título, tipo, categoría, palabras]. Se rehace al publicar. */
function rafseo_indice() {
	$ind = get_transient( RAFSEO_INDICE );
	if ( is_array( $ind ) ) {
		return $ind;
	}
	global $wpdb;
	$filas = $wpdb->get_results( // phpcs:ignore
		"SELECT p.ID, p.post_name, p.post_title, MIN(tt.term_id) AS cat
		FROM {$wpdb->posts} p
		JOIN {$wpdb->term_relationships} tr ON tr.object_id = p.ID
		JOIN {$wpdb->term_taxonomy} tt ON tt.term_taxonomy_id = tr.term_taxonomy_id AND tt.taxonomy = 'category' AND tt.term_id <> 21
		WHERE p.post_type = 'post' AND p.post_status = 'publish' AND p.post_password = ''
		GROUP BY p.ID ORDER BY p.post_name"
	);
	$fuera = function_exists( 'rafj_ids' ) ? array_flip( rafj_ids() ) : array();
	$ind   = array();
	foreach ( (array) $filas as $f ) {
		if ( isset( $fuera[ (int) $f->ID ] ) ) {
			continue;
		}
		$cat                 = (int) $f->cat;
		$tipo                = RAFSEO_GUIAS === $cat ? 'g' : ( RAFSEO_ANALISIS === $cat ? 'a' : 'r' );
		$ind[ (int) $f->ID ] = array( $f->post_name, $f->post_title, $tipo, $cat, rafseo_palabras( $f->post_title ) );
	}
	set_transient( RAFSEO_INDICE, $ind, $ind ? DAY_IN_SECONDS : 5 * MINUTE_IN_SECONDS );
	return $ind;
}

add_action(
	'transition_post_status',
	function ( $nuevo, $viejo, $p ) {
		if ( 'post' === $p->post_type && ( 'publish' === $nuevo || 'publish' === $viejo ) ) {
			delete_transient( RAFSEO_INDICE );
		}
	},
	10,
	3
);

/**
 * Seis ids parecidos. Los dos siguientes de su lista (por orden de dirección, en rueda) van siempre:
 * así cada página recibe como mínimo dos enlaces. El resto, las que más palabras raras comparten.
 */
function rafseo_parecidas( $id ) {
	$ind = rafseo_indice();
	if ( empty( $ind[ $id ] ) ) {
		return array();
	}
	list( , , $tipo, $cat, $mias ) = $ind[ $id ];

	$rueda = array();
	$veces = array();
	foreach ( $ind as $i => $x ) {
		if ( $x[2] === $tipo && ( 'r' !== $tipo || $x[3] === $cat ) ) {
			$rueda[] = $i;
		}
		foreach ( $x[4] as $p ) {
			$veces[ $p ] = ( $veces[ $p ] ?? 0 ) + 1;
		}
	}
	$n   = count( $rueda );
	$pos = array_search( $id, $rueda, true );
	$dos = array();
	for ( $k = 1; $k <= 2 && $k < $n; $k++ ) {
		$dos[] = $rueda[ ( $pos + $k ) % $n ];
	}

	$puntos = array();
	$mias   = array_flip( $mias );
	foreach ( $ind as $i => $x ) {
		// Las recetas enlazan recetas; guías y análisis se enlazan entre sí.
		if ( $i === $id || in_array( $i, $dos, true ) || ( 'r' === $tipo ) !== ( 'r' === $x[2] ) ) {
			continue;
		}
		$p = 0;
		foreach ( $x[4] as $w ) {
			if ( isset( $mias[ $w ] ) ) {
				$p += log( count( $ind ) / $veces[ $w ] );
			}
		}
		if ( $p > 0 ) {
			$puntos[ $i ] = $p / sqrt( 3 + count( $x[4] ) ) + ( $x[3] === $cat ? 0.3 : 0 );
		}
	}
	arsort( $puntos );
	$mejores = array_slice( array_keys( $puntos ), 0, 6 - count( $dos ) );
	for ( $k = 3; count( $mejores ) + count( $dos ) < 6 && $k < $n; $k++ ) {
		$i = $rueda[ ( $pos + $k ) % $n ];
		if ( ! in_array( $i, $mejores, true ) ) {
			$mejores[] = $i;
		}
	}
	return array_merge( $mejores, $dos );
}

function rafseo_css() {
	static $hecho = false;
	if ( $hecho ) {
		return '';
	}
	$hecho = true;
	return '<style>' . file_get_contents( __DIR__ . '/seo.css' ) . '</style>'; // phpcs:ignore
}

function rafseo_bloque( $id ) {
	$ids = rafseo_parecidas( $id );
	if ( ! $ids ) {
		return '';
	}
	$ind    = rafseo_indice();
	$titulo = array(
		'r' => 'Recetas parecidas',
		'g' => 'Sigue leyendo',
		'a' => 'Otros análisis y guías',
	);
	$li     = '';
	foreach ( $ids as $i ) {
		$li .= '<li><a href="' . esc_url( home_url( '/' . $ind[ $i ][0] . '/' ) ) . '">' . esc_html( $ind[ $i ][1] ) . '</a></li>';
	}
	return rafseo_css() . '<nav class="rafseo" aria-label="' . esc_attr( $titulo[ $ind[ $id ][2] ] ) . '"><p class="rafseo-t">' . esc_html( $titulo[ $ind[ $id ][2] ] ) . '</p><ul>' . $li . '</ul></nav>';
}

add_filter(
	'the_content',
	function ( $html ) {
		if ( is_admin() || is_feed() || ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() || get_the_ID() !== get_queried_object_id() || false !== strpos( $html, 'class="rafseo"' ) ) {
			return $html;
		}
		$bloque = rafseo_bloque( get_the_ID() );
		$antes  = strrpos( $html, '<p class="raf-note raf-affiliate-notice"' );
		return false === $antes ? $html . $bloque : substr_replace( $html, $bloque, $antes, 0 );
	},
	120
);

/** Al activar o desactivar se vacía la caché de LiteSpeed para que se vea al momento. */
function rafseo_vaciar_cache() {
	delete_transient( RAFSEO_INDICE );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafseo_vaciar_cache' );
register_deactivation_hook( __FILE__, 'rafseo_vaciar_cache' );
