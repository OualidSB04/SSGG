<?php
/*
  api/productos.php
  -----------------
  API de SALIDA: devuelve los productos activos en JSON, pero SOLO si
  se presenta una API key válida (usuario + contrasena de la tabla api_keys).

  Versión SEGURA:
    - Autenticación con sentencia PREPARADA (evita inyección SQL).
    - Devuelve 401 si las credenciales no son válidas.

  Uso:
    GET api/productos.php?usuario=jocarsa&contrasena=jocarsa

  Nota: la versión original del repositorio concatenaba las credenciales
  en la consulta SQL (inyectable). Aquí se corrige con parámetros.
*/

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . "/../util/db.php";

if (!isset($_GET['usuario'], $_GET['contrasena'])) {
    http_response_code(400);
    echo json_encode(["error" => "Parametros no correctos. Se requiere usuario y contrasena."],
                     JSON_UNESCAPED_UNICODE);
    exit;
}

$pdo = db();

// 1) Validar API key con sentencia preparada
$st = $pdo->prepare("
    SELECT id FROM api_keys
    WHERE usuario = :u AND contrasena = :p
    LIMIT 1
");
$st->execute([":u" => $_GET['usuario'], ":p" => $_GET['contrasena']]);
$key = $st->fetch();

if (!$key) {
    http_response_code(401);
    echo json_encode(["error" => "No autorizado."], JSON_UNESCAPED_UNICODE);
    exit;
}

// 2) Devolver los productos activos
$st = $pdo->query("
    SELECT nombre, descripcion, precio
    FROM productos
    WHERE activo = 1
    ORDER BY nombre
");
$data = $st->fetchAll();

echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
