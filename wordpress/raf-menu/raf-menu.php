<?php
/**
 * Plugin Name: RAF Menú (todo listo a la vez y qué cocino con lo que tengo)
 * Description: Dos herramientas con las recetas de la web: [raf_todo_a_la_vez] dice a qué hora empezar 2 o 3 platos para que salgan juntos y [raf_que_cocino] busca recetas por los ingredientes que hay en casa. Al desactivarlo no queda nada; pasa antes a borrador sus dos páginas.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFN_VERSION    = '1.0.0';
const RAFN_INDICE     = 'rafn_indice_1';
const RAFN_PAGINAS    = array(
	'que-cocino-con-lo-que-tengo'         => '🧺 ¿Qué cocino con lo que tengo?',
	'todo-listo-a-la-vez-freidora-de-aire' => '⏰ Todo listo a la vez',
);
const RAFN_CATEGORIAS = array( 'aperitivos-y-picoteo', 'carne', 'desayunos-y-meriendas', 'panes-y-masas', 'pescado-y-marisco', 'postres', 'verduras-y-vegetariano' );

function rafn_llano( $html ) {
	$t = html_entity_decode( wp_strip_all_tags( str_replace( '<', ' <', $html ) ), ENT_QUOTES, 'UTF-8' );
	return trim( preg_replace( '~\s+~u', ' ', $t ) );
}

function rafn_simple( $t ) {
	return strtolower( remove_accents( $t ) );
}

/** «20 min tapada + 5 destapada» → [25, 25]; null si no habla de minutos. Igual que sumar() de RAF Cocina. */
function rafn_sumar( $t ) {
	$t = preg_split( '~[(:,]~', $t )[0];
	if ( ! preg_match( '~\dmin|\bmin~i', $t ) || preg_match( '~\d\s*h\b|hora~i', $t ) ) {
		return null;
	}
	$a = 0;
	$b = 0;
	foreach ( explode( '+', $t ) as $x ) {
		if ( preg_match( '~(\d+)(?:\s*(?:-|–|a)\s*(\d+))?(?!\s*[°º\d])~u', $x, $m ) ) {
			$a += (int) $m[1];
			$b += (int) ( $m[2] ?? $m[1] );
		}
	}
	return $a ? array( $a, $b ) : null;
}

/** Datos de una receta a partir de su HTML; null si no es una receta con pasos y tiempo. */
function rafn_leer( $html ) {
	if ( false === strpos( $html, 'class="raf-step"' ) ) {
		return null;
	}
	$filas = array();
	preg_match_all( '~<div class="raf-info-item">.*?</div>\s*</div>~s', $html, $m );
	foreach ( $m[0] as $f ) {
		if ( preg_match( '~<small[^>]*>(.*?)</small>~s', $f, $a ) && preg_match( '~<strong[^>]*>(.*?)</strong>~s', $f, $b ) ) {
			$filas[] = array( rafn_simple( rafn_llano( $a[1] ) ), rafn_llano( $b[1] ) );
		}
	}
	if ( preg_match( '~raf-temperature-card.*?</table>~s', $html, $m ) && preg_match_all( '~<th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>~s', $m[0], $t, PREG_SET_ORDER ) ) {
		foreach ( $t as $f ) {
			$filas[] = array( rafn_simple( rafn_llano( $f[1] ) ), rafn_llano( $f[2] ) );
		}
	}
	$min  = 0;
	$max  = 0;
	$prep = 0;
	$temp = 0;
	foreach ( array( '~^coccion~', '~^tiempo( de coccion| en (la )?freidora)?$~' ) as $re ) {
		foreach ( $filas as $f ) {
			$n = ! $min && preg_match( $re, $f[0] ) && ! preg_match( '~^\D*total~i', $f[1] ) ? rafn_sumar( $f[1] ) : null;
			if ( $n ) {
				list( $min, $max ) = $n;
			}
		}
	}
	foreach ( $filas as $f ) {
		if ( ! $prep && 0 === strpos( $f[0], 'preparacion' ) && preg_match( '~(\d+)\s*min~', $f[1], $n ) ) {
			$prep = (int) $n[1];
		}
		if ( ! $temp && preg_match( '~(\d{2,3})(?:\s*(?:-|–|a)\s*\d{2,3})?\s*[°º]~u', $f[1], $n ) ) {
			$temp = (int) $n[1];
		}
	}
	// Sin fila de cocción: el tiempo más largo de los pasos que nombran los grados o la freidora (igual que RAF Cocina).
	if ( ! $min ) {
		foreach ( array_slice( explode( 'class="raf-step"', $html ), 1 ) as $paso ) {
			$paso = rafn_llano( preg_split( '~</section>|<table|<h2~', $paso )[0] );
			if ( preg_match( '~[°º]|freidora~iu', $paso ) && preg_match_all( '~(\d+)(?:\s*(?:-|–|a|o|y)\s*(\d+))?\s*min~iu', $paso, $n, PREG_SET_ORDER ) ) {
				foreach ( $n as $x ) {
					if ( (int) $x[1] > $min && (int) $x[1] <= 120 ) {
						$min = (int) $x[1];
						$max = (int) ( $x[2] ?? $x[1] );
					}
				}
			}
		}
	}
	if ( ! $min ) {
		return null;
	}
	// Marinados, levados y reposos largos: el horario no los cuenta y hay que avisar.
	$antes = false;
	foreach ( array_slice( explode( 'class="raf-step"', $html ), 1 ) as $paso ) {
		$antes = $antes || preg_match( '~\d\s*(h\b|horas?)|(una|media|dos) horas?|toda la noche|marin(a|ad)|\blev(a|ad)(r|o)?\b~iu', rafn_llano( preg_split( '~</section>|<table|<h2~', $paso )[0] ) );
	}
	$tiene = array();
	if ( preg_match_all( '~raf-ingredient-card.*?</ul>~s', $html, $m ) ) {
		preg_match_all( '~<li[^>]*>(.*?)</li>~s', implode( '', $m[0] ), $li );
		foreach ( $li[1] as $linea ) {
			$linea = rafn_simple( rafn_llano( $linea ) );
			if ( preg_match( '~opcional|para (servir|acompanar|decorar)~', $linea ) ) {
				continue;
			}
			foreach ( rafn_ingredientes() as $clave => $i ) {
				if ( preg_match( '~' . $i[2] . '~', $linea ) ) {
					$tiene[ $clave ] = true;
				}
			}
		}
	}
	return array( 'min' => $min, 'max' => max( $min, $max ), 'prep' => $prep, 'temp' => $temp, 'antes' => $antes, 'ing' => array_keys( $tiene ) );
}

function rafn_ingredientes() {
	static $lista = null;
	if ( null === $lista ) {
		$lista = require __DIR__ . '/ingredientes.php';
	}
	return $lista;
}

/** Índice de todas las recetas; se guarda un día y se rehace al publicar o cambiar una entrada. */
function rafn_indice() {
	$indice = get_transient( RAFN_INDICE );
	if ( is_array( $indice ) ) {
		return $indice;
	}
	$indice = array();
	$pagina = 1;
	do {
		$q = new WP_Query(
			array(
				'post_type'           => 'post',
				'post_status'         => 'publish',
				'category_name'       => implode( ',', RAFN_CATEGORIAS ),
				'posts_per_page'      => 60,
				'paged'               => $pagina,
				'ignore_sticky_posts' => true,
			)
		);
		foreach ( $q->posts as $p ) {
			$r = rafn_leer( $p->post_content );
			if ( ! $r ) {
				continue;
			}
			$cat = array_values( array_intersect( RAFN_CATEGORIAS, wp_list_pluck( get_the_category( $p->ID ), 'slug' ) ) );
			$tit = preg_match( '~<h1[^>]*>(.*?)</h1>~s', $p->post_content, $m ) ? rafn_llano( $m[1] ) : rafn_llano( $p->post_title );
			$indice[] = array(
				trim( preg_replace( '~\s+(en|a la|para)\s+(la\s+)?(freidora( de aire)?|air ?fryer)\b.*$~iu', '', $tit ) ),
				str_replace( home_url( '/' ), '/', get_permalink( $p ) ),
				(string) get_the_post_thumbnail_url( $p, 'medium' ),
				array_search( $cat[0], RAFN_CATEGORIAS, true ),
				$r['min'],
				$r['max'],
				$r['prep'],
				$r['temp'],
				$r['ing'],
				$r['antes'] ? 1 : 0,
			);
		}
		++$pagina;
		wp_cache_flush_runtime();
	} while ( $pagina <= $q->max_num_pages );
	set_transient( RAFN_INDICE, $indice, DAY_IN_SECONDS );
	return $indice;
}
add_action(
	'save_post_post',
	function () {
		delete_transient( RAFN_INDICE );
	}
);

add_action(
	'rest_api_init',
	function () {
		register_rest_route(
			'raf-menu/v1',
			'/recetas',
			array(
				'methods'             => 'GET',
				'permission_callback' => '__return_true',
				'callback'            => function () {
					$ing = array();
					foreach ( rafn_ingredientes() as $k => $i ) {
						$ing[ $k ] = array( $i[0], $i[1], $i[3] );
					}
					$r = new WP_REST_Response( array( 'recetas' => rafn_indice(), 'ingredientes' => $ing ) );
					$r->header( 'Cache-Control', 'public, max-age=3600' );
					return $r;
				},
			)
		);
	}
);

function rafn_poner( $cual ) {
	wp_enqueue_style( 'raf-menu', plugins_url( 'menu.css', __FILE__ ), array(), RAFN_VERSION );
	wp_enqueue_script( 'raf-menu', plugins_url( 'menu.js', __FILE__ ), array(), RAFN_VERSION, true );
	return '<div class="rafn" data-rafn="' . $cual . '" data-api="' . esc_url( rest_url( 'raf-menu/v1/recetas' ) ) . '"><p class="rafn-carga">Cargando las recetas…</p><noscript><p>Hace falta JavaScript para usar esta herramienta.</p></noscript></div>';
}
add_shortcode(
	'raf_todo_a_la_vez',
	function () {
		return rafn_poner( 'vez' );
	}
);
add_shortcode(
	'raf_que_cocino',
	function () {
		return rafn_poner( 'cocino' );
	}
);

/** Enlaces a las dos páginas en el menú lateral que pinta RAF Chollo, dentro de «Ayuda»; si no encuentra el sitio, no toca nada. */
add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		$enlaces = '';
		foreach ( RAFN_PAGINAS as $slug => $nombre ) {
			$pagina = get_page_by_path( $slug );
			if ( $pagina && 'publish' === $pagina->post_status ) {
				$enlaces .= '<a href="' . esc_url( get_permalink( $pagina ) ) . '">' . $nombre . '</a>';
			}
		}
		if ( ! $enlaces ) {
			return;
		}
		ob_start(
			function ( $html ) use ( $enlaces ) {
				$lado = strpos( $html, '<aside class="raf2 raf2-lado"' );
				$sitio = false === $lado ? false : strpos( $html, '<p>Ayuda</p>', $lado );
				return false === $sitio || $sitio > strpos( $html, '</aside>', $lado ) ? $html : substr_replace( $html, $enlaces, $sitio + strlen( '<p>Ayuda</p>' ), 0 );
			}
		);
	},
	2
);

function rafn_vaciar() {
	delete_transient( RAFN_INDICE );
	do_action( 'litespeed_purge_all' );
}
register_activation_hook( __FILE__, 'rafn_vaciar' );
register_deactivation_hook( __FILE__, 'rafn_vaciar' );
