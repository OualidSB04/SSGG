<?php
/*
  util/saneador.php — higiene de entrada (NO es la defensa anti-inyección)
  ------------------------------------------------------------------------
  La defensa real contra inyección SQL en este proyecto son las SENTENCIAS
  PREPARADAS (ver util/crud.php, interfaces/login.php, api/*.php): los valores
  nunca se concatenan en el SQL, van como parámetros. Además, los nombres de
  tabla y columna se validan contra listas blancas (modulo_entidades y las
  columnas reales de PRAGMA table_info).

  Por eso este saneador NO bloquea por palabras clave SQL. La versión original
  rechazaba cualquier texto que contuviera 'select', 'update', 'delete', '--', etc.,
  lo que producía FALSOS POSITIVOS y rompía datos legítimos:
    - un producto llamado "Update Pro" o "Delete"  -> bloqueado
    - una dirección como "Calle 1 -- bis"            -> bloqueado
    - una contraseña que contuviera "--"             -> no se podía iniciar sesión
  Bloquear por palabras es inútil cuando ya usas parámetros, y además molesta.

  Lo que SÍ hacemos aquí es higiene básica e inofensiva:
    - rechazar valores array donde se espera un escalar (entrada malformada),
    - quitar bytes nulos,
    - recortar espacios.
  Y reescribimos $_GET, $_POST y $_REQUEST de forma coherente (la versión
  original solo tocaba $_REQUEST, que los consumidores ni siquiera leían).
*/

function _sanea_valor($v) {
    if (is_array($v)) {
        // No se esperan arrays en este proyecto: entrada malformada.
        http_response_code(400);
        exit('Bad input');
    }
    $v = (string)$v;
    $v = str_replace("\0", "", $v);   // quitar bytes nulos
    return trim($v);
}

foreach ($_POST as $k => $v)    $_POST[$k]    = _sanea_valor($v);
foreach ($_GET as $k => $v)     $_GET[$k]     = _sanea_valor($v);
foreach ($_REQUEST as $k => $v) $_REQUEST[$k] = _sanea_valor($v);
