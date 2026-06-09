<?php
// interfaces/selectormodulos.php
require_once __DIR__ . "/../util/helpers.php";
require_once __DIR__ . "/../util/modulos.php";

$modulos = modulos_listar_activos();
?>
<style>
  body{
    margin:0;
    min-height:100vh;
    background:var(--bg);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  }

  .modulos-cab{
    max-width:1200px;
    margin:0 auto;
    padding:48px 30px 0;
  }
  .modulos-cab h1{ margin:0 0 4px; font-size:1.6rem; }
  .modulos-cab p{ margin:0; color:var(--muted); }

  /* wrapper centers horizontally but keeps natural vertical flow */
  .modulos-wrapper{
    max-width:1200px;
    margin:0 auto;
    padding:28px 30px 60px;
  }

  /* responsive grid */
  .grid{
    display:grid;
    grid-template-columns:repeat(auto-fill, minmax(240px, 1fr));
    gap:20px;
    max-width:none;
  }

  /* card */
  article{
    background:var(--surface);
    border-radius:14px;
    padding:20px;
    box-shadow: var(--shadow);
    border:1px solid var(--border);
    transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease;
  }

  article:hover{
    transform: translateY(-3px);
    box-shadow: 0 8px 24px rgba(16,24,40,.10);
    border-color: var(--brand);
  }

  article a{
    text-decoration:none;
    color:inherit;
    display:flex;
    align-items:center;
    gap:18px;
  }

  /* emoji */
  .emoji{
    font-size:34px;
    width:56px;
    height:56px;
    display:flex;
    align-items:center;
    justify-content:center;
    border-radius:14px;
    background:rgba(0,0,0,.05);
    flex-shrink:0;
  }

  /* text */
  .title{
    display:flex;
    flex-direction:column;
    gap:6px;
    min-width:0;
  }

  .title h3{
    margin:0;
    font-size:18px;
    font-weight:600;
    line-height:1.2;
    white-space:nowrap;
    overflow:hidden;
    text-overflow:ellipsis;
  }

  .title .slug{
    font-size:13px;
    opacity:.6;
    white-space:nowrap;
    overflow:hidden;
    text-overflow:ellipsis;
  }
</style>

<div class="modulos-cab">
  <h1>Sistema de Gestión Empresarial</h1>
  <p>Selecciona un módulo para empezar.</p>
</div>
<div class="modulos-wrapper">
  <div class="grid">
    <?php if(!$modulos): ?>
      <article>
        <a href="#">
          <div class="emoji">📦</div>
          <div class="title">
            <h3>No hay módulos</h3>
            <div class="slug">—</div>
          </div>
        </a>
      </article>
    <?php else: ?>
      <?php foreach($modulos as $m): ?>
        <?php
          $slug  = (string)($m["slug"] ?? "");
          $name  = (string)($m["nombre"] ?? $slug);
          $emoji = trim((string)($m["emoji"] ?? ""));
          if($emoji === "") $emoji = "📦";
        ?>
        <article>
          <a href="?modulo=<?= h($slug) ?>">
            <div class="emoji"><?= h($emoji) ?></div>
            <div class="title">
              <h3><?= h($name) ?></h3>
              <div class="slug"><?= h($slug) ?></div>
            </div>
          </a>
        </article>
      <?php endforeach; ?>
    <?php endif; ?>
  </div>
</div>
