# Secretaría de formación — página web

- `index.html`: página interactiva (mapa-grafo de la ruta y lecturas por semestre). Es la que se sirve.
- `datos/`: los datos están fragmentados por semestre, igual que en la página.
  - `semestres.json`: índice con el orden de los archivos y el nombre de `pendientes.json`.
  - `semestre-1.json` … `semestre-8.json`: un semestre y sus libros.
  - `pendientes.json`: lecturas que la propuesta marca como «(Pendiente por definir)» en Nivel/Semestre; no se asignan a ningún semestre y la página las muestra aparte.
  - `fuente/propuesta-base-de-formacion.md`: última versión de la propuesta que se importó.
  - `importar_propuesta.py`: convierte la propuesta en los JSON anteriores y actualiza el respaldo incrustado.
  - `actualizar_respaldo.py`: si editas los JSON a mano, regenera la copia incrustada que lleva `index.html`.
  - `catalogo_obras.json`: título y autor normalizados de cada obra (se identifican por fragmentos del nombre del archivo).
- `../propuesta-base-de-formacion.html`: redirección a `index.html` para enlaces antiguos.
- `../recursos/`: vista previa de la página.

`index.html` lleva además un bloque `DATOS-RESPALDO` con una copia de los JSON. Se usa automáticamente si la página no puede leer los archivos (doble clic, o vistas previas que no resuelven rutas relativas).

## Actualizar con una nueva versión de la propuesta

Desde `site/`:

```bash
# 1. Guarda la versión nueva de la propuesta aquí (o pasa su ruta como argumento)
cp "/ruta/a/PROPUESTA BASE DE FORMACIÓN.md" datos/fuente/propuesta-base-de-formacion.md

# 2. Importa: escribe los JSON por semestre, pendientes.json, semestres.json
#    y actualiza los datos incrustados de index.html
python3 datos/importar_propuesta.py
```

También puedes pasar la ruta directamente, sin copiarla:

```bash
python3 datos/importar_propuesta.py "/ruta/a/PROPUESTA BASE DE FORMACIÓN.md"
```

El script lee las tablas de la propuesta. Reglas:

- **Carga por semestre:** `paginas` y `paginas_semana` se calculan sumando las lecturas listadas (se muestran en la página). Si la fila «Carga obligatoria» del documento dice otra cosa, se conserva aparte en `carga_declarada` y `paginas_semana_declarada`, y el script avisa por consola.
- **Pendientes:** las filas con «(Pendiente por definir)» en Nivel o Semestre van a `pendientes.json` (se muestra el bloque de la tabla al que pertenecen). No suman en las cargas ni entran al mapa.
- **Rango:** se toma de «(pp. X–Y)»; las lecturas de «Completo» llevan `1–N`; las demás quedan como `""`.
- **Títulos y autores:** se normalizan con `datos/catalogo_obras.json`. Si aparece una obra nueva, el script avisa y usa el nombre del archivo como título; agrega una entrada al catálogo y vuelve a ejecutar.
- **Ids:** las lecturas conservan su `id` mientras sigan en el mismo semestre; las nuevas reciben un id derivado del título. Los pendientes usan ids `pend-…`.
- Revisa siempre los **avisos** que imprime el script.

Si la página se sirve por HTTP, usa los JSON directamente al recargar. Si la abres con doble clic o en una vista previa, usa el bloque incrustado; por eso hay que ejecutar `importar_propuesta.py` (o `actualizar_respaldo.py` si solo editaste JSON) después de cada cambio.

## Campos de un semestre

```json
{
  "id": 1,
  "nivel": "Básico",
  "paginas": 372,
  "paginas_semana": 23,
  "semanas": 16,
  "carga_declarada": 452,
  "paginas_semana_declarada": 28,
  "archivo": "semestre-1.json",
  "libros": [
    {
      "id": "s1-0",
      "titulo": "…",
      "autor": "…",
      "pilar": "filosofia",
      "paginas": 50,
      "rango": "1–50",
      "modalidad": "Troncal",
      "detalle": "…",
      "objetivo": "…",
      "pendiente": false
    }
  ]
}
```

`pilar` es uno de: `filosofia`, `historia`, `politologia`, `economia`. `pendiente` (opcional) indica que el archivo aún no está en la biblioteca. `paginas` es el total de páginas de la lectura (no el número de la última página). `rango` es el tramo que se lee en ese semestre, con formato «desde–hasta» (p. ej. `"19–86"`): si `paginas` es 68, `rango` dice de la página 19 a la 86. Puede quedar `""` cuando la propuesta solo indica capítulos, secciones o preguntas sin números de página; las lecturas de «Libro completo» llevan `1–N`. `paginas: 0` se muestra como lectura de consulta y no suma a la carga.
