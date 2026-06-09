<?php
/*
  configurar.php
  --------------
  Prepara la base de datos para ejecutar el SSGG:
    1) Comprueba que existe db/empresa.db
    2) Aplica db/fix_vistas.sql (corrige 4 vistas rotas del export original)
    3) Asegura que la contraseña del usuario demo está hasheada

  Ejecutar desde la carpeta del proyecto:
      php configurar.php
*/
require_once __DIR__ . "/util/db.php";

$pdo = db();
echo "Configurando base de datos...\n";

// 1) Aplicar correccion de vistas
$fix = __DIR__ . "/db/fix_vistas.sql";
if (is_file($fix)) {
    $pdo->exec(file_get_contents($fix));
    echo "  [OK] Vistas corregidas (fix_vistas.sql)\n";
}

// 2) Hashear la contrasena demo si sigue en texto plano
$row = $pdo->query("SELECT id, contrasena FROM usuarios WHERE usuario='jocarsa'")->fetch();
if ($row && substr((string)$row['contrasena'], 0, 2) !== '$2') {
    $st = $pdo->prepare("UPDATE usuarios SET contrasena=:p WHERE id=:id");
    $st->execute([":p" => password_hash($row['contrasena'], PASSWORD_DEFAULT), ":id" => $row['id']]);
    echo "  [OK] Contrasena del usuario demo hasheada\n";
} else {
    echo "  [OK] Contrasena ya hasheada\n";
}

echo "Listo. Arranca el servidor con:  php -S localhost:8000\n";
echo "Luego abre http://localhost:8000  (usuario: jocarsa / jocarsa)\n";
