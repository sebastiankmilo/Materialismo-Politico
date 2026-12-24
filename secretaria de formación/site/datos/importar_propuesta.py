#!/usr/bin/env python3
"""Importa la propuesta de formación (Markdown) a los JSON del sitio.

Uso:
    python3 datos/importar_propuesta.py [ruta/al/archivo.md]

Sin argumento lee datos/fuente/propuesta-base-de-formacion.md (la copia de la
propuesta que vive junto al sitio). El script:

- lee las tablas de la propuesta (Nivel | Sem. | Pilar | Título | Modalidad | Objetivo),
- escribe un JSON por semestre (semestre-1.json ...),
- escribe pendientes.json con las filas marcadas «(Pendiente por definir)» en
  Nivel/Semestre (no se asignan a ningún semestre),
- actualiza semestres.json,
- regenera los datos incrustados en index.html (llamando a actualizar_respaldo.py).

Reglas de los datos:
- «paginas» y «paginas_semana» se calculan sumando las lecturas del semestre.
  La «Carga obligatoria» que declara el documento se conserva aparte en
  «carga_declarada» y «paginas_semana_declarada» (puede no coincidir si el
  documento está en revisión).
- «rango» se toma de «(pp. X–Y)» de la descripción; si la lectura es «Completo»
  se usa 1–N; si la propuesta no da páginas queda vacío.
- El título y el autor se normalizan con datos/catalogo_obras.json.
- Los ids existentes se conservan cuando la misma obra sigue en el mismo
  semestre; si no, se genera uno estable a partir del título.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE / "fuente" / "propuesta-base-de-formacion.md"
CATALOG_PATH = HERE / "catalogo_obras.json"

PILARES = {
    "filosofia": "filosofia",
    "historia": "historia",
    "politologia": "politologia",
    "economia politica": "economia",
    "economia": "economia",
}

RE_PAGINAS = re.compile(r"\(\s*(?:≈\s*)?(\d+)\s*págs?\.?\s*(?:✓)?\s*\)")
RE_RANGO = re.compile(r"\(\s*pp\.\s*(\d+)\s*[–-]\s*(\d+)\s*\)", re.IGNORECASE)
RE_CARGA = re.compile(
    r"Carga\s+obligatoria:\s*([\d.]+)\s*págs?\.?\s*≈\s*([\d.]+)\s*págs?\.?\s*/\s*semana\s*\((\d+)\s*semanas\)",
    re.IGNORECASE,
)


def sin_acentos(texto: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(ch)
    )


def compacto(texto: str) -> str:
    return re.sub(r"[^a-z0-9]", "", sin_acentos(texto).lower())


def limpiar(texto: str) -> str:
    """Limpia una celda de Markdown: escapes, negritas, espacios."""
    s = texto.replace("\u00a0", " ").strip()
    s = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>])", r"\1", s)
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def cargar_catalogo() -> list[dict]:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return [
        {
            "claves": [compacto(c) for c in obra.get("claves", [])],
            "titulo": obra["titulo"],
            "autor": obra.get("autor", ""),
            "etiqueta": obra.get("etiqueta", ""),
        }
        for obra in data["obras"]
    ]


def buscar_obra(celda: str, catalogo: list[dict], avisos: list[str]) -> tuple[dict, str]:
    partes = re.split(r"\s+—\s+", celda, maxsplit=1)
    if len(partes) == 1:
        partes = re.split(r"\s+-\s+", celda, maxsplit=1)
    if len(partes) == 1:
        avisos.append(f'Sin separador ("—") entre archivo y descripción: "{celda[:100]}"')
        archivo, descripcion = celda, ""
    else:
        archivo, descripcion = partes[0].strip(), partes[1].strip()

    clave = compacto(archivo)
    for obra in catalogo:
        if any(c and c in clave for c in obra["claves"]):
            return obra, descripcion

    titulo = re.sub(r"\.pdf$", "", archivo, flags=re.IGNORECASE)
    titulo = re.sub(r"\s+", " ", titulo.replace("_", " ")).strip()
    avisos.append(
        f'Obra sin catálogo: "{archivo}" → "{titulo}" '
        "(agrega una clave en datos/catalogo_obras.json)"
    )
    return {"titulo": titulo, "autor": "", "etiqueta": ""}, descripcion


def parsear_libro(celda_titulo: str, catalogo: list[dict], avisos: list[str]) -> dict:
    obra, descripcion = buscar_obra(celda_titulo, catalogo, avisos)
    paginas = [int(n) for n in RE_PAGINAS.findall(descripcion)]
    total = paginas[-1] if paginas else 0

    m_rango = RE_RANGO.search(descripcion)
    if m_rango:
        rango = f"{int(m_rango.group(1))}–{int(m_rango.group(2))}"
    elif "completo" in sin_acentos(descripcion).lower() and total > 0:
        rango = f"1–{total}"
    else:
        rango = ""

    detalle = RE_PAGINAS.sub("", descripcion)
    detalle = detalle.replace("⚠", "")
    detalle = detalle.replace("( ", "(").replace(" )", ")")
    detalle = re.sub(r"\s+", " ", detalle).strip()
    if re.fullmatch(r"completo\.?", detalle, flags=re.IGNORECASE):
        detalle = "Libro completo."

    texto = sin_acentos(descripcion).lower()
    pendiente = any(
        frase in texto
        for frase in ("archivo pendiente", "no esta en el excel", "hay que subirlo")
    )

    libro = {
        "titulo": obra["titulo"],
        "autor": obra.get("autor", ""),
        "paginas": total,
        "rango": rango,
        "detalle": detalle,
        "pendiente": pendiente,
    }
    return libro


def parsear_carga(celda: str) -> tuple[int | None, int | None, int]:
    m = RE_CARGA.search(celda)
    if not m:
        return None, None, 16
    return int(m.group(1).replace(".", "")), int(m.group(2).replace(".", "")), int(m.group(3))


def parsear(texto: str, catalogo: list[dict]) -> tuple[dict, list[dict], list[str]]:
    avisos: list[str] = []
    filas: list[tuple[int, list[str]]] = []
    for numero, linea in enumerate(texto.splitlines(), 1):
        linea = linea.strip()
        if not linea.startswith("|"):
            continue
        celdas = [limpiar(c) for c in linea.strip("|").split("|")]
        if len(celdas) < 6:
            continue
        if all(not c or re.fullmatch(r":?-{3,}:?", c) for c in celdas):
            continue
        if celdas[0].strip().lower().startswith("nivel"):
            continue
        filas.append((numero, celdas))

    # Agrupa las filas en bloques que terminan con la fila «Carga obligatoria».
    bloques: list[tuple[int, list[tuple[int, list[str]]]]] = []
    actual: list[tuple[int, list[str]]] = []
    for numero, celdas in filas:
        if "carga obligatoria" in celdas[3].lower():
            m = re.search(r"S(\d+)", celdas[1])
            if not m:
                avisos.append(f"Línea {numero}: no se encontró el semestre en la carga obligatoria")
                continue
            bloques.append((int(m.group(1)), actual))
            actual = []
        elif celdas[3]:
            actual.append((numero, celdas))
    if actual:
        avisos.append(
            f"Hay {len(actual)} fila(s) de lecturas después de la última carga obligatoria; se ignoran."
        )

    semestres: dict[int, dict] = {}
    pendientes: list[dict] = []

    for sem_carga, filas_bloque in bloques:
        s = semestres.setdefault(
            sem_carga,
            {
                "id": sem_carga,
                "niveles": [],
                "libros": [],
                "carga_declarada": None,
                "paginas_semana_declarada": None,
                "semanas": 16,
            },
        )
        for numero, celdas in filas_bloque:
            nivel_celda, sem_celda, pilar_celda, titulo_celda, modalidad, objetivo = celdas[:6]
            if "carga obligatoria" in titulo_celda.lower():
                continue
            if not titulo_celda:
                continue

            pilar_norm = sin_acentos(pilar_celda).lower().strip()
            pilar = PILARES.get(pilar_norm)
            if not pilar:
                avisos.append(f"Línea {numero}: pilar desconocido «{pilar_celda}»; se omite la lectura.")
                continue

            libro = parsear_libro(titulo_celda, catalogo, avisos)
            libro["pilar"] = pilar
            libro["modalidad"] = modalidad
            libro["objetivo"] = objetivo

            es_pendiente_sem = "pendiente" in sem_celda.lower()
            m_sem = re.search(r"S(\d+)", sem_celda, re.IGNORECASE)
            es_pendiente_nivel = "pendiente" in nivel_celda.lower()

            if es_pendiente_sem:
                libro["bloque_tabla"] = f"S{sem_carga}"
                if not es_pendiente_nivel:
                    avisos.append(
                        f"Línea {numero}: nivel «{nivel_celda}» con semestre pendiente; se deja en pendientes."
                    )
                pendientes.append(libro)
                continue

            if not m_sem:
                avisos.append(
                    f"Línea {numero}: no se reconoce el semestre «{sem_celda}»; se omite la lectura."
                )
                continue

            sem = int(m_sem.group(1))
            if sem != sem_carga:
                avisos.append(
                    f"Línea {numero}: la fila es de S{sem} pero está en el bloque de S{sem_carga}; se asigna a S{sem}."
                )
            if not es_pendiente_nivel:
                s_nivel = semestres.setdefault(
                    sem,
                    {
                        "id": sem,
                        "niveles": [],
                        "libros": [],
                        "carga_declarada": None,
                        "paginas_semana_declarada": None,
                        "semanas": 16,
                    },
                )
                s_nivel["niveles"].append(nivel_celda)
            semestres.setdefault(
                sem,
                {
                    "id": sem,
                    "niveles": [],
                    "libros": [],
                    "carga_declarada": None,
                    "paginas_semana_declarada": None,
                    "semanas": 16,
                },
            )["libros"].append(libro)

    # Lee la fila «Carga obligatoria» de cada semestre (ya se conocen los ids).
    for numero, celdas in filas:
        if "carga obligatoria" not in celdas[3].lower():
            continue
        m = re.search(r"S(\d+)", celdas[1])
        if not m:
            continue
        sem = int(m.group(1))
        declarado, semana, semanas = parsear_carga(celdas[3])
        s = semestres.setdefault(
            sem,
            {
                "id": sem,
                "niveles": [],
                "libros": [],
                "carga_declarada": None,
                "paginas_semana_declarada": None,
                "semanas": 16,
            },
        )
        s["carga_declarada"] = declarado
        s["paginas_semana_declarada"] = semana
        s["semanas"] = semanas
        if declarado is None:
            avisos.append(f"Línea {numero}: no se pudo leer la carga obligatoria: «{celdas[3]}»")

    return semestres, pendientes, avisos


def slug(texto: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", sin_acentos(texto).lower()).strip("-")
    return s or "lectura"


def ids_existentes() -> dict[tuple[int, str], str]:
    existentes: dict[tuple[int, str], str] = {}
    for archivo in sorted(HERE.glob("semestre-*.json")):
        try:
            data = json.loads(archivo.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        for libro in data.get("libros", []):
            if data.get("id") is not None and libro.get("titulo") and libro.get("id"):
                existentes[(data["id"], libro["titulo"])] = libro["id"]
    return existentes


def id_unico(base: str, usados: set[str]) -> str:
    candidato = base
    n = 2
    while candidato in usados:
        candidato = f"{base}-{n}"
        n += 1
    usados.add(candidato)
    return candidato


def ordenar_libro(libro: dict) -> dict:
    salida = {
        "id": libro["id"],
        "titulo": libro["titulo"],
        "autor": libro["autor"],
        "pilar": libro["pilar"],
        "paginas": libro["paginas"],
        "rango": libro["rango"],
        "modalidad": libro["modalidad"],
        "detalle": libro["detalle"],
        "objetivo": libro["objetivo"],
    }
    if libro.get("pendiente"):
        salida["pendiente"] = True
    if libro.get("bloque_tabla"):
        salida["bloque_tabla"] = libro["bloque_tabla"]
    return salida


def main() -> None:
    ruta = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not ruta.exists():
        raise SystemExit(f"No existe el archivo de origen: {ruta}")

    texto = ruta.read_text(encoding="utf-8")
    catalogo = cargar_catalogo()
    semestres, pendientes, avisos = parsear(texto, catalogo)
    existentes = ids_existentes()
    usados: set[str] = set()

    # Asigna ids a las lecturas de cada semestre (conserva los ya existentes).
    for sem in sorted(semestres):
        for libro in semestres[sem]["libros"]:
            clave = (sem, libro["titulo"])
            candidato = existentes.get(clave)
            if not candidato or candidato in usados:
                candidato = f"s{sem}-{slug(libro['titulo'])}"
            libro["id"] = id_unico(candidato, usados)
    for libro in pendientes:
        libro["id"] = id_unico(f"pend-{slug(libro['titulo'])}", usados)

    archivos: list[str] = []
    resumen: list[str] = []

    for sem in sorted(semestres):
        s = semestres[sem]
        libros = s["libros"]
        paginas = sum(libro["paginas"] for libro in libros)
        semanas = s["semanas"] or 16
        paginas_semana = round(paginas / semanas) if semanas else 0
        niveles = [n for n in s["niveles"] if n]
        nivel = niveles[0] if niveles else ("Básico" if sem <= 4 else "Intermedio")
        if not niveles:
            avisos.append(f"S{sem}: sin nivel en las filas; se usa «{nivel}».")
        archivo = f"semestre-{sem}.json"
        archivos.append(archivo)
        data = {
            "id": sem,
            "nivel": nivel,
            "paginas": paginas,
            "paginas_semana": paginas_semana,
            "semanas": semanas,
            "carga_declarada": s["carga_declarada"],
            "paginas_semana_declarada": s["paginas_semana_declarada"],
            "archivo": archivo,
            "libros": [ordenar_libro(libro) for libro in libros],
        }
        (HERE / archivo).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        resumen.append(
            f"S{sem}: {len(libros)} lecturas, {paginas} págs. "
            f"(carga declarada: {s['carga_declarada']}, ≈{paginas_semana} págs./semana)"
        )
        if s["carga_declarada"] is not None and s["carga_declarada"] != paginas:
            avisos.append(
                f"S{sem}: la carga declarada ({s['carga_declarada']}) no coincide con la suma "
                f"de las lecturas ({paginas}); se usa la suma."
            )

    manifest = {
        "titulo": "Plan de formación en el materialismo político: Colombia",
        "descripcion": "Propuesta base (Angie Sánchez, 2026-11-24), importada desde la propuesta en Markdown. Un JSON por semestre y las lecturas sin semestre en pendientes.json.",
        "fuente": "fuente/propuesta-base-de-formacion.md",
        "generado_por": "datos/importar_propuesta.py",
        "archivos": archivos,
        "pendientes": "pendientes.json",
    }
    (HERE / "semestres.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (HERE / "pendientes.json").write_text(
        json.dumps(
            {"lecturas": [ordenar_libro(libro) for libro in pendientes]},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Origen: {ruta}")
    print(f"Semestres: {len(semestres)} · lecturas asignadas: {sum(len(s['libros']) for s in semestres.values())} · pendientes por definir: {len(pendientes)}")
    for linea in resumen:
        print("  " + linea)
    total_asignado = sum(libro["paginas"] for s in semestres.values() for libro in s["libros"])
    if pendientes:
        print(
            "  Pendientes por definir: "
            + ", ".join(f"{p['titulo']} ({p['paginas']} págs.)" for p in pendientes)
        )
        print(
            f"  Páginas: {total_asignado} asignadas + "
            f"{sum(p['paginas'] for p in pendientes)} en pendientes"
        )
    if avisos:
        print("\nAvisos:")
        for aviso in avisos:
            print("  - " + aviso)

    subprocess.run([sys.executable, str(HERE / "actualizar_respaldo.py")], check=True)


if __name__ == "__main__":
    main()
