<?php
// util/helpers.php

if (!function_exists('h')) {
    function h($s){
        return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
    }
}

/*
  Polyfills de mbstring
  ---------------------
  Varios componentes (boton.php, crud_ui.php, widgets/tiempo.php) usan funciones
  mb_* (multibyte). Si la extensión 'mbstring' NO está instalada en el servidor,
  esas páginas darían un error fatal "Call to undefined function mb_substr()".
  Para que el proyecto funcione SIEMPRE (con o sin mbstring), definimos versiones
  de respaldo solo si no existen ya. Las nativas (si mbstring está) tienen prioridad.
*/
if (!function_exists('mb_substr')) {
    function mb_substr($str, $start, $length = null, $encoding = 'UTF-8') {
        // Reparte la cadena en caracteres UTF-8 y recorta por índices de carácter.
        $chars = preg_split('//u', (string)$str, -1, PREG_SPLIT_NO_EMPTY);
        $slice = array_slice($chars, $start, $length);
        return implode('', $slice);
    }
}

if (!function_exists('mb_strlen')) {
    function mb_strlen($str, $encoding = 'UTF-8') {
        return count(preg_split('//u', (string)$str, -1, PREG_SPLIT_NO_EMPTY));
    }
}

if (!function_exists('mb_strtolower')) {
    function mb_strtolower($str, $encoding = 'UTF-8') {
        // strtolower no toca caracteres multibyte (acentos), pero sirve de respaldo.
        return strtolower((string)$str);
    }
}

if (!function_exists('mb_strtoupper')) {
    function mb_strtoupper($str, $encoding = 'UTF-8') {
        return strtoupper((string)$str);
    }
}
