<?php
/**
 * Modelos del selector. Solo datos comprobados en el análisis de la web o en la ficha de tiendas y fabricantes;
 * lo que no está claro se deja en false o 0 y el selector no lo afirma.
 *
 * tipo: una (una cesta), doble (dos cajones), flex (cesta con divisor), horno.
 * ancho: cm; 0 = sin confirmar. gama: 1 hasta 70 €, 2 hasta 130 €, 3 hasta 200 €, 4 más (solo si no hay precio de hoy).
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

return array(
	// Una cesta, 1-2 personas.
	array( 'asin' => 'B0BQ1DJ65N', 'nombre' => 'Cecotec Cecofry Fantastik Window 4000', 'tipo' => 'una', 'litros' => 4, 'ancho' => 25, 'gama' => 1, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'cecotec-cecofry-fantastik-window-4000-4l-review' ),
	array( 'asin' => 'B0DGLC3Y3L', 'nombre' => 'Cecotec Cecofry&Grill Duoheat 4000', 'tipo' => 'una', 'litros' => 4, 'ancho' => 0, 'gama' => 1, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'cecotec-cecofry-grill-duoheat-4000-review' ),
	array( 'asin' => 'B0H7SNQTGM', 'nombre' => 'Bosch Serie 2 MAF24AB0', 'tipo' => 'una', 'litros' => 4, 'ancho' => 21, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => true, 'slug' => 'bosch-serie-2-maf24ab0-review' ),
	array( 'asin' => 'B0CWP6KQ4D', 'nombre' => 'Philips 2000 Airfryer NA229', 'tipo' => 'una', 'litros' => 4.2, 'ancho' => 0, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'philips-2000-airfryer-4-2l-13-funciones-review' ),
	// Una cesta, 3-4 personas.
	array( 'asin' => 'B0CLRWNB7H', 'nombre' => 'Cecotec Cecofry Fantastik Window 6500', 'tipo' => 'una', 'litros' => 6.5, 'ancho' => 32.5, 'gama' => 1, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'cecotec-cecofry-fantastik-window-6500-review' ),
	array( 'asin' => 'B07N8N6C85', 'nombre' => 'Cosori CP158 de 5,7 L', 'tipo' => 'una', 'litros' => 5.7, 'ancho' => 32.1, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => true, 'slug' => 'cosori-5-7l-cp158-review' ),
	array( 'asin' => 'B0DJFDTRYZ', 'nombre' => 'Cosori 6,2 L con ventana', 'tipo' => 'una', 'litros' => 6.2, 'ancho' => 36.4, 'gama' => 2, 'lava' => true, 'ventana' => true, 'pfas' => true, 'slug' => 'cosori-freidora-6-2l-ventana-11-modos-review' ),
	array( 'asin' => 'B0GC69WYZ3', 'nombre' => 'Cosori Turbo Blaze 6 L', 'tipo' => 'una', 'litros' => 6, 'ancho' => 30, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => true, 'slug' => 'cosori-turbo-blaze' ),
	array( 'asin' => 'B0D9S9Y16Y', 'nombre' => 'Philips 3000 Airfryer NA330', 'tipo' => 'una', 'litros' => 6.2, 'ancho' => 32.4, 'gama' => 2, 'lava' => true, 'ventana' => true, 'pfas' => false, 'slug' => 'philips-3000-airfryer-na330-6-2l-ventana-review' ),
	array( 'asin' => 'B0CZXXVKS7', 'nombre' => 'Ninja MAX PRO 6,2 L', 'tipo' => 'una', 'litros' => 6.2, 'ancho' => 28, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'ninja-max-pro-6-2l-analisis-y-opinion' ),
	// Una cesta grande.
	array( 'asin' => 'B0FBM7X8BY', 'nombre' => 'Cecotec Cecofry&Grill Duoheat 8000', 'tipo' => 'una', 'litros' => 8, 'ancho' => 31.5, 'gama' => 1, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'cecotec-cecofry-grill-duoheat-8000-review' ),
	array( 'asin' => 'B0D92GSW4P', 'nombre' => 'Tefal Easy Fry Mega EY8558', 'tipo' => 'una', 'litros' => 7.5, 'ancho' => 35.5, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'tefal-easy-fry-mega-ey8558-review' ),
	array( 'asin' => 'B0BW4FMR47', 'nombre' => 'Philips 5000 XXL HD9285', 'tipo' => 'una', 'litros' => 7.2, 'ancho' => 30, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'philips-5000-xxl-airfryer-7-2l-review' ),
	// Dos zonas.
	array( 'asin' => 'B0G7HYYBTB', 'nombre' => 'Cecotec Cecofry Advance 9000 Window Total', 'tipo' => 'flex', 'litros' => 9, 'ancho' => 38.9, 'gama' => 1, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'cecotec-cecofry-advance-9000-window-total-review' ),
	array( 'asin' => 'B0CK286MDZ', 'nombre' => 'Taurus Air Fry Digital Duo 9 L', 'tipo' => 'doble', 'litros' => 9, 'ancho' => 38.3, 'gama' => 2, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'taurus-air-fry-digital-duo-9l' ),
	array( 'asin' => 'B0F4KKZ7HH', 'nombre' => 'Ninja Foodi AF300EU', 'tipo' => 'doble', 'litros' => 7.6, 'ancho' => 38, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'ninja-af300eu-7-6l-review' ),
	array( 'asin' => 'B0GBXY2YKK', 'nombre' => 'Cosori Dual Blaze TwinFry Compact 8,6 L', 'tipo' => 'flex', 'litros' => 8.6, 'ancho' => 48.2, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => true, 'slug' => 'cosori-dual-blaze-compact-8-6l-review' ),
	array( 'asin' => 'B0H7JWL21W', 'nombre' => 'Bosch Serie 4 MAFD440B0', 'tipo' => 'doble', 'litros' => 9, 'ancho' => 43.7, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => true, 'slug' => 'bosch-serie-4-mafd440b0-9l-review' ),
	array( 'asin' => 'B0CJVNGMFL', 'nombre' => 'Ninja Foodi FlexDrawer 10,4 L', 'tipo' => 'flex', 'litros' => 10.4, 'ancho' => 32.7, 'gama' => 3, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'ninja-foodi-flexdrawer-10-4l-review', 'ojo' => 'Es estrecha, pero pide casi 50 cm de fondo.' ),
	array( 'asin' => 'B0CZY23DYB', 'nombre' => 'Ninja Double Stack XL', 'tipo' => 'doble', 'litros' => 9.5, 'ancho' => 28, 'gama' => 4, 'lava' => true, 'ventana' => false, 'pfas' => false, 'slug' => 'ninja-double-stack-xl-analisis-y-opinion', 'ojo' => 'Los cajones van uno encima del otro: mide 38,5 cm de alto y 47 de fondo.' ),
	// Hornos de sobremesa.
	array( 'asin' => 'B0BQ19C925', 'nombre' => 'Cecotec Bake&Fry 1500 Touch', 'tipo' => 'horno', 'litros' => 15, 'ancho' => 0, 'gama' => 2, 'lava' => false, 'ventana' => false, 'pfas' => false, 'slug' => 'cecotec-bake-fry-1500-touch-horno-freidora-15l-review' ),
	array( 'asin' => 'B0GL28GRBM', 'nombre' => 'Princess Horno Vision 12,6 L', 'tipo' => 'horno', 'litros' => 12.6, 'ancho' => 33.7, 'gama' => 2, 'lava' => false, 'ventana' => true, 'pfas' => false, 'slug' => 'princess-horno-vision-12-6l-182494-review' ),
);
