<?php
/**
 * Plugin Name: RAF Fotos (fotos de producto sin copias)
 * Description: Las normas de Amazon Afiliados no dejan guardar sus fotos. Este plugin cambia, al mostrar la página, cada foto de producto guardada por la que da la API de Amazon ese día (con enlace a su ficha) o por una foto propia. No modifica los artículos: al desactivarlo la web vuelve a ser la de antes.
 * Version: 1.1.0
 * Requires PHP: 7.4
 * Author: Recetas de Airfryer
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const RAFF_ETIQUETA = 'freidoras002-21';
const RAFF_DATOS    = 'https://raw.githubusercontent.com/vicjordan23/tesla-telegram/main/ofertas_recetas.json';
const RAFF_SUBIDAS  = 'https://recetasdeairfryer.com/wp-content/uploads/';
const RAFF_HORA     = 9; // Hora de Madrid a la que se piden cada día las fotos a Amazon.

require_once __DIR__ . '/archivos.php';

function raff_mapa() {
	static $mapa = null;
	if ( null === $mapa ) {
		$mapa = require __DIR__ . '/datos.php';
	}
	return $mapa;
}

/** Fotos propias por tipo de producto (ya estaban en la web). Cada archivo usa siempre la misma. */
function raff_propia( $tipo, $clave ) {
	$fotos = raff_propias();
	$de    = $fotos[ $tipo ] ?? $fotos['una'];
	return RAFF_SUBIDAS . $de[ crc32( $clave ) % count( $de ) ];
}

function raff_propias() {
	$g = '2026/12/media-generation-foto-hiperrealista-para-la-ima-0-';
	return array(
		'una'        => array( $g . '18fbea77-1b24-4ae3-b141-6ac056b46bd8-1024x576.webp', $g . '488b5d68-9e52-4045-9425-741bd40549dc-1024x768.webp', $g . 'd7845dc8-bfa0-4cf7-a1c7-1c1fcda4ff76-1024x768.webp', $g . '66f092ae-e7f4-42b8-a559-95817e1b88ea-1024x768.webp', $g . 'cf9120b1-bfab-436f-bb8c-99b62271a8ed-1024x576.webp', $g . 'b98e97bf-46db-4061-870a-53738ea714af-1024x768.webp', '2026/10/guia-freidora-una-cesta-grande-salmon-verduras-1024x572.jpg' ),
		'doble'      => array( $g . '74dc0199-f753-468d-92f6-94770f6302f8-1024x576.webp', '2026/10/guia-freidora-doble-cesta-alitas-patatas-1024x572.jpg' ),
		'vertical'   => array( '2026/10/guia-freidora-vertical-cocina-pequena-1024x572.jpg', '2026/10/guia-freidora-doble-cesta-horizontal-vs-vertical-1024x572.jpg' ),
		'horno'      => array( $g . '18d96bbd-9974-4e49-887e-bc43ae224141-1024x768.webp' ),
		'libro'      => array( $g . 'f8a79749-975c-46f5-b712-6d0b90455b8f-1024x576.webp' ),
		'accesorio'  => array( $g . '1801c25e-e752-496b-b6d8-e584c4dfebf6-1024x683.webp', $g . '65599364-f112-436b-a3c3-8bdd89670e99-1024x683.webp' ),
		'termometro' => array( $g . 'a030e74b-cd90-4b7c-b73d-866677ad379c-1024x683.webp' ),
		'cocina'     => array( $g . 'acb30c4a-7d5a-40fa-82a9-3bd25c86594b-1024x487.webp' ),
	);
}

/** ¿Es una de las fotos propias de arriba? */
function raff_es_propia( $url ) {
	return in_array( str_replace( RAFF_SUBIDAS, '', $url ), array_merge( ...array_values( raff_propias() ) ), true );
}

/** Hasta cuándo se pueden usar las fotos pedidas el día $f: 24 horas. */
function raff_caduca( $f ) {
	$d = DateTimeImmutable::createFromFormat( 'Y-m-d H:i:s', $f . ' ' . RAFF_HORA . ':00:00', wp_timezone() );
	return $d ? $d->getTimestamp() + DAY_IN_SECONDS : 0;
}

/** ASIN => direcciones de sus fotos en Amazon; vacío si tienen más de 24 horas. Aquí solo se guardan direcciones. */
function raff_vivas() {
	static $vivas = null;
	if ( null !== $vivas ) {
		return $vivas;
	}
	$d = get_transient( 'raff_datos' );
	if ( ! is_array( $d ) ) {
		$d    = array( 'f' => '', 'p' => array() );
		$r    = wp_remote_get( RAFF_DATOS, array( 'timeout' => 4 ) );
		$json = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( isset( $json['f'], $json['productos'] ) && is_array( $json['productos'] ) ) {
			$d['f'] = (string) $json['f'];
			foreach ( $json['productos'] as $x ) {
				if ( ! empty( $x['a'] ) && ! empty( $x['img'] ) ) {
					$d['p'][ $x['a'] ] = array( $x['img'] );
				}
			}
			foreach ( (array) ( $json['fotos'] ?? array() ) as $asin => $fotos ) {
				$d['p'][ $asin ] = array_values( (array) $fotos );
			}
		}
		set_transient( 'raff_datos', $d, 10 * MINUTE_IN_SECONDS );
	}
	$GLOBALS['raff_caduca'] = raff_caduca( $d['f'] );
	$vivas                  = time() < $GLOBALS['raff_caduca'] ? $d['p'] : array();
	return $vivas;
}

/** Clave del mapa a partir de la dirección de una imagen (con cualquier medida), o '' si no es una foto de producto. */
function raff_clave( $url ) {
	$url = str_replace( '\\', '', html_entity_decode( $url ) );
	if ( preg_match( '~wp-content/uploads/(\d{4}/\d\d/[^/?#]+?)(?:-scaled)?(?:-\d+x\d+)?\.(?:jpe?g|png|webp|avif)(?:\.(?:webp|avif))?(?:[?#].*)?$~i', $url, $m ) ) {
		$clave = rawurldecode( $m[1] );
	} elseif ( preg_match( '~media-amazon\.com/images/I/([^./]+)~', $url, $m ) ) {
		$clave = 'AMZ/' . rawurldecode( $m[1] );
	} else {
		return '';
	}
	return isset( raff_mapa()[ $clave ] ) ? $clave : '';
}

function raff_atributo( $etiqueta, $nombre ) {
	return preg_match( '~\s' . $nombre . '\s*=\s*(["\'])(.*?)\1~is', $etiqueta, $m ) ? $m[2] : '';
}

/** La misma etiqueta <img> con otra foto. */
function raff_img( $img, $src, $viva ) {
	$img = preg_replace( '~\s(?:src|srcset|sizes|data-src|data-srcset|width|height)\s*=\s*(["\']).*?\1~is', '', $img );
	if ( $viva ) {
		$img   = preg_replace( '~\sstyle\s*=\s*(["\']).*?\1~is', '', $img );
		$otros = ' width="500" height="500" style="object-fit:contain;background:#fff"';
	} else {
		$img   = preg_replace( '~\salt\s*=\s*(["\'])(?!Imagen ilustrativa)~i', ' alt=$1Imagen ilustrativa: ', $img );
		$otros = ' data-raff="propia"';
	}
	return preg_replace( '~^<img~i', '<img src="' . esc_url( $src ) . '"' . $otros, $img );
}

/** Foto de Amazon para un archivo. En una página, cada archivo distinto del mismo producto usa la foto siguiente. */
function raff_viva( $asin, $clave, &$vistas ) {
	$fotos = raff_vivas()[ $asin ] ?? array();
	if ( ! $fotos ) {
		return '';
	}
	if ( ! isset( $vistas[ $asin ][ $clave ] ) ) {
		$vistas[ $asin ][ $clave ] = count( $vistas[ $asin ] ?? array() );
	}
	return $fotos[ $vistas[ $asin ][ $clave ] ] ?? '';
}

function raff_pagina( $html ) {
	if ( ! is_string( $html ) || ( false === strpos( $html, 'uploads' ) && false === strpos( $html, 'media-amazon' ) ) ) {
		return $html;
	}
	$sigue = static function ( $nuevo, $viejo ) {
		return is_string( $nuevo ) ? $nuevo : $viejo; // Si la expresión falla, se queda como estaba.
	};
	$mapa  = raff_mapa();
	$dato  = static function ( $clave ) use ( $mapa ) {
		return isset( $mapa[ $clave ] ) ? explode( '|', $mapa[ $clave ] ) : array( substr( $clave, 5 ), '' );
	};
	// Los artículos automáticos ya llevan una foto propia y dicen de qué producto es con data-raf-foto="ASIN".
	$de     = static function ( $img ) {
		$asin = raff_atributo( $img, 'data-raf-foto' );
		return preg_match( '~^[A-Z0-9]{10}$~', $asin ) ? 'ASIN/' . $asin : raff_clave( raff_atributo( $img, 'src' ) );
	};
	$propia = static function ( $img, $clave ) use ( $dato ) {
		if ( 0 === strpos( $clave, 'ASIN/' ) ) {
			return preg_replace( '~^<img~i', '<img data-raff="propia"', $img );
		}
		return raff_img( $img, raff_propia( $dato( $clave )[1], $clave ), false );
	};

	if ( ! is_feed() ) {
		// Cabecera del artículo: lleva el título encima, así que siempre foto propia. Sin «raf-hero-real» la web pone sola «Imagen ilustrativa».
		$html = $sigue(
			preg_replace_callback(
				'~<div class="raf-hero-image[^"]*">\s*(<img\b[^>]*>)~i',
				static function ( $m ) use ( $propia, $de ) {
					$clave = $de( $m[1] );
					return $clave ? '<div class="raf-hero-image">' . $propia( $m[1], $clave ) : $m[0];
				},
				$html
			),
			$html
		);

		$vistas = array();
		$ficha  = static function ( $asin ) {
			return 'https://www.amazon.es/dp/' . $asin . '?tag=' . RAFF_ETIQUETA;
		};
		$html   = $sigue(
			preg_replace_callback(
				'~<(script|style|noscript)\b.*?</\1>(*SKIP)(*F)|<a\b([^>]*)>((?:(?!</a>).)*)</a>|<img\b[^>]*>~is',
				static function ( $m ) use ( &$vistas, $dato, $de, $propia, $ficha ) {
					if ( 0 === stripos( $m[0], '<img' ) ) {
						$clave = $de( $m[0] );
						if ( ! $clave ) {
							return $m[0];
						}
						$asin = $dato( $clave )[0];
						$viva = $asin ? raff_viva( $asin, $clave, $vistas ) : '';
						if ( $viva ) {
							return '<a class="raff-foto" href="' . $ficha( $asin ) . '" target="_blank" rel="nofollow sponsored noopener" data-asin="' . $asin . '" data-pos="foto">' . raff_img( $m[0], $viva, true ) . '</a>';
						}
						// Una segunda foto que Amazon no da sobra: la propia ya sale en la primera.
						return ( $vistas[ $asin ][ $clave ] ?? 0 ) > 0 ? '<!--raff-sobra-->' : $propia( $m[0], $clave );
					}
					if ( false === stripos( $m[3], '<img' ) ) {
						return $m[0];
					}
					$href   = html_entity_decode( raff_atributo( $m[2], 'href' ) );
					$amazon = preg_match( '~amazon\.es/.*?(?:dp|product)/([A-Z0-9]{10})~', $href, $x ) ? $x[1] : '';
					$sola   = '' === trim( preg_replace( '~<img\b[^>]*>|<!--.*?-->~is', '', $m[3], 1 ) );
					$nueva  = '';
					$dentro = preg_replace_callback(
						'~<img\b[^>]*>~i',
						static function ( $i ) use ( &$vistas, &$nueva, $dato, $de, $propia, $amazon, $sola ) {
							$clave = $de( $i[0] );
							if ( ! $clave ) {
								return $i[0];
							}
							$asin = $amazon ? $amazon : ( $sola ? $dato( $clave )[0] : '' );
							$viva = $asin ? raff_viva( $asin, $clave, $vistas ) : '';
							if ( ! $viva ) {
								return $propia( $i[0], $clave );
							}
							$nueva = $asin;
							return raff_img( $i[0], $viva, true );
						},
						$m[3]
					);
					$abre = $m[2];
					if ( $nueva && ! $amazon ) {
						// La foto era un enlace a otra página de la web: las fotos de Amazon solo pueden llevar a su ficha.
						$abre = preg_replace( '~\s(?:href|target|rel)\s*=\s*(["\']).*?\1~is', '', $abre )
							. ' href="' . $ficha( $nueva ) . '" target="_blank" rel="nofollow sponsored noopener" title="Ver en Amazon" data-asin="' . $nueva . '" data-pos="foto"';
					}
					return '<a' . $abre . '>' . $dentro . '</a>';
				},
				$html
			),
			$html
		);

		// Pies de foto y marcos vacíos.
		$html = $sigue(
			preg_replace_callback(
				'~<figure\b[^>]*>(?:(?!</figure>).)*</figure>~is',
				static function ( $m ) {
					if ( false !== strpos( $m[0], '<!--raff-sobra-->' ) && false === stripos( $m[0], '<img' ) ) {
						return '';
					}
					if ( false === strpos( $m[0], 'data-raff="propia"' ) ) {
						return false === strpos( $m[0], 'class="raff-foto"' ) ? $m[0]
							: str_replace( '<figcaption>Imagen ilustrativa: no es el modelo exacto</figcaption>', '<figcaption>Foto del producto en Amazon.es</figcaption>', $m[0] );
					}
					$pie = '<figcaption>Imagen ilustrativa: no es el modelo exacto</figcaption>';
					return false === stripos( $m[0], '<figcaption' )
						? str_ireplace( '</figure>', $pie . '</figure>', $m[0] )
						: preg_replace( '~<figcaption\b[^>]*>.*?</figcaption>~is', $pie, $m[0] );
				},
				$html
			),
			$html
		);
	}

	// Foto que leen Google Discover y las redes: la propia a tamaño completo (Google pide 1200 px de ancho o más).
	$grande = static function ( $m ) use ( $dato ) {
		return preg_replace_callback(
			'~https?:(\\\\?/)\\\\?/(?:www\.)?recetasdeairfryer\.com\\\\?/wp-content\\\\?/uploads\\\\?/\d{4}\\\\?/\d\d\\\\?/[^"\'\s()<>?&,/\\\\]+~i',
			static function ( $u ) use ( $dato ) {
				$clave = raff_clave( $u[0] );
				$url   = $clave ? raff_propia( $dato( $clave )[1], $clave ) : str_replace( '\\', '', $u[0] );
				return raff_es_propia( $url ) ? str_replace( '/', $u[1], preg_replace( '~-\d+x\d+(?=\.\w+$)~', '', $url ) ) : $u[0];
			},
			$m[0]
		) ?? $m[0];
	};
	$antes  = $html;
	$html   = $sigue( preg_replace_callback( '~<meta (?:property="og:image(?::secure_url)?"|name="twitter:image")[^>]*>|<script type="application/ld\+json"[^>]*>.*?</script>~is', $grande, $html ), $html );

	// Lo que queda (Facebook, Google, fondos, canales RSS): foto propia, con las mismas barras que tuviera.
	$cambiado = $antes !== $html;
	$html     = $sigue(
		preg_replace_callback(
			'~https?:(\\\\?/)\\\\?/(?:www\.)?recetasdeairfryer\.com\\\\?/wp-content\\\\?/uploads\\\\?/\d{4}\\\\?/\d\d\\\\?/[^"\'\s()<>?&,/\\\\]+~i',
			static function ( $m ) use ( $dato, &$cambiado ) {
				$clave = raff_clave( $m[0] );
				if ( ! $clave ) {
					return $m[0];
				}
				$cambiado = true;
				return str_replace( '/', $m[1], raff_propia( $dato( $clave )[1], $clave ) );
			},
			$html
		),
		$html
	);
	$html = $sigue(
		preg_replace_callback(
			'~https?%3A%2F%2F(?:www\.)?recetasdeairfryer\.com%2Fwp-content%2Fuploads%2F[^"\'\s&<>]+~i',
			static function ( $m ) use ( $dato ) {
				$clave = raff_clave( rawurldecode( $m[0] ) );
				return $clave ? rawurlencode( raff_propia( $dato( $clave )[1], $clave ) ) : $m[0];
			},
			$html
		),
		$html
	);
	if ( false !== strpos( $html, 'data-raff="propia"' ) ) { // Rótulo en las tarjetas de los listados.
		$css  = '<style>a:has(>img[data-raff]){position:relative}a:has(>img[data-raff])::after{content:"Imagen ilustrativa";position:absolute;right:6px;top:6px;font:600 10px/1 Inter,Arial,sans-serif;color:#fff;background:rgba(0,0,0,.55);padding:4px 7px;border-radius:999px;pointer-events:none}</style>';
		$html = $sigue( preg_replace( '~</head>~i', $css . '</head>', $html, 1 ), $html );
	}
	if ( $cambiado ) { // Medidas y tipo eran los de la foto vieja.
		$html = $sigue( preg_replace( '~<meta property="og:image:(?:width|height|type)"[^>]*>\s*~i', '', $html ), $html );
	}
	return $html;
}

add_action(
	'template_redirect',
	function () {
		// La página guardada en caché no puede enseñar una foto pedida hace más de 24 horas.
		$vivas = raff_vivas();
		do_action( 'litespeed_control_set_ttl', $vivas ? max( 60, min( 6 * HOUR_IN_SECONDS, $GLOBALS['raff_caduca'] - time() ) ) : 10 * MINUTE_IN_SECONDS );
		ob_start( 'raff_pagina' );
	},
	0
);

/** Cuando GitHub avisa de que hay datos nuevos, se vuelven a leer. */
add_filter(
	'rest_pre_dispatch',
	function ( $r, $servidor, $peticion ) {
		if ( '/raf2/v1/refrescar' === $peticion->get_route() ) {
			delete_transient( 'raff_datos' );
		}
		return $r;
	},
	10,
	3
);

/** Mapa del sitio de Rank Math: fuera las fotos de producto. */
add_filter(
	'rank_math/sitemap/urlimages',
	function ( $imagenes ) {
		return array_values(
			array_filter(
				(array) $imagenes,
				static function ( $i ) {
					return '' === raff_clave( $i['src'] ?? '' );
				}
			)
		);
	}
);

function raff_vaciar_cache() {
	delete_transient( 'raff_datos' );
	do_action( 'litespeed_purge_all' );
	if ( is_callable( array( '\RankMath\Sitemap\Cache', 'invalidate_storage' ) ) ) {
		\RankMath\Sitemap\Cache::invalidate_storage();
	}
}
register_activation_hook( __FILE__, 'raff_vaciar_cache' );
register_deactivation_hook( __FILE__, 'raff_vaciar_cache' );
