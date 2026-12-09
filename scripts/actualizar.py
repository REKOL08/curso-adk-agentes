#!/usr/bin/env python3
"""Actualiza el avance de un curso: progress.json, BITACORA.md y la tabla del README.

Uso:
  python scripts/actualizar.py <id-actividad> <estado> ["nota"] ["evidencia"]
  python scripts/actualizar.py nota "texto libre para la bitacora"
  python scripts/actualizar.py render

Estados validos: pendiente, en_curso, completado, omitido.
Regla: marca "completado" solo si hay confirmacion de la persona o evidencia
(captura, codigo ejecutado, insignia). Sin evidencia, usa "en_curso".
"""
import json
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROGRESO = RAIZ / "progress.json"
BITACORA = RAIZ / "BITACORA.md"
README = RAIZ / "README.md"
ESTADOS = {"pendiente", "en_curso", "completado", "omitido"}
ICONO = {"pendiente": "⬜", "en_curso": "🟡", "completado": "✅", "omitido": "⏭️"}
INICIO, FIN = "<!-- PROGRESO:INICIO -->", "<!-- PROGRESO:FIN -->"


def cargar():
    return json.loads(PROGRESO.read_text(encoding="utf-8"))


def recalcular(datos):
    acts = datos["actividades"]
    validas = [a for a in acts if a["estado"] != "omitido"]
    hechas = [a for a in validas if a["estado"] == "completado"]
    datos["porcentaje"] = round(100 * len(hechas) / len(validas)) if validas else 0
    if validas and len(hechas) == len(validas):
        datos["estado"] = "completado"
    elif any(a["estado"] in ("en_curso", "completado") for a in acts):
        datos["estado"] = "en_curso"
    else:
        datos["estado"] = "no_iniciado"
    datos["actualizado"] = date.today().isoformat()


def renderizar(datos):
    filas = ["| # | Actividad | Tipo | Req. | Estado | Fecha | Evidencia |", "|---|---|---|---|---|---|---|"]
    for i, a in enumerate(datos["actividades"], 1):
        ev = a.get("evidencia") or ""
        filas.append(
            f"| {i} | {a['titulo']} | {a['tipo']} | {'sí' if a.get('obligatoria') else 'no'} | "
            f"{ICONO[a['estado']]} {a['estado']} | {a.get('fecha') or ''} | {ev} |"
        )
    bloque = (
        f"{INICIO}\n**Avance: {datos['porcentaje']}%** · estado: `{datos['estado']}` · "
        f"actualizado: {datos['actualizado']}\n\n" + "\n".join(filas) + f"\n{FIN}"
    )
    texto = README.read_text(encoding="utf-8")
    if INICIO in texto and FIN in texto:
        antes = texto.split(INICIO)[0]
        despues = texto.split(FIN)[1]
        texto = antes + bloque + despues
    else:
        texto += "\n" + bloque + "\n"
    README.write_text(texto, encoding="utf-8")


def agregar_bitacora(linea):
    if not BITACORA.exists():
        BITACORA.write_text("# Bitácora\n\nRegistro cronológico (lo más reciente al final).\n\n", encoding="utf-8")
    with BITACORA.open("a", encoding="utf-8") as f:
        f.write(f"- {date.today().isoformat()} · {linea}\n")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    datos = cargar()
    if argv[1] == "render":
        recalcular(datos)
    elif argv[1] == "nota":
        agregar_bitacora(" ".join(argv[2:]))
        recalcular(datos)
    else:
        if len(argv) < 3 or argv[2] not in ESTADOS:
            print("Estado invalido. Usa:", ", ".join(sorted(ESTADOS)))
            return 1
        act = next((a for a in datos["actividades"] if a["id"] == argv[1]), None)
        if act is None:
            print("Actividad no encontrada. IDs:", ", ".join(a["id"] for a in datos["actividades"]))
            return 1
        act["estado"] = argv[2]
        act["fecha"] = date.today().isoformat()
        nota = argv[3] if len(argv) > 3 else ""
        if len(argv) > 4:
            act["evidencia"] = argv[4]
        if argv[2] == "completado" and not (act.get("evidencia") or nota):
            print("Para marcar completado indica una nota o evidencia.")
            return 1
        recalcular(datos)
        agregar_bitacora(f"[{act['id']}] {argv[2]}" + (f" — {nota}" if nota else ""))
    PROGRESO.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    renderizar(datos)
    print(f"OK · {datos['porcentaje']}% · {datos['estado']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
