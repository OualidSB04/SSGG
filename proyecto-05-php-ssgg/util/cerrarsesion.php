<?php
/*
  util/cerrarsesion.php — cierra la sesión y vuelve al inicio (login).
  El original destruía la sesión pero NO redirigía, dejando una página en
  blanco. Aquí se redirige a la raíz, que mostrará el login.
*/
session_start();
$_SESSION = [];
session_destroy();
header('Location: ../');   // vuelve a index.php -> login
exit;
