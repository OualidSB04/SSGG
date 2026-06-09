<?php
// util/crud.php
require_once __DIR__ . "/db.php";

/*
  Motor CRUD genérico por introspección (PRAGMA table_info).
  ----------------------------------------------------------
  SEGURIDAD: los VALORES siempre van como parámetros (:param), nunca
  concatenados -> a prueba de inyección SQL. Pero los IDENTIFICADORES
  (nombre de tabla y de columnas) SÍ se interpolan, porque PDO no permite
  parametrizar identificadores. Eso es seguro en este proyecto porque:
    - el nombre de tabla ($vista) se valida con in_array() contra las
      entidades del módulo (tabla modulo_entidades) en modulo.php y crud_ui.php;
    - los nombres de columna provienen de PRAGMA table_info (columnas reales),
      no de la entrada del usuario.
  Como defensa en profundidad, validamos además aquí que cualquier identificador
  interpolado sea un nombre simple [A-Za-z0-9_]. Si no lo es, se aborta.
*/
function _ident_seguro(string $ident): string {
  if (!preg_match('/^[A-Za-z_][A-Za-z0-9_]*$/', $ident)) {
    http_response_code(400);
    exit("Identificador no válido: " . htmlspecialchars($ident));
  }
  return $ident;
}

function table_columns(string $tabla): array {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $st = $pdo->prepare("PRAGMA table_info($tabla)");
  $st->execute();
  return $st->fetchAll(); // [{cid,name,type,notnull,dflt_value,pk}, ...]
}

function table_pk(string $tabla): string {
  $cols = table_columns($tabla);
  foreach ($cols as $c) if ((int)$c["pk"] === 1) return $c["name"];
  return "id";
}

function list_rows(string $tabla): array {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $st = $pdo->query("SELECT * FROM $tabla ORDER BY 1 DESC");
  return $st->fetchAll();
}

function get_row(string $tabla, $id): ?array {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $pk = _ident_seguro(table_pk($tabla));
  $st = $pdo->prepare("SELECT * FROM $tabla WHERE $pk = :id LIMIT 1");
  $st->execute([":id" => $id]);
  $r = $st->fetch();
  return $r ?: null;
}

function insert_row(string $tabla, array $data): void {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $cols = array_map("_ident_seguro", array_keys($data));
  $place = array_map(fn($c)=>":$c", $cols);

  $sql = "INSERT INTO $tabla (" . implode(",", $cols) . ")
          VALUES (" . implode(",", $place) . ")";
  $st = $pdo->prepare($sql);

  $params = [];
  foreach ($data as $k=>$v) $params[":$k"] = $v;
  $st->execute($params);
}

function update_row(string $tabla, $id, array $data): void {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $pk = _ident_seguro(table_pk($tabla));
  $sets = [];
  foreach ($data as $k=>$v) { _ident_seguro($k); $sets[] = "$k = :$k"; }

  $sql = "UPDATE $tabla SET " . implode(",", $sets) . " WHERE $pk = :__id";
  $st = $pdo->prepare($sql);

  $params = [":__id" => $id];
  foreach ($data as $k=>$v) $params[":$k"] = $v;
  $st->execute($params);
}

function delete_row(string $tabla, $id): void {
  $pdo = db();
  $tabla = _ident_seguro($tabla);
  $pk = _ident_seguro(table_pk($tabla));
  $st = $pdo->prepare("DELETE FROM $tabla WHERE $pk = :id");
  $st->execute([":id" => $id]);
}