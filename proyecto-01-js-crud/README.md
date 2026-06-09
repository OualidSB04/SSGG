# Proyecto 01 — Gestión de Clientes (CRUD en JavaScript)

Aplicación CRUD **100% en el navegador**, sin servidor ni frameworks. Es el proyecto de
fundamentos: consolida programación orientada a objetos, manipulación del DOM, arrays y
persistencia, que son la base sobre la que se construyen los proyectos de Flask y PHP.

## Cómo ejecutarlo

No necesita instalación. Abre `index.html` con doble clic en cualquier navegador moderno
(Firefox, Chrome, Edge). Arranca con dos clientes de ejemplo.

## Qué hace

- **Crear** clientes (nombre, email, teléfono) desde el formulario.
- **Leer / listar** en una tabla que se re-renderiza desde el array.
- **Actualizar**: el botón "Editar" carga el registro en el formulario; el formulario cambia
  a modo edición y el botón pasa a "Guardar cambios".
- **Eliminar** un cliente (con confirmación) o vaciar todos.
- **Buscar** en tiempo real por nombre o email.
- **Exportar** el listado a un fichero `clientes.json` e **importar** desde un JSON.

## Mapa concepto → código (para la defensa)

Todo está en `index.html`, en tres capas claramente separadas:

| Concepto del curso | Dónde está | Detalle |
|---|---|---|
| **POO — clases y constructor** | `class Cliente` | Cada cliente es un objeto; el constructor genera un `id` único. |
| **POO — encapsulación** | `class RepositorioClientes` | La interfaz nunca toca el array directamente; pasa por métodos (`crear`, `listar`, `actualizar`, `eliminar`). |
| **Estructuras de datos — arrays** | `this.clientes = []` | Array de objetos; se recorre con `forEach`, se filtra con `filter`, se busca con `find`. |
| **DOM — selección** | bloque "Selección de elementos" | `document.querySelector(...)` para cada control. |
| **DOM — eventos** | `botonGuardar.onclick`, `formulario.onkeypress`, `buscador.oninput` | Alta con click o Enter, búsqueda al teclear. |
| **DOM — delegación de eventos** | `cuerpoTabla.onclick` | Un único listener para todos los botones Editar/Borrar (que se crean dinámicamente). |
| **DOM — re-render** | `pueblaTabla()` | Reconstruye la tabla por completo a partir del array, como en el patrón del repositorio. |
| **Persistencia (JSON)** | `exportarJSON()` / `importarJSON()` | Serializa/deserializa con `JSON.stringify` y `JSON.parse`, equivalente al paso de `clientes.json`. |
| **Seguridad básica** | `escapar(...)` | Escapa el texto del usuario antes de inyectarlo en la tabla (evita inyección de HTML). |

## Decisión de diseño que conviene saber defender

El repositorio usa un **array en memoria** y un paso posterior con `clientes.json`. Mantengo
ese mismo modelo: el array es la única fuente de verdad y la persistencia se hace por
**exportar/importar JSON**, no con `localStorage`. Es fiel al repositorio y además evita
depender del almacenamiento del navegador.

## Origen en el repositorio

- `000-Prerrequisitos/007-programacion orientada a objetos`
- `000-Prerrequisitos/008-DOM`
- `000-Prerrequisitos/009-Ejercicio CRUD 1`
- `000-Prerrequisitos/010-Ejercicio CRUD 2`
