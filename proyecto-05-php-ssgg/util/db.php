<?php
// util/db.php
function db(): PDO {
  static $pdo = null;
  if ($pdo) return $pdo;

  // Ruta ABSOLUTA a la base de datos, calculada desde la ubicación de este
  // fichero. Antes era 'sqlite:db/empresa.db' (relativa), lo que funcionaba
  // desde la raíz pero FALLABA al llamar a las APIs en /api/ ("unable to open
  // database file"), porque el directorio de trabajo cambiaba. Con __DIR__
  // funciona desde cualquier punto.
  $ruta = __DIR__ . '/../db/empresa.db';

  $pdo = new PDO('sqlite:' . $ruta, null, null, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
  ]);
  $pdo->exec("PRAGMA foreign_keys = ON;");
  return $pdo;
}