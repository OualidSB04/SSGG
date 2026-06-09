<?php
// interfaces/componentes/tabla.php
// Requiere: $tabla (array filas), $pk, $baseUrl

?>
<?php /* La tabla usa el estilo global de base/estilo/comun.css (paleta suave). */ ?>

<?php if(!$tabla || count($tabla) === 0): ?>
  <p>No hay registros.</p>
<?php else: ?>
<table>
  <thead>
    <tr>
      <?php foreach(array_keys($tabla[0]) as $k): ?>
        <th><?= h($k) ?></th>
      <?php endforeach; ?>
      <th>acciones</th>
    </tr>
  </thead>
  <tbody>
    <?php foreach($tabla as $fila): ?>
      <tr>
        <?php foreach($fila as $v): ?>
          <td><?= h($v) ?></td>
        <?php endforeach; ?>

        <td>
          <div class="acciones">
            <a class="a" href="<?= h($baseUrl . "&accion=edit&id=" . urlencode($fila[$pk])) ?>">Editar</a>

            <form method="POST" action="<?= h($baseUrl) ?>">
              <input type="hidden" name="__accion" value="delete">
              <input type="hidden" name="__id" value="<?= h($fila[$pk]) ?>">
              <button class="bdel" type="submit">Borrar</button>
            </form>
          </div>
        </td>
      </tr>
    <?php endforeach; ?>
  </tbody>
</table>
<?php endif; ?>