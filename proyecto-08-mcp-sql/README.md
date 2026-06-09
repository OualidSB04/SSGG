# Proyecto 08 — MCP: consultas en lenguaje natural a SQL

Una mini-aplicación donde el usuario escribe (o dicta) una pregunta en español y la
IA la convierte en una consulta **SQL SELECT**, la ejecuta sobre SQLite y devuelve la
tabla de resultados + un resumen en lenguaje natural. Sigue el patrón **MCP**
(el modelo actúa como puente entre lenguaje natural y una herramienta: la base de datos).

## Requisitos
1. **Ollama** corriendo: https://ollama.com
2. Modelo de código: `ollama pull qwen2.5-coder:7b`
3. **PHP** con PDO SQLite.

## Cómo ejecutarlo
```bash
# La base de datos empresa.db ya viene creada (1015 clientes).
# Si quieres recrearla:  sqlite3 empresa.db < crear_db.sql

php -S localhost:8000
# Abre http://localhost:8000  (sirve index.html; este llama a back.php)
```
Prueba: *"dame los clientes activos de Valencia mayores de 30 años"*.

## Ficheros
| Fichero | Qué hace |
|---|---|
| `index.html` | Interfaz: caja de texto, micrófono (voz), tabla y lectura en voz alta. |
| `back.php` | Recibe la pregunta, pide a Ollama el SQL, lo **valida**, lo ejecuta y resume. |
| `crear_db.sql` | Esquema + datos de la tabla `clientes`. |
| `empresa.db` | Base de datos ya poblada. |

## Seguridad: por qué SELECT-only (clave para la defensa)
Dejar que una IA genere SQL es peligroso si no se controla. `back.php` aplica varias
barreras antes de ejecutar nada (función `validarSqlSelect`):
- Rechaza si hay **más de una sentencia** (no permite `;`).
- Exige que **empiece por SELECT**.
- **Bloquea** palabras peligrosas: `insert, update, delete, drop, alter, create, pragma,
  attach, detach, replace, truncate, vacuum, begin, commit, rollback`.
- Limpia los *fences* (```` ```sql ````) que a veces añade el modelo.

Así, aunque el modelo "alucine" una orden destructiva, no llega a ejecutarse.

## Origen en el repositorio
`008-IA en SSGG/003-MCP`.
