# Secretaría de Formación — sitio de la propuesta de formación

Página estática de una sola hoja (`index.html`) con el mapa-grafo de la ruta de formación en el materialismo político y sus lecturas por semestre. Usa **HTML5 + CSS + JavaScript vanilla** (sin framework ni build) con datos en **JSON** importados de un Markdown mediante **Python 3** (solo biblioteca estándar). El avance del lector vive solo en `localStorage`.

## Estructura de repositorios Git

- El repositorio Git es la carpeta de dos niveles arriba (`../../`), rama `master`, remoto `origin` = `git@github.com:sebastiankmilo/Materialismo-Politico.git`. `site/` no tiene `.git` propio: los comandos `git` se ejecutan desde la raíz del repo.
- `../../Especificaciones/specs-compartidas/` es un **enlace simbólico** a otro repositorio (`EspecificacionesParaDesarrollo`, rama `main`). Si ejecutas `git` allí, estás operando el repo de specs compartidas, no este proyecto. No copies nada de allí al proyecto.
- El árbol de trabajo de la raíz tiene cambios ajenos a este sitio (archivos borrados, nuevos y `site/index.html` modificado). No ejecutes `git add -A`, `git checkout -- .` ni `git reset`; toca solo los archivos de tu tarea y haz commit únicamente si el usuario lo pide.

## Especificaciones

Las specs compartidas del equipo están en `../../Especificaciones/specs-compartidas/`. La documentación propia del sitio es `LEEME.md` y la propuesta fuente; **no hay** carpeta `especificaciones/` dentro de `site/`.

| Qué | Dónde | Cómo se usa |
| --- | --- | --- |
| Guía del sitio: contrato de datos y flujo | `LEEME.md` | Léela antes de tocar `datos/`, el importador o el respaldo. |
| Contenido fuente | `datos/fuente/propuesta-base-de-formacion.md` | Verdad del contenido académico (lecturas, autores, páginas, objetivos). |
| Importación y respaldo | `datos/importar_propuesta.py`, `datos/actualizar_respaldo.py` | Sus docstrings y código definen el formato y las reglas. |
| Specs compartidas | `../../Especificaciones/specs-compartidas/` | Plantilla de este `AGENTS.md` (`Agents/plantilla-AGENTS.md`), agentes TDR y skills compartidas. |
| Prompts y skills antiguos del repo | `../../Especificaciones/prompts/index.md`, `../../Especificaciones/skills/` | Metodología y diseño; úsalos solo si la tarea lo pide. |

### Skills

| Skill | Dónde | Cuándo se usa |
| --- | --- | --- |
| `tdr-crear-agents-md` | `../../Especificaciones/specs-compartidas/tdr/skills/tdr-crear-agents-md/SKILL.md` | Al crear o actualizar este `AGENTS.md`. |
| `tdr-dev` y sus skills | `../../Especificaciones/specs-compartidas/tdr/agentes/tdr-dev.md` | Solo si el usuario pide trabajar por tickets TDR. Antes hay que acordar la carpeta de tickets: este proyecto no tiene. |
| `indices-base-conocimiento` | `../../Especificaciones/specs-compartidas/skill/indices-base-conocimiento/SKILL.md` | Si se crea o mueve documentación con `index.md` y `log.md`. |
| `manual-de-estudio` | `../../Especificaciones/specs-compartidas/skill/manual-de-estudio/SKILL.md` | Si se numera la propuesta como libro/capítulo/versículo o se lleva vocabulario. |
| `minimalist-web-style` / `frontend-design` | `../../Especificaciones/skills/*.skill` | Solo si el usuario pide un rediseño con ese estilo. No por defecto: el sitio ya tiene identidad visual propia. |

### Reglas de las specs

- Una spec compartida **solo** se cambia en `../../Especificaciones/specs-compartidas/`; el cambio vale para todos los proyectos: avisa al usuario antes de tocarla.
- Si una regla de este proyecto choca con una spec compartida, **gana la del proyecto**; dilo al usuario.
- Este proyecto no usa índice ni `log.md` de specs. Si algún día se crea una carpeta `especificaciones/`, aplica la skill `indices-base-conocimiento`.

## Entorno de desarrollo

- Solo hacen falta **Python 3** (biblioteca estándar) y un navegador moderno. No hay `package.json`, `node_modules` ni dependencias que instalar.
- Los comandos se ejecutan desde `site/` salvo que se indique otra cosa. Las rutas tienen espacios y tildes: **entrecomíllalas** en la terminal.
- Sirve el sitio por HTTP para que la página use los JSON (y no el respaldo):

```bash
python3 -m http.server 8000
# abrir http://localhost:8000/
```

- Abrir `index.html` con doble clic (`file://`) también funciona: la página carga el bloque `DATOS-RESPALDO` incrustado. Sirve para vistas previas, no para desarrollar: si editas JSON y no regeneras el respaldo, verás datos viejos.
- `../propuesta-base-de-formacion.html` solo redirige a `site/index.html`; `../recursos/` guarda capturas de vista previa, no es un recurso de la página.

## Comandos de build y test

No hay build ni suite de pruebas.

```bash
# Servir en local (desarrollo y prueba manual)
python3 -m http.server 8000

# Regenerar el respaldo incrustado tras editar JSON a mano
python3 datos/actualizar_respaldo.py

# Reimportar la propuesta completa: SOBRESCRIBE JSON y respaldo
python3 datos/importar_propuesta.py

# Reimportar desde otra copia del Markdown
python3 datos/importar_propuesta.py "/ruta/a/PROPUESTA BASE DE FORMACIÓN.md"
```

- El importador imprime un resumen y una lista de **avisos**; léelos siempre y corrígelos antes de dar por hecha la actualización.
- No hay CI. La verificación es el chequeo de consistencia y la prueba en navegador de la sección *Testing Instructions*.

## Instrucciones para metodología, pruebas y tickets

- **Carpeta de tickets:** no existe en este proyecto. No la busques ni la crees por tu cuenta. Si el usuario quiere trabajar con el flujo TDR, pregúntale dónde ubicarla y actualiza este archivo cuando la acuerden.
- **Método TDR:** las specs y skills compartidas (`tdr-dev`, `tdr-resolver-guiado`, `tdr-ticket-tarea-descripcion`, etc.) están en `../../Especificaciones/specs-compartidas/tdr/`. Solo se usan si el usuario pide ese flujo.
- **Pruebas:** no hay framework. Sigue la sección *Testing Instructions*; no debilites un chequeo para que pase: si falla, explica por qué.
- **Actualizar contenido:** el camino normal es la propuesta Markdown → importador → JSON → respaldo (ver *Reglas Críticas - Negocio*).

## Stack Tecnológico

- **Front:** HTML5, CSS3 y JavaScript vanilla en un único archivo; grafo en SVG.
- **Fuentes:** incrustadas como `@font-face` con `data:` URI en base64; sin CDN ni fuentes externas.
- **Datos:** JSON en UTF-8.
- **Herramientas:** Python 3 con `pathlib`, `json`, `re`, `unicodedata` y `subprocess` (solo biblioteca estándar).
- **Servidor:** estático; `.nojekyll` evita el procesado de Jekyll en GitHub Pages.
- **Testing:** manual + chequeo de consistencia con Python; sin framework.

## Reglas Críticas - Negocio

Estas reglas son las del contenido y del avance del lector. Violarlas produce datos falsos o pérdida de progreso.

1. **La cadena de verdad es propuesta → JSON → respaldo incrustado.** El Markdown es la fuente académica; los JSON son lo que lee la página; el respaldo es la copia para `file://`. Corrige en la fuente o en los JSON, nunca en los tres a la vez de forma contradictoria.
2. **`importar_propuesta.py` reescribe todos los JSON derivados.** Vuelve a escribir `semestre-*.json`, `semestres.json` y `pendientes.json` a partir de la propuesta y llama al script del respaldo. Cualquier corrección manual en esos JSON se pierde al reimportar. Elige un camino: o editas la propuesta y reimportas, o editas JSON a mano y ejecutas `actualizar_respaldo.py`.
3. **Los ids de lectura son claves de avance y no se renombran.** El avance se guarda como un conjunto de ids de lectura en `localStorage` (clave `mp-formacion-avance-v1`). El importador conserva el id mientras la obra siga en el mismo semestre y con el mismo título; si se cambia el título o se mueve, se crea un id nuevo y se pierde el avance guardado de esa lectura. Si un cambio así es intencional, avisa al usuario.
4. **Los semestres van con ids consecutivos 1..N.** La página los ordena por `id` y el grafo usa `SEM_POS[a.sem - 1]`; un hueco o un id que no empiece en 1 descoloca las obras. `semestres.json` debe listar todos los archivos de semestre en `archivos`.
5. **Una obra es el título exacto.** `buildWorks()` agrupa las lecturas por `titulo` exacto y suma sus páginas; el nodo de la obra en el grafo depende de ello. No cambies un título a mitad de camino sin actualizar `datos/catalogo_obras.json`: partirías la obra en dos nodos.
6. **Los pilares son un conjunto cerrado.** Valores válidos: `filosofia`, `historia`, `politologia`, `economia`. El importador mapea «Economía política» y «Economía» a `economia`. Cualquier otro valor hace que `prepare()` lance un error y la página muestra el aviso de datos en vez del contenido.
7. **Páginas y cargas se calculan; no se copian de la cabecera del documento.** `paginas` del semestre es la suma de las páginas de sus lecturas y `paginas_semana` = `round(paginas / semanas)` (16 semanas por defecto). Lo que declare el documento («Carga obligatoria») se conserva aparte en `carga_declarada` y `paginas_semana_declarada`, y el importador avisa si no coincide. `paginas: 0` significa lectura de consulta y no suma a la carga.
8. **`paginas` es el total de la obra; `rango` es el tramo leído.** No pongas el número de la última página en `paginas`. `rango` va como «desde–hasta» (p. ej. `"19–86"`); si la propuesta solo da capítulos o preguntas queda `""`. Las lecturas «Libro completo» llevan `1–N`.
9. **Las lecturas sin semestre viven en `pendientes.json`.** Las filas con «(Pendiente por definir)» en Nivel/Semestre no se asignan a ningún semestre, no suman en las cargas y no entran al mapa; la página las muestra aparte e incluyen `bloque_tabla`. No las muevas a `semestre-*.json` sin decisión del usuario.
10. **Normaliza las obras nuevas con el catálogo antes de importar.** Las claves de `catalogo_obras.json` se comparan sin acentos, espacios, mayúsculas ni signos (`compacto`) y por coincidencia de subcadena, en el orden del archivo: la primera obra que coincide gana. Añade una clave distintiva y después ejecuta el importador; si falta, el script usa el nombre del archivo como título y avisa. No inventes títulos, autores, páginas ni objetivos: salen de la propuesta o del catálogo; si faltan, pregunta.
11. **Todo lo visible va en español y sale de la fuente.** No redactes lecturas, objetivos ni descripciones académicas por tu cuenta. Los textos de interfaz solo se cambian si el usuario lo pide.
12. **El avance es local, no hay cuentas ni servidor.** No añadas backend, analítica ni envío de datos del lector. No cambies la clave de `localStorage` sin una migración que conserve el avance existente.

## Reglas Críticas - Arquitectura

1. **No edites a mano el bloque `DATOS-RESPALDO`.** Lo regenera `datos/actualizar_respaldo.py`; su contenido debe ser exactamente `{"semestres": [...], "pendientes": [...]}`. Si lo tocas a mano, el siguiente script lo pisa y el respaldo puede quedar desincronizado con los archivos.
2. **Después de cualquier cambio manual en `datos/*.json`, ejecuta `python3 datos/actualizar_respaldo.py`.** Por HTTP la página lee los archivos; con doble clic lee el respaldo. Sin este paso, la vista previa y el respaldo muestran datos viejos en silencio.
3. **La página se mantiene autocontenida.** Sin CDN, sin fuentes externas, sin `npm`, sin build y sin framework. Debe funcionar con doble clic, sin red y en vistas previas. Cualquier dependencia de ejecución nueva requiere permiso explícito del usuario.
4. **No hay que tocar el bloque de fuentes en base64.** Es la mayor parte de `index.html` (~190 KB). Los cambios de UI se hacen en el `<style>` del principio y en el `<script>` final; no reformatees ni reescribas el archivo completo.
5. **Los dos caminos de carga deben dar los mismos datos.** Por `http:`/`https:` la página hace `fetch` de `datos/semestres.json` y de cada semestre (`loadExternalData`); fuera de HTTP usa `window.__DATOS_RESPALDO__` (`loadFallback`). Ambos terminan en `init` → `prepare`, que valida el esquema. Los errores van a `showDataError`; no los silencies ni omitas filas inválidas en silencio.
6. **JavaScript vanilla, coerente con el existente.** El script es una IIFE con `var` y `function`; no hay módulos, transpiladores ni bundler. Mantén ese estilo y no reestructures el documento para añadir una función.
7. **Escapa todo texto que venga de los datos antes de insertarlo como HTML.** Usa `esc()` (títulos, autores, rangos, detalle, etc.). No repitas patrones que interpolan datos crudos en `innerHTML`.
8. **Mantén la interacción y la accesibilidad existentes.** Los nodos del grafo son `role="button"` con `tabindex="0"` y `aria-label`; hay `prefers-reduced-motion` (`reduceMotion`) y foco de teclado en la rail. Si cambias la interacción (selección de semestre, clic en el vacío, filtros, búsqueda, checkboxes de avance, zoom), pruébala en navegador.
9. **El contenido editorial no vive en `index.html`.** Las lecturas y sus metadatos salen siempre de los JSON. El HTML solo lleva estructura, estilos y textos de interfaz.

## Code Style - Ejemplos

**Alta de una obra en el catálogo antes de importar (correcto):**

```json
{
  "claves": ["queeslaciencia"],
  "titulo": "¿Qué es la ciencia?",
  "autor": "Gustavo Bueno",
  "etiqueta": "¿Qué es la ciencia?"
}
```

La clave se compara sin tildes, espacios ni signos: `queeslaciencia` coincide con `¿Qué_es_la_ciencia.pdf` y con variantes de ese nombre.

**Insertar datos en el HTML (correcto):**

```js
'<h4>' + esc(b.title) + '</h4>' +
'<p>' + (b.author ? esc(b.author) + ' · ' : '') + '</p>'
```

**Actualizar datos a mano (correcto):**

```bash
# 1. editar datos/semestre-N.json o datos/pendientes.json
# 2. regenerar la copia incrustada
python3 datos/actualizar_respaldo.py
# 3. comprobar que el respaldo coincide y que la página carga por HTTP y por file://
```

**Anti-patterns — no hacer:**

```html
<!-- MAL: se edita a mano y el siguiente actualizar_respaldo.py lo pisa -->
<script>window.__DATOS_RESPALDO__ = { ... };</script>
```

```js
// MAL: el título viene de la propuesta y se inserta sin escapar
el.innerHTML = '<h4>' + b.title + '</h4>';

// MAL: renombrar un id "para que quede más limpio"; se pierde el avance guardado
// de "s1-2" a "semestre1-libro2"
```

```bash
# MAL: corregir a mano un semestre y después reejecutar importar_propuesta.py:
# la reimportación sobrescribe la corrección.
# MAL: editar los JSON y no ejecutar actualizar_respaldo.py:
# la página por file:// sigue mostrando el respaldo viejo.
# MAL: añadir una fuente por CDN o un framework "para simplificar":
# rompe el funcionamiento sin red y la página deja de ser autocontenida.
```

## Testing Instructions

No hay framework de pruebas. La verificación tiene dos partes: consistencia de datos y comportamiento en navegador.

### 1. Consistencia de datos y respaldo

Desde `site/`:

```bash
python3 - <<'PY'
import json
from pathlib import Path

d = Path("datos")
manifest = json.loads((d / "semestres.json").read_text())
sems = [json.loads((d / name).read_text()) for name in manifest["archivos"]]
pend = json.loads((d / manifest["pendientes"]).read_text())["lecturas"]
html = Path("index.html").read_text()
i = html.index("window.__DATOS_RESPALDO__ = ") + len("window.__DATOS_RESPALDO__ = ")
j = html.index(";\n</script>", i)
backup = json.loads(html[i:j].replace("<\\/", "</"))
assert backup == {"semestres": sems, "pendientes": pend}, "respaldo desincronizado"
assert [s["id"] for s in sems] == list(range(1, len(sems) + 1)), "ids de semestre no contiguos"
ids = [b["id"] for s in sems for b in s["libros"]] + [b["id"] for b in pend]
assert len(ids) == len(set(ids)), "ids repetidos"
assert all(b["pilar"] in {"filosofia", "historia", "politologia", "economia"}
           for s in sems for b in s["libros"])
assert all(sum(b["paginas"] for b in s["libros"]) == s["paginas"] for s in sems)
print(f"OK: {len(sems)} semestres, {len(ids)} lecturas, {len(pend)} pendientes")
PY
```

Debe imprimir `OK:` y terminar sin `AssertionError`. Con los datos actuales de ejemplo: `OK: 8 semestres, 49 lecturas, 3 pendientes` (los números cambian si cambia la propuesta).

### 2. Prueba en navegador

Con el servidor local levantado:

1. Abre `http://localhost:8000/`; la consola no debe tener errores.
2. Comprueba que están todos los semestres, la rail de semestres, el detalle y el panel de pendientes.
3. Prueba los filtros de nivel y pilar y la búsqueda.
4. Haz clic en un semestre y verifica sus lecturas; haz clic en el vacío del mapa y verifica que se deselecciona.
5. Marca una lectura como completada, recarga y comprueba que el avance persiste (y que «borrar avance» lo limpia tras confirmar).
6. Navega con Tab por los nodos y prueba zoom/arrastre del mapa.
7. Abre `index.html` con doble clic (`file://`) y comprueba que muestra los mismos datos que por HTTP (es el respaldo incrustado).
8. Si tocaste CSS o layout, revisa al menos escritorio y ~375 px de ancho, y el modo `prefers-reduced-motion`.

No declares el trabajo terminado solo porque el script de Python imprimió `OK`: si tocaste HTML, JS o CSS, la prueba de navegador es obligatoria. Si no puedes abrir un navegador, dilo y no afirmes que se verificó.

## Repository Structure

```
site/
├── AGENTS.md                 # Este archivo
├── LEEME.md                  # Contrato de datos y guía de importación
├── index.html                # Página completa: estilos, app, fuente y respaldo
├── .nojekyll                 # Marca para GitHub Pages
└── datos/
    ├── semestres.json        # Manifiesto: archivos de semestre y pendientes
    ├── semestre-1.json … semestre-8.json
    ├── pendientes.json       # Lecturas sin semestre (formato {"lecturas": [...]})
    ├── catalogo_obras.json   # Título/autor normalizados por clave de archivo
    ├── importar_propuesta.py # Markdown → JSON → respaldo incrustado
    ├── actualizar_respaldo.py# JSON → respaldo incrustado
    └── fuente/
        └── propuesta-base-de-formacion.md  # Última versión importada
```

Archivos hermanos de `site/`: `../propuesta-base-de-formacion.html` (redirección) y `../recursos/` (capturas de vista previa).

## Documentación Detallada por Capa

| Capa | Archivo / lugar | Qué encontrarás |
| --- | --- | --- |
| Contrato de datos y flujo | `LEEME.md` | Campos, reglas de importación, ejemplos y comandos de actualización. |
| Contenido académico | `datos/fuente/propuesta-base-de-formacion.md` | La propuesta que se importa. |
| Importación | `datos/importar_propuesta.py` | Parseo de tablas, ids, catálogo, avisos y llamada al respaldo. |
| Respaldo | `datos/actualizar_respaldo.py` | Formato exacto del bloque incrustado y sus marcadores. |
| Aplicación | `index.html` | Estilos al principio y app en el último `<script>`; funciones clave: `loadExternalData`, `loadFallback`, `prepare`, `mapSemester`, `mapBook`, `buildGraph`, `applyGraphState`, `renderDetail`, `renderPending`, `bind`. |
| Specs compartidas | `../../Especificaciones/specs-compartidas/` | Plantilla de AGENTS.md, flujo TDR, skills compartidas. |

Si cambias el contrato de datos o el flujo de importación, actualiza `LEEME.md` y este archivo en la misma tarea.

## Modelo de Dominio

```
Semestre (id 1..N)
├── nivel, semanas, paginas, paginas_semana
├── carga_declarada, paginas_semana_declarada   ← lo que dice el documento
└── libros[] (Lectura)
      └── se agrupan por `titulo` exacto → Obra (nodo del grafo)

Pendientes[]  ← lecturas sin semestre; bloque_tabla; no suman
Avance        ← Set de ids de Lectura en localStorage (mp-formacion-avance-v1)
```

Campos de una lectura: `id`, `titulo`, `autor`, `pilar`, `paginas`, `rango`, `modalidad`, `detalle`, `objetivo`; opcionales: `pendiente`, `bloque_tabla`.

- `pilar`: `filosofia`, `historia`, `politologia`, `economia`.
- `Obra` es un concepto **calculado** por `buildWorks()`: no existe como archivo; agrupa lecturas del mismo título en varios semestres.
- `nivel`: valores vistos en los datos: `Básico` e `Intermedio` (la página también usa `LEVEL_COLORS`); no hay validación estricta de este campo.
- El avance es por lectura, no por obra; la página suma páginas de las lecturas marcadas para el porcentaje del semestre.

## Security Considerations

- El sitio es público y estático: **no** tiene login, backend ni cookies.
- **Nunca** añadas analítica, rastreadores, fuentes externas ni peticiones a terceros sin pedido explícito del usuario; la página debe funcionar sin red.
- **Nunca** metas claves, tokens ni credenciales en el repo. Este sitio no necesita ninguna.
- **Siempre** escapa los datos de la propuesta antes de inyectarlos como HTML (`esc()`); los títulos y descripciones son contenido editable.
- El avance del lector es solo `localStorage`; no lo envíes ni lo asocies a personas.

## Despliegue

- **Estado actual:** este sitio **no** está publicado en GitHub Pages. La rama `gh-pages` del repo contiene solo el wiki de `html/` (`app.js`, `data.js`, `index.html`, `styles.css`, con su historial de publicación); no tiene `secretaria de formación/` ni `site/`.
- El procedimiento del `README.md` raíz (`git checkout gh-pages`, `git rm -rf --cached .`, copiar los cuatro archivos de `html/`, commit y push) publica ese wiki y reescribe el índice de `gh-pages`. **No lo uses para este sitio**: borraría el wiki del índice.
- `.nojekyll` y la redirección `../propuesta-base-de-formacion.html` dejan el sitio listo para servirse como estático, pero no publican nada por sí solos.
- No hay script de despliegue para este sitio ni CI. No inventes URL, rama ni comandos. Si el usuario pide publicarlo, acuerda primero **dónde** va (por ejemplo, una subcarpeta de `gh-pages` que conserve el wiki) y documenta aquí y en `LEEME.md` el procedimiento ya verificado.

## PR Instructions

- **Rama:** `master` (repo raíz) para el código de este sitio. `gh-pages` no es rama de trabajo: es la publicación del wiki de `html/` (ver *Despliegue*). No hay CI; no inventes una rama de despliegue. Si hace falta una rama nueva, pregúntale al usuario.
- **Antes de commit:** el chequeo de consistencia debe pasar y la prueba de navegador debe estar hecha si tocaste UI. Revisa `git diff` y limita el commit a los archivos de tu tarea; no incluyas cambios ajenos (hay borrados, archivos nuevos y modificaciones en la raíz).
- **Commit y push:** solo cuando el usuario lo pida (son dos peticiones distintas).
- **Mensajes de commit:** en español, una línea, enfocados en el efecto:
  - Bueno: `corrige el rango de páginas de las lecturas pendientes`
  - Malo: `cambios` o `actualizar json`

## Mapa de Navegación

No hay `docs/index.md`: el índice es este archivo y `LEEME.md`.

### Para entender qué es el sitio

1. `LEEME.md` — qué contiene `site/`, cómo se importa la propuesta y qué significa cada campo.
2. `datos/fuente/propuesta-base-de-formacion.md` — el contenido real.
3. `index.html` — cómo se presenta: grafo, rail, detalle y avance.

### Para escribir o modificar

| Si vas a modificar… | Lee primero… | Luego ve a… | Ahí encontrarás… |
| --- | --- | --- | --- |
| Lecturas, semestres o pendientes | `LEEME.md` | `datos/fuente/` y `datos/importar_propuesta.py` | Reglas de carga, ids, catálogo y avisos. |
| JSON a mano | `LEEME.md` | `datos/actualizar_respaldo.py` | Cómo regenerar el respaldo y sus marcadores. |
| Grafo, filtros, detalle o avance | `index.html` (último `<script>`) | funciones `buildGraph`, `applyGraphState`, `refresh`, `renderDetail`, `bind` | Estado, interacción y render. |
| Estilos o layout | `index.html` (`<style>` del principio) | prueba en navegador | Tokens, responsive y `prefers-reduced-motion`. |
| Rediseño visual | `../../Especificaciones/skills/` | skills de diseño (solo si se piden) | Estilo alternativo; no aplica por defecto. |
| Metodología, agentes o specs compartidas | `../../Especificaciones/specs-compartidas/README.md` | `tdr/`, `Agents/` y `skill/` | Plantillas, flujo TDR y skills compartidas. |

## TODO

- **Carpeta de tickets:** no existe. Si el proyecto adopta el flujo TDR, acordar su ruta con el usuario y actualizar este archivo.
- **Pruebas automatizadas:** no hay suite; el único chequeo reproducible es el snippet de consistencia. Si el proyecto crece, evaluar un test de navegador, pero no añadirlo sin pedido del usuario.
