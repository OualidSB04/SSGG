<?php
/*
  interfaces/login.php — SOLO PRESENTACIÓN
  ----------------------------------------
  La lógica de autenticación (consulta preparada + password_verify + redirección)
  se hace en index.php ANTES de imprimir HTML, para que header('Location') funcione
  y no dé "headers already sent". Aquí solo se pinta el formulario y, si procede,
  el mensaje de error que index.php haya dejado en $GLOBALS['login_error'].
*/
$error = $GLOBALS['login_error'] ?? "";
?>

<div class="centered-screen">

<form class="login-card" action="?" method="POST">

    <img src="static/logo.png" alt="Logo">

    <?php if ($error !== ""): ?>
        <p style="color:#c0392b;margin:0;font-size:14px;"><?= h($error) ?></p>
    <?php endif; ?>

    <input type="text" name="usuario" placeholder="Usuario" required>
    <input type="password" name="contrasena" placeholder="Contraseña" required>
    <input type="submit" value="Entrar">

    <p style="font-size:12px;opacity:.6;margin:0;">Demo: jocarsa / jocarsa</p>

</form>

</div>
