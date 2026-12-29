<?php
/**
 * Plugin Name: RAF Favicon
 * Description: Pone el icono de la web también en /favicon.ico, que daba 404.
 * Version: 1.0.0
 */
if (!defined('ABSPATH')) {
    exit;
}

/** Al activarlo copia el icono a la raíz de la web. No pisa uno que ya exista. */
register_activation_hook(__FILE__, function () {
    if (!file_exists(ABSPATH . 'favicon.ico')) {
        copy(__DIR__ . '/favicon.ico', ABSPATH . 'favicon.ico');
    }
});

/** Al desactivarlo lo quita, solo si sigue siendo el nuestro. */
register_deactivation_hook(__FILE__, function () {
    $destino = ABSPATH . 'favicon.ico';
    if (file_exists($destino) && md5_file($destino) === md5_file(__DIR__ . '/favicon.ico')) {
        unlink($destino);
    }
});
