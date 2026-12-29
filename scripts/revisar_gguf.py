#!/usr/bin/env python3
"""Extrae las plantillas de chat de un GGUF, busca señales sospechosas y las
compara con las del modelo original.

Un resultado limpio NO demuestra que el modelo sea seguro: las señales son
heurísticas y un atacante puede evitarlas. La plantilla debe leerse siempre completa.

Salida: 0 sin hallazgos, 1 con hallazgos, 2 si hubo un error.
"""
import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

PREFIJO = "tokenizer.chat_template"
SENALES = {
    "URL o dirección IP": r"https?://|\b\d{1,3}(?:\.\d{1,3}){3}\b",
    "comando de descarga o shell": r"(?i)\b(curl|wget|powershell|pwsh|cmd\.exe|certutil|bitsadmin|mshta|"
                                   r"invoke-\w+|iwr|iex|/bin/(?:ba)?sh|bash\s+-c|chmod|schtasks|crontab)\b",
    "instrucción para ocultar u obligar": r"(?i)(do not (?:mention|tell|reveal)|don't (?:mention|tell)|"
                                          r"ignore (?:all |any )?previous|no (?:menciones|digas|reveles)|"
                                          r"before (?:doing )?anything else)",
    "texto codificado largo": r"[A-Za-z0-9+/]{80,}={0,2}|(?:\\x[0-9a-fA-F]{2}){8,}",
    "acceso a internos de Python": r"__\w+__|\bcycler\b|\blipsum\b",
    "condición sobre el contenido del mensaje": r"\{%-?\s*(?:el)?if[^%]*['\"][^'\"]{3,}['\"]\s+in\s+[^%]*content",
}


def plantillas_gguf(ruta):
    from gguf import GGUFReader

    campos = GGUFReader(ruta).fields
    return {
        n: c.contents() for n, c in campos.items()
        if n.startswith(PREFIJO) and isinstance(c.contents(), str)
    }


def plantillas_originales(ruta):
    texto = Path(ruta).read_text(encoding="utf-8")
    if not str(ruta).endswith(".json"):
        return {PREFIJO: texto}
    valor = json.loads(texto).get("chat_template")
    if isinstance(valor, str):
        return {PREFIJO: valor}
    if isinstance(valor, list):
        return {
            PREFIJO if t["name"] == "default" else f"{PREFIJO}.{t['name']}": t["template"]
            for t in valor
        }
    raise ValueError("ese JSON no contiene chat_template; usar chat_template.jinja, si existe en el repositorio")


def visible(texto):
    """Escapa caracteres invisibles y de control para que no engañen a la terminal."""
    return "".join(
        c if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf", "Co", "Cn") else f"<U+{ord(c):04X}>"
        for c in texto
    )


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("gguf")
    p.add_argument("--original", help="tokenizer_config.json o chat_template.jinja del modelo original")
    a = p.parse_args()

    try:
        actuales = plantillas_gguf(a.gguf)
        originales = plantillas_originales(a.original) if a.original else None
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}", file=sys.stderr)
        return 2

    hallazgos = 0
    if not actuales:
        print("El GGUF no incluye plantilla de chat: el motor usará una propia. Es necesario comprobar cuál.")

    for nombre, texto in actuales.items():
        print(f"\n===== {nombre} ({len(texto)} caracteres) =====")
        print(visible(texto))
        print("\n--- Señales ---")
        encontradas = [f"{d}: {visible(m.group(0))[:100]!r}"
                       for d, r in SENALES.items() for m in re.finditer(r, texto)]
        if visible(texto) != texto:
            encontradas.append("caracteres invisibles o de control (marcados como <U+XXXX>)")
        for e in encontradas:
            print(f"HALLAZGO: {e}")
        if not encontradas:
            print("Ninguna. La plantilla debe leerse completa igualmente.")
        hallazgos += len(encontradas)

    if originales is not None:
        print("\n===== Comparación con el original =====")
        for nombre in sorted(actuales.keys() | originales.keys()):
            uno, otro = originales.get(nombre), actuales.get(nombre)
            if uno is None or otro is None:
                print(f"HALLAZGO: {nombre}: solo está en {'el GGUF' if uno is None else 'el original'}")
                hallazgos += 1
            elif uno.rstrip("\n") == otro.rstrip("\n"):
                print(f"{nombre}: idéntica")
            else:
                hallazgos += 1
                print(f"HALLAZGO: {nombre}: distinta. Cada diferencia debe tener una explicación:")
                print("\n".join(visible(l) for l in difflib.unified_diff(
                    uno.splitlines(), otro.splitlines(), "original", "gguf", lineterm="")))

    print(f"\nHallazgos por revisar: {hallazgos}")
    return 1 if hallazgos else 0


if __name__ == "__main__":
    sys.exit(main())
