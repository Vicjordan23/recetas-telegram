<?php
/**
 * Plugin Name: RAF Secciones (títulos grandes y dietas en el menú)
 * Description: En la portada, cada sección sale en su propio recuadro de color con un título grande. En el menú lateral, dentro de «Recetas», añade las recetas para vegetarianos, veganos, celíacos, sin lactosa y sin huevo, y pinta los listados de esas páginas ([raf_dieta]). No modifica lo guardado: al desactivarlo, la portada y el menú vuelven a ser los de antes.
 * Version: 1.0.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFSEC_VERSION = '1.0.0';

/** Clave de la dieta => icono, nombre en el menú y página. Una entrada nueva entra en su lista con la etiqueta «dieta-<clave>». */
function rafsec_dietas() {
	return array(
		'vegetariana' => array( '🧀', 'Vegetarianas', 'recetas-vegetarianas-en-freidora-de-aire' ),
		'vegana'      => array( '🌱', 'Veganas', 'recetas-veganas-en-freidora-de-aire' ),
		'sin-gluten'  => array( '🌾', 'Sin gluten (celíacos)', 'recetas-sin-gluten-en-freidora-de-aire' ),
		'sin-lactosa' => array( '🥛', 'Sin lactosa', 'recetas-sin-lactosa-en-freidora-de-aire' ),
		'sin-huevo'   => array( '🥚', 'Sin huevo', 'recetas-sin-huevo-en-freidora-de-aire' ),
	);
}

/** Enlaces a las páginas de dietas que ya están publicadas. */
function rafsec_enlaces( $actual = '' ) {
	$html = '';
	foreach ( rafsec_dietas() as $clave => $d ) {
		$pagina = get_page_by_path( $d[2] );
		if ( $pagina && 'publish' === $pagina->post_status ) {
			$html .= '<a href="' . esc_url( get_permalink( $pagina ) ) . '"' . ( $clave === $actual ? ' aria-current="page"' : '' ) . '>' . $d[0] . ' ' . esc_html( $d[1] ) . '</a>';
		}
	}
	return $html;
}

/** Cambios sobre la página ya montada: el menú y los títulos los pinta RAF Chollo. Si algo no se encuentra, se deja igual. */
function rafsec_pagina( $html ) {
	$lado = strpos( $html, '<aside class="raf2 raf2-lado"' );
	if ( false !== $lado ) {
		$todas   = strpos( $html, '<a href="' . home_url( '/todas-las-recetas/' ) . '">📋', $lado );
		$fin     = strpos( $html, '</aside>', $lado );
		$enlaces = $GLOBALS['rafsec_enlaces'] ?? '';
		if ( $enlaces && false !== $todas && $todas < $fin ) {
			$html = substr_replace( $html, '<div class="rafsec-dietas"><b>Dietas e intolerancias</b>' . $enlaces . '</div>', $todas, 0 );
		}
	}
	if ( ! empty( $GLOBALS['rafsec_portada'] ) ) {
		$nuevo = preg_replace_callback(
			'~(<div class="raf2-h"><h2>)([^<]+)(</h2>)~u',
			function ( $m ) {
				$icono = '📋';
				$texto = trim( $m[2] );
				if ( preg_match( '/^([^\p{L}\p{N}\s¿¡]+)\s+(.+)$/u', $texto, $p ) ) {
					$icono = $p[1];
					$texto = $p[2];
				}
				return $m[1] . '<span class="rafsec-ico" aria-hidden="true">' . $icono . '</span><span>' . $texto . '</span>' . $m[3];
			},
			$html
		);
		$html = null === $nuevo ? $html : $nuevo;
	}
	return $html;
}

add_action(
	'template_redirect',
	function () {
		if ( is_admin() || is_feed() || is_robots() || is_trackback() || wp_doing_ajax() ) {
			return;
		}
		// El archivo de la etiqueta repetiría la página de la dieta.
		if ( is_tag() ) {
			$slug = (string) get_queried_object()->slug;
			$d    = rafsec_dietas()[ preg_replace( '/^dieta-/', '', $slug ) ] ?? null;
			if ( $d && 0 === strpos( $slug, 'dieta-' ) ) {
				wp_safe_redirect( home_url( '/' . $d[2] . '/' ), 301 );
				exit;
			}
		}
		// Se preparan antes: dentro del búfer no conviene consultar la base de datos.
		$GLOBALS['rafsec_enlaces'] = rafsec_enlaces();
		$GLOBALS['rafsec_portada'] = is_front_page();
		ob_start( 'rafsec_pagina' );
	},
	1
);

add_action(
	'wp_enqueue_scripts',
	function () {
		wp_enqueue_style( 'raf-secciones', plugins_url( 'secciones.css', __FILE__ ), array(), RAFSEC_VERSION );
	}
);

/** RAF Chollo reescribe con JavaScript el título de las ofertas (pone la fecha) y se lleva el icono: se vuelve a separar. */
add_action(
	'wp_footer',
	function () {
		if ( ! is_front_page() ) {
			return;
		}
		?>
<script>(function(){var h=document.querySelector('#ofertas .raf2-h h2');if(!h)return;function f(){if(h.querySelector('.rafsec-ico'))return;var t=h.textContent.trim(),i=t.indexOf(' ');if(i<1)return;var a=document.createElement('span'),b=document.createElement('span');a.className='rafsec-ico';a.setAttribute('aria-hidden','true');a.textContent=t.slice(0,i);b.textContent=t.slice(i+1);h.replaceChildren(a,b)}f();new MutationObserver(f).observe(h,{childList:true})})()</script>
		<?php
	},
	99
);

/** [raf_dieta tipo="sin-gluten" lista="nuevas|todas"]: «nuevas» = entradas con la etiqueta de la dieta; «todas» = las demás revisadas (listas.php). */
add_shortcode(
	'raf_dieta',
	function ( $a ) {
		$a      = shortcode_atts( array( 'tipo' => '', 'lista' => 'nuevas' ), $a );
		$dietas = rafsec_dietas();
		if ( ! isset( $dietas[ $a['tipo'] ] ) ) {
			return '';
		}
		if ( 'menu' === $a['lista'] ) {
			return '<nav class="rafsec-otras" aria-label="Otras dietas">' . rafsec_enlaces( $a['tipo'] ) . '</nav>';
		}
		$datos    = require __DIR__ . '/listas.php';
		$consulta = array( 'post_type' => 'post', 'post_status' => 'publish', 'no_found_rows' => true, 'ignore_sticky_posts' => true );
		if ( 'nuevas' === $a['lista'] ) {
			$consulta += array( 'posts_per_page' => 60, 'tag' => 'dieta-' . $a['tipo'], 'orderby' => 'date' );
		} else {
			$slugs = $datos['revisadas'][ $a['tipo'] ] ?? array();
			if ( ! $slugs ) {
				return '';
			}
			$consulta += array( 'posts_per_page' => count( $slugs ), 'post_name__in' => $slugs, 'orderby' => 'post_name__in' );
		}
		$li = '';
		foreach ( get_posts( $consulta ) as $p ) {
			$foto = get_the_post_thumbnail( $p, 'medium_large', array( 'loading' => 'lazy', 'alt' => '' ) );
			$nota = $datos['notas'][ $a['tipo'] ][ $p->post_name ] ?? ( $datos['tiempos'][ $p->post_name ] ?? '' );
			$t    = preg_replace( '/\s+(en|para|de)\s+(la\s+)?(freidora de aire|air ?fryer)\b.*$/iu', '', get_the_title( $p ) );
			$li  .= '<li><a href="' . esc_url( get_permalink( $p ) ) . '">' . $foto . '<span>' . esc_html( html_entity_decode( $t, ENT_QUOTES, 'UTF-8' ) ) . '</span>'
				. ( $nota ? '<small>' . esc_html( $nota ) . '</small>' : '<small></small>' ) . '</a></li>';
		}
		return $li ? '<ul class="rafsec-lista">' . $li . '</ul>' : '';
	}
);

/** Al activarlo, las páginas guardadas en caché llevarían todavía el diseño anterior. */
foreach ( array( 'activated_plugin', 'deactivated_plugin' ) as $rafsec_aviso ) {
	add_action(
		$rafsec_aviso,
		function ( $plugin ) {
			if ( plugin_basename( __FILE__ ) === $plugin ) {
				do_action( 'litespeed_purge_all' );
			}
		}
	);
}
