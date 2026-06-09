<?php
// interfaces/componentes/navegacion.php
// Menú lateral del módulo: cabecera + pestañas (una por entidad) + acciones.
// Marca la pestaña activa según ?vista, y ofrece el panel (dashboard) del módulo.
$modulo_actual = (string)($_GET["modulo"] ?? "");
$vista_actual  = (string)($_GET["vista"] ?? "");
?>
<style>
  nav .nav-cab{
    padding:4px 10px 12px;
    font-weight:700;
    font-size:1.05rem;
    color:var(--text);
    text-transform:capitalize;
  }
  nav .nav-sec{
    padding:10px 12px 4px;
    font-size:.72rem;
    text-transform:uppercase;
    letter-spacing:.05em;
    color:var(--muted);
  }
  /* pestaña activa */
  nav .btn.activo{
    background:var(--brand);
    border-color:var(--brand);
    color:#fff;
  }
  nav .btn.activo .inicial{
    background:rgba(255,255,255,.25);
  }
</style>
<nav>
  <div class="nav-cab"><?= h(ucfirst($modulo_actual)) ?></div>

  <?php
    // Enlace al panel/dashboard del módulo (sin vista)
    $texto = "Panel";
    $url   = "?modulo=" . urlencode($modulo_actual);
    $activo_extra = ($vista_actual === "") ? " activo" : "";
  ?>
  <a class="btn<?= $activo_extra ?>" href="<?= h($url) ?>">
    <span class="inicial">▢</span>
    <span><?= h($texto) ?></span>
  </a>

  <div class="nav-sec">Entidades</div>
  <?php
  foreach ($entidades as $entidad) {
      $texto = ucfirst(str_replace("_", " ", $entidad));
      $url = "?modulo=" . urlencode($modulo_actual) . "&vista=" . urlencode($entidad);
      $activo = ($vista_actual === $entidad);
      ?>
      <a class="btn<?= $activo ? ' activo' : '' ?>" href="<?= h($url) ?>">
        <span class="inicial"><?= h(mb_substr($texto, 0, 1)) ?></span>
        <span><?= h($texto) ?></span>
      </a>
  <?php } ?>

  <hr>

  <a class="btn" href="./">
    <span class="inicial">←</span>
    <span>Cambiar de módulo</span>
  </a>
  <a class="btn" href="util/cerrarsesion.php">
    <span class="inicial">⏻</span>
    <span>Salir</span>
  </a>
</nav>
