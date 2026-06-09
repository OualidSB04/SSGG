# Proyecto 05 — SSGG: Sistema de Gestión Empresarial (PHP + SQLite)

El proyecto **central** del curso. Una aplicación ERP/CRM completa en PHP con
arquitectura de *front-controller*, biblioteca de componentes, motor CRUD dirigido
por metadatos, módulos definidos en base de datos, página de gráficas y APIs de
entrada y salida. Es la unión de los 18 pasos de la Unidad 006 en una sola app.

## Cómo ejecutarlo

Necesitas **PHP** (8.0+) con la extensión PDO SQLite (viene de serie).

```bash
cd proyecto-05-php-ssgg
php configurar.php        # corrige las vistas y hashea la contraseña demo
php -S localhost:8000     # arranca el servidor embebido de PHP
# Abre http://localhost:8000   (usuario: jocarsa  /  contraseña: jocarsa)
```

> La base de datos `db/empresa.db` ya viene poblada (28 tablas, 10 vistas,
> 6 triggers, 8 módulos, 173 comentarios de esquema, datos de ejemplo).

## Arquitectura (cómo encaja todo)

```
index.php                 ← front-controller: arranca sesión y enruta
 ├─ no hay sesión  → interfaces/login.php          (login seguro)
 └─ hay sesión
     ├─ sin ?modulo → interfaces/selectormodulos.php (rejilla de módulos)
     └─ ?modulo=X   → interfaces/modulo.php
         ├─ sin ?vista → base/graficas_ui.php       (dashboard del módulo)
         └─ ?vista=Y   → base/crud_ui.php           (CRUD de la entidad)
                          └─ componentes/{tabla,formulario,boton,...}.php
util/                     ← lógica reutilizable
 ├─ db.php                 (conexión PDO única)
 ├─ crud.php               (motor CRUD por introspección PRAGMA)
 ├─ modulos.php            (módulos y entidades desde la BD)
 ├─ schema_comments.php    (documentación viva del esquema)
 └─ saneador.php           (saneado de entrada global)
api/
 ├─ productos.php          (API de SALIDA: JSON con key)
 └─ entrada.php            (API de ENTRADA: crea pedido, transaccional)
```

## Conceptos clave → fichero (para la defensa)

| Concepto | Fichero | Detalle |
|---|---|---|
| **Front-controller / router** | `index.php` | Un único punto de entrada decide qué incluir según sesión y `$_GET`. |
| **Login seguro** | `interfaces/login.php` | Sentencia **preparada** + `password_verify` (hash). Corrige la inyección SQL del original. |
| **Conexión única (PDO)** | `util/db.php` | `db()` con patrón *singleton* y `PRAGMA foreign_keys=ON`. |
| **CRUD por metadatos** | `util/crud.php` | `PRAGMA table_info` descubre columnas y PK; los INSERT/UPDATE se construyen solos. |
| **Formularios auto-generados** | `interfaces/componentes/formulario.php` | El formulario se dibuja a partir de las columnas reales de la tabla. |
| **Documentación del esquema** | `util/schema_comments.php` + tabla `schema_comments` | Cada tabla/columna tiene un comentario que se muestra como ayuda en los formularios. |
| **Módulos en la BD** | `util/modulos.php` + tablas `modulos`/`modulo_entidades` | Los módulos y sus entidades no están en el código: se leen de la base de datos. |
| **Tipos de vista** | `base/crud_ui.php` | Una misma entidad se ve como **tabla**, **tarjetas** o **calendario** (si tiene fecha). |
| **Gráficas / KPIs** | `base/graficas_ui.php` | Detecta columnas discretas y dibuja tartas automáticamente; usa las vistas `v_*`. |
| **API de salida + auth** | `api/productos.php` | Devuelve JSON sólo con API key válida (preparada). |
| **API de entrada + transacción** | `api/entrada.php` | Crea pedido + líneas dentro de una **transacción** (rollback si algo falla). |
| **Saneado de entrada** | `util/saneador.php` | Filtra `$_REQUEST` y bloquea patrones SQL peligrosos. |

## Probar las APIs

Salida (GET):
```bash
curl "http://localhost:8000/api/productos.php?usuario=jocarsa&contrasena=jocarsa"
```
Entrada (POST, transaccional):
```bash
curl -X POST "http://localhost:8000/api/entrada.php?usuario=jocarsa&contrasena=jocarsa" \
  -H "Content-Type: application/json" \
  -d '{"cliente_id":2,"fecha":"2026-03-01","lineas":[{"producto_id":1,"cantidad":2},{"producto_id":3,"cantidad":1}]}'
```

## Cambios respecto al repositorio original (importante para defender)

1. **Seguridad del login**: el original concatenaba usuario y contraseña en la SQL
   (`... WHERE usuario='".$_POST['usuario']."'`), lo que permitía inyección. Aquí se
   usa **sentencia preparada** y **hash de contraseña** (`password_verify`).
2. **Seguridad de la API de salida**: misma corrección de inyección con parámetros.
3. **API de entrada nueva**: el snapshot final sólo tenía API de salida; se añade
   `api/entrada.php` con autenticación, parámetros y **transacción** con rollback.
4. **Vistas corregidas** (`db/fix_vistas.sql`): cuatro vistas del export original
   (`v_ventas_por_dia`, `v_ventas_por_mes`, `v_top_clientes`, `v_facturas_pendientes`)
   referenciaban columnas inexistentes (`facturas.fecha`, `facturas.cliente_id`). Se
   recrean usando `fecha_emision` y la relación `factura → pedido → cliente`.

## Nota sobre la validación

Este proyecto se ha **ejecutado y probado de principio a fin con PHP 8.3**
(servidor `php -S`): login, selector de módulos, dashboard con gráficas, las tres
vistas (tabla / tarjetas / calendario), el formulario autogenerado, el ciclo CRUD
completo (crear / editar / borrar) y **ambas APIs** (salida y entrada), incluyendo
pruebas de inyección SQL y de rollback transaccional. Todo pasa sin errores.

Durante esa auditoría se corrigieron **varios bugs reales** (ver la sección
siguiente), algunos heredados del repositorio original y otros de robustez.

## Bugs corregidos durante la auditoría (importante para la defensa)

1. **"Headers already sent" en el login.** En el original, `index.php` imprimía el
   `<!doctype html>` ANTES de incluir `login.php`, que luego hacía
   `header('Location: ?')`. Eso es ilegal en PHP (la cabecera llega tras enviar HTML),
   así que la redirección tras un login correcto fallaba. **Solución:** procesar el
   login en `index.php` ANTES de imprimir nada; `login.php` quedó solo de presentación.
2. **Logout dejaba página en blanco.** `cerrarsesion.php` destruía la sesión pero no
   redirigía. **Solución:** redirige a `../` (vuelve al login).
3. **El saneador bloqueaba datos legítimos.** Rechazaba cualquier texto con palabras
   como `update`, `delete` o con `--` → un producto "Update Pro", una dirección
   "Calle 1 -- bis" o una contraseña con `--` quedaban bloqueados. Además su
   "saneo" era código muerto (reescribía `$_REQUEST`, pero los consumidores leen
   `$_POST`/`$_GET`). **Solución:** se quitó la lista negra (inútil con sentencias
   preparadas) y se dejó higiene real sobre `$_GET`/`$_POST`/`$_REQUEST`.
4. **Dependencia oculta de `mbstring`.** `boton.php` y `crud_ui.php`
   usan `mb_substr`/`mb_strlen`/`mb_strtolower`. Sin la extensión `mbstring`, TODA la
   UI de módulos daba error fatal. **Solución:** *polyfills* en `helpers.php` que se
   definen solo si no existen (las nativas tienen prioridad).
5. **Ruta de BD relativa rompía las APIs.** `db.php` abría `sqlite:db/empresa.db`
   (relativa): funcionaba desde la raíz pero fallaba al llamar a `/api/*.php`
   ("unable to open database file"). **Solución:** ruta absoluta con `__DIR__`.
6. **Widget del tiempo sin timeout.** Hacía una llamada HTTP a AEMET en cada carga del
   dashboard sin timeout: si AEMET iba lento, colgaba la página. **Solución:** timeout
   de 3 s e interruptor para desactivarlo.
7. **Refuerzo de `crud.php` (defensa en profundidad).** Los identificadores (tabla,
   columnas) se interpolan porque PDO no permite parametrizarlos; ya estaban validados
   aguas arriba (`in_array` contra `modulo_entidades` y columnas reales de PRAGMA),
   pero se añadió `_ident_seguro()` que comprueba que cada identificador sea
   `[A-Za-z0-9_]` antes de usarlo.

(Recordatorio de los cambios ya hechos al montar el proyecto: login con sentencia
preparada + `password_verify`, API de salida sin inyección, API de entrada nueva con
transacción, y las 4 vistas rotas recreadas en `db/fix_vistas.sql`.)

8. **Limpieza de interfaz (CSS y navegación).** Se rehízo `base/estilo/comun.css`
   con una paleta suave (azul apagado + neutros claros) en lugar del índigo saturado a
   pantalla completa, que cansaba la vista. Se mejoró `navegacion.php` para que las
   entidades se vean como **pestañas** con la activa resaltada y una cabecera del módulo.
   Se eliminó el `<style>` inline de `tabla.php` (pisaba el global) y **se quitó por
   completo el widget del tiempo (AEMET)**, que no aportaba nada a un ERP y hacía una
   llamada externa en cada carga del panel.

## Origen en el repositorio
`006-Proyecto trimestral` (pasos 001 a 018, estado final).
