<?php
  session_start();
  require_once "util/helpers.php";
  include "util/saneador.php";

  /*
    Router (front-controller)
    -------------------------
    IMPORTANTE: el procesamiento del login (que puede hacer header('Location'))
    se ejecuta AQUÍ, ANTES de imprimir nada de HTML. Si se imprime el <!doctype>
    antes de llamar a header(), PHP da el error "headers already sent" y la
    redirección de login falla. Por eso login.php se incluye en dos fases:
      1) Fase lógica (procesa POST y redirige)  -> antes del HTML
      2) Fase de presentación (pinta el formulario) -> dentro del <body>
  */

  $hay_sesion = isset($_SESSION['usuario']);

  // FASE 1 (lógica): si no hay sesión y se ha enviado el formulario, procesarlo
  // aquí para poder redirigir con header() sin haber enviado HTML todavía.
  if (!$hay_sesion && isset($_POST['usuario'])) {
      require_once "util/db.php";
      $pdo = db();
      $st = $pdo->prepare("SELECT * FROM usuarios WHERE usuario = :u LIMIT 1");
      $st->execute([":u" => $_POST['usuario']]);
      $row = $st->fetch();

      $ok = false;
      if ($row) {
          $almacenada = (string)($row['contrasena'] ?? "");
          $entrada    = (string)($_POST['contrasena'] ?? "");
          if (password_verify($entrada, $almacenada)) {
              $ok = true;
          } elseif (hash_equals($almacenada, $entrada)) {
              // Compatibilidad con contraseñas antiguas en texto plano: re-hashear
              $ok = true;
              $up = $pdo->prepare("UPDATE usuarios SET contrasena = :p WHERE id = :id");
              $up->execute([":p" => password_hash($entrada, PASSWORD_DEFAULT), ":id" => $row['id']]);
          }
      }

      if ($ok) {
          $_SESSION['usuario'] = $row['usuario'];
          header('Location: ?');   // ahora SÍ funciona: aún no se ha impreso HTML
          exit;
      }
      // Si falla, guardamos el error para mostrarlo en la fase de presentación
      $GLOBALS['login_error'] = "Usuario o contraseña incorrectos.";
      $hay_sesion = false;
  }
?>
<!doctype html>
<html lang="es">
  <head>
    <title>SSGG</title>
    <meta charset="utf-8">
    <link rel="stylesheet" href="base/estilo/comun.css">
  </head>
  <body>
    <main>
    <?php
      // FASE 2 (presentación)
      if (!$hay_sesion) {
        include "interfaces/login.php";          // pinta el formulario de login
      } else {
        if (isset($_GET['modulo'])) {
          include "interfaces/modulo.php";
        } else {
          include "interfaces/selectormodulos.php";
        }
      }
    ?>
    </main>
  </body>
</html>
