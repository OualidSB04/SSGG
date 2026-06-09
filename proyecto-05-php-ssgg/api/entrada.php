<?php
/*
  api/entrada.php
  ---------------
  API de ENTRADA: crea un pedido completo (cabecera + lineas) en una sola
  petición, de forma SEGURA y TRANSACCIONAL.

  Seguridad:
    - Autenticación por API key (api_keys) con sentencia preparada.
    - Todas las inserciones con parametros (sin inyeccion SQL).
    - TRANSACCION: si algo falla, se revierte TODO (no quedan pedidos a medias).

  Uso (POST con JSON):
    POST api/entrada.php?usuario=jocarsa&contrasena=jocarsa
    Body JSON:
    {
      "cliente_id": 2,
      "fecha": "2026-03-01",
      "lineas": [
        { "producto_id": 1, "cantidad": 2 },
        { "producto_id": 3, "cantidad": 1 }
      ]
    }

  Respuesta: { "ok": true, "pedido_id": 6, "total": 19.70 }
*/

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . "/../util/db.php";

function salir(int $code, array $payload): void {
    http_response_code($code);
    echo json_encode($payload, JSON_UNESCAPED_UNICODE);
    exit;
}

// 1) Autenticacion por API key (preparada)
if (!isset($_GET['usuario'], $_GET['contrasena'])) {
    salir(400, ["ok" => false, "error" => "Faltan credenciales (usuario, contrasena)."]);
}
$pdo = db();
$st = $pdo->prepare("SELECT id FROM api_keys WHERE usuario=:u AND contrasena=:p LIMIT 1");
$st->execute([":u" => $_GET['usuario'], ":p" => $_GET['contrasena']]);
if (!$st->fetch()) {
    salir(401, ["ok" => false, "error" => "No autorizado."]);
}

// 2) Leer y validar el cuerpo JSON
$raw = file_get_contents("php://input");
$in  = json_decode($raw, true);
if (!is_array($in)) {
    salir(400, ["ok" => false, "error" => "El cuerpo debe ser JSON valido."]);
}

$cliente_id = $in["cliente_id"] ?? null;
$fecha      = $in["fecha"] ?? date("Y-m-d");
$lineas     = $in["lineas"] ?? [];

if (!$cliente_id || !is_array($lineas) || count($lineas) === 0) {
    salir(422, ["ok" => false, "error" => "Se requiere cliente_id y al menos una linea."]);
}

// 3) Comprobar que el cliente existe (preparada)
$st = $pdo->prepare("SELECT id FROM clientes WHERE id=:id");
$st->execute([":id" => $cliente_id]);
if (!$st->fetch()) {
    salir(422, ["ok" => false, "error" => "El cliente no existe."]);
}

// 4) TRANSACCION: cabecera + lineas; si algo falla, rollback total
try {
    $pdo->beginTransaction();

    // Cabecera (totales a 0 de momento)
    $st = $pdo->prepare("
        INSERT INTO pedidos (cliente_id, fecha, estado, subtotal, iva_total, total)
        VALUES (:c, :f, 'pendiente', 0, 0, 0)
    ");
    $st->execute([":c" => $cliente_id, ":f" => $fecha]);
    $pedido_id = (int)$pdo->lastInsertId();

    $subtotal = 0.0;
    $iva_total = 0.0;

    $getProd = $pdo->prepare("SELECT precio, iva FROM productos WHERE id=:id AND activo=1");
    $insLinea = $pdo->prepare("
        INSERT INTO lineas_pedido
          (pedido_id, producto_id, cantidad, precio_unitario, descuento, total_linea)
        VALUES (:ped, :prod, :cant, :precio, 0, :tot)
    ");

    foreach ($lineas as $ln) {
        $prod_id = $ln["producto_id"] ?? null;
        $cant    = (int)($ln["cantidad"] ?? 0);
        if (!$prod_id || $cant <= 0) {
            throw new RuntimeException("Linea invalida (producto_id/cantidad).");
        }

        $getProd->execute([":id" => $prod_id]);
        $p = $getProd->fetch();
        if (!$p) {
            throw new RuntimeException("Producto $prod_id no existe o no esta activo.");
        }

        $precio = (float)$p["precio"];
        $iva    = (float)$p["iva"];
        $totLinea = $precio * $cant;

        $insLinea->execute([
            ":ped"    => $pedido_id,
            ":prod"   => $prod_id,
            ":cant"   => $cant,
            ":precio" => $precio,
            ":tot"    => $totLinea,
        ]);

        $subtotal  += $totLinea;
        $iva_total += $totLinea * $iva;
    }

    $total = $subtotal + $iva_total;

    // Actualizar totales de la cabecera
    $st = $pdo->prepare("
        UPDATE pedidos SET subtotal=:s, iva_total=:i, total=:t WHERE id=:id
    ");
    $st->execute([
        ":s" => round($subtotal, 2),
        ":i" => round($iva_total, 2),
        ":t" => round($total, 2),
        ":id" => $pedido_id,
    ]);

    $pdo->commit();

    salir(201, [
        "ok" => true,
        "pedido_id" => $pedido_id,
        "subtotal" => round($subtotal, 2),
        "iva_total" => round($iva_total, 2),
        "total" => round($total, 2),
    ]);

} catch (Throwable $ex) {
    if ($pdo->inTransaction()) $pdo->rollBack();
    salir(500, ["ok" => false, "error" => "Transaccion revertida: " . $ex->getMessage()]);
}
