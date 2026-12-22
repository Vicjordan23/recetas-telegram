<?php
/** Contenido de la página del selector. Recibe $modelos. */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
$faq = array(
	'¿Qué capacidad necesito para dos personas?'      => 'Con 4 o 4,5 litros vais bien. Si recibís visitas a menudo o cocináis para dos días, mirad las de unos 6 litros.',
	'¿Y para una familia de cuatro?'                  => 'Entre 5,5 y 6,5 litros en una sola cesta, o unos 8 o 9 litros repartidos en dos cajones si queréis hacer dos platos a la vez.',
	'¿Me conviene doble cesta?'                       => 'Sí, si sueles hacer plato y guarnición juntos. Si lo tuyo son piezas grandes, como un pollo entero, mejor una cesta grande, un modelo con divisor o un horno de sobremesa.',
	'¿Cómo decide el test qué modelo recomendar?'     => 'Suma puntos por tamaño, formato, ancho y el extra que pidas, y descarta los que se pasan de tu presupuesto con el precio de Amazon.es de ese día. Ninguna marca paga por salir.',
	'¿Los enlaces a Amazon son de afiliado?'          => 'Sí. Si compras desde ellos, la web recibe una comisión y a ti te cuesta lo mismo.',
);
$json = array();
foreach ( $faq as $p => $r ) {
	$json[] = array( '@type' => 'Question', 'name' => $p, 'acceptedAnswer' => array( '@type' => 'Answer', 'text' => $r ) );
}
?>
<article class="af-recipe raf-modern-recipe raf-stock rafs-pagina">
<section class="raf-hero-modern">
<div class="raf-hero-image raf-hero-stock"><img decoding="async" src="<?php echo esc_url( RAFS_FOTO ); ?>" alt="Freidora de aire en la encimera de una cocina"><div class="raf-hero-overlay"></div>
<div class="raf-hero-content"><span class="raf-verified">TEST</span><h1 class="af-hero-title"><?php echo esc_html( RAFS_TITULO ); ?></h1><p class="raf-hero-subtitle">Cinco preguntas, un minuto y te digo cuál te encaja y qué pegas tiene.</p></div></div>
</section>
<div class="raf-layout"><main class="raf-main-content">
<section class="raf-section" id="sec-1"><?php echo rafs_selector( $modelos ); // phpcs:ignore -- escapado dentro. ?></section>
<section class="raf-section"><h2>Los <?php echo count( $modelos ); ?> modelos que compara</h2>
<p>Todos tienen su análisis en la web. Si uno está agotado, ese día no sale en el test.</p>
<?php echo rafs_tabla( $modelos ); // phpcs:ignore -- escapado dentro. ?></section>
<section class="raf-section"><h2>Si prefieres elegir por tu cuenta</h2>
<ul>
<li><a href="<?php echo esc_url( home_url( '/mejor-freidora-de-aire-para-2-personas/' ) ); ?>">Freidoras para dos personas</a> y <a href="<?php echo esc_url( home_url( '/mejores-freidoras-de-aire-grandes-para-familia/' ) ); ?>">grandes para familia</a>.</li>
<li><a href="<?php echo esc_url( home_url( '/mejores-freidoras-de-aire-de-doble-cesta/' ) ); ?>">Freidoras de doble cesta</a>, para hacer dos platos a la vez.</li>
<li><a href="<?php echo esc_url( home_url( '/mejores-freidoras-de-aire-baratas/' ) ); ?>">Freidoras baratas</a>, si manda el presupuesto.</li>
<li><a href="<?php echo esc_url( home_url( '/freidoras-de-aire-segun-la-ocu/' ) ); ?>">Qué dice la OCU</a> de las que ha probado.</li>
</ul></section>
<div class="raf-tip-modern"><div class="raf-tip-icon">💡</div><div><h3>Mide el hueco antes de comprar</h3><p>Mira el ancho, el fondo y la altura hasta el mueble de arriba. Deja también aire por detrás y sitio para sacar la cesta.</p></div></div>
<section class="raf-section"><h2>Preguntas frecuentes</h2><section class="af-faq raf-faq-modern">
<?php foreach ( $faq as $p => $r ) : ?>
<details class="af-faq-item"><summary><?php echo esc_html( $p ); ?></summary><p><?php echo esc_html( $r ); ?></p></details>
<?php endforeach; ?>
</section></section>
</main></div>
</article>
<script type="application/ld+json"><?php echo wp_json_encode( array( '@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => $json ) ); ?></script>
