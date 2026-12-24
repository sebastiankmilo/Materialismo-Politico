#!/usr/bin/env python3
"""Regenera el bloque de datos incrustado en index.html a partir de los JSON.

Si ejecutas importar_propuesta.py, este script se llama automáticamente al final.
Úsalo directamente cuando solo hayas editado a mano algún JSON de datos/.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent      # site/datos
INDEX = HERE.parent / "index.html"          # site/index.html
START = "<!-- DATOS-RESPALDO: inicio (generado por datos/actualizar_respaldo.py) -->"
END = "<!-- DATOS-RESPALDO: fin -->"


def main() -> None:
    manifest = json.loads((HERE / "semestres.json").read_text(encoding="utf-8"))
    semesters = [
        json.loads((HERE / name).read_text(encoding="utf-8"))
        for name in manifest["archivos"]
    ]
    pendientes = {"lecturas": []}
    pend_name = manifest.get("pendientes")
    if pend_name and (HERE / pend_name).exists():
        pendientes = json.loads((HERE / pend_name).read_text(encoding="utf-8"))

    payload = {"semestres": semesters, "pendientes": pendientes.get("lecturas", [])}
    html = INDEX.read_text(encoding="utf-8")
    i = html.find(START)
    j = html.find(END)
    if i == -1 or j == -1 or j < i:
        raise SystemExit("No se encontraron los marcadores DATOS-RESPALDO en index.html")

    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    block = (
        START
        + "\n<script>\nwindow.__DATOS_RESPALDO__ = "
        + data
        + ";\n</script>\n"
        + END
    )
    INDEX.write_text(html[:i] + block + html[j + len(END):], encoding="utf-8")
    print(f"Datos incrustados actualizados en {INDEX.name} ({len(semesters)} semestres, {len(pendientes.get('lecturas', []))} pendientes)")


if __name__ == "__main__":
    main()
