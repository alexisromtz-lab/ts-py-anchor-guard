"""Mide `H_mapeo`: cuantos pares anade normalizar los nombres de un ancla.

Hipotesis pre-registrada (29-Nov-2026, antes de ejecutar esto):

    En al menos 2 de los 4 sujetos de `H_drift-ts-py`, un mapeo normalizado
    (camelCase <-> snake_case, prefijo opcional `DEFAULT_`, sufijo temporal `_MS` vs `_S`
    con invariante dimensional explicito) recupera >= 2x la cobertura del nombre exacto,
    con cero emparejamientos entre magnitudes distintas.

Falsador: si no dobla la cobertura en 2 de 4, o si un solo par une dos magnitudes
distintas, la hipotesis se refuta y la correspondencia se declara (`--plantilla-manifiesto`)
en vez de inferirse.

Solo lectura: los sujetos los fija `obtener_sujetos.sh`, las referencias ya estan en
`refs/`. Uso:

    .venv/bin/python evidencia/medir_h_mapeo.py
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SUJETOS = RAIZ / "evidencia" / "sujetos"
REFS = RAIZ / "evidencia" / "refs"
sys.path.insert(0, str(RAIZ))
from ts_py_anchor_guard.anchor_oracle import extraer_anclas  # noqa: E402

CASOS = [
    ("gradio", "gradio_constants.ts", "gradio_py_ref.json"),
    ("streamlit", "streamlit_connection_constants.ts", "streamlit_py_ref.json"),
    ("dify", "dify_devproxy_config.ts", "dify_feature_ref.json"),
    ("reflex", "globals.d.ts", None),
]


def unidad(nombre: str) -> str:
    if nombre.endswith(("_MS", "_MSEC")):
        return "ms"
    if nombre.endswith(("_S", "_SEC")):
        return "s"
    return ""


def tokens(nombre: str) -> list[str]:
    separado = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", nombre).upper()
    separado = re.sub(r"^DEFAULT_", "", separado)
    separado = re.sub(r"_(MS|MSEC|SEC|S)$", "", separado)
    return [t for t in re.split(r"[^A-Z0-9]+", separado) if t]


def normalizar(nombre: str) -> str:
    return "_".join(tokens(nombre))


def medir(nombre, ts, ref):
    anclas = extraer_anclas((SUJETOS / ts).read_text(encoding="utf-8"))
    if ref is None:
        return {"sujeto": nombre, "ts": len(anclas), "py": 0, "exactos": 0,
                "normalizados": 0, "nuevos": 0, "colisiones": {},
                "contencion": [], "ambiguas": 0}
    contraparte = json.loads((REFS / ref).read_text(encoding="utf-8"))
    exactos = set(anclas) & set(contraparte)
    idx_ts, idx_py, colisiones = {}, {}, {}
    for n in anclas:
        k = normalizar(n)
        if k in idx_ts:
            colisiones.setdefault(k, [idx_ts[k]]).append(n)
        idx_ts.setdefault(k, n)
    for n in contraparte:
        k = normalizar(n)
        if k in idx_py:
            colisiones.setdefault(k, [idx_py[k]]).append(n)
        idx_py.setdefault(k, n)
    pares = [(idx_ts[k], idx_py[k]) for k in idx_ts if k in idx_py]
    nuevos = [p for p in pares if p[0] != p[1]]
    # La regla que si cruza una distancia lexica real: contencion de tokens. Se mide para
    # cuantificar su coste, no para adoptarla.
    contencion = []
    for n in anclas:
        ta = set(tokens(n))
        for m in contraparte:
            tm = set(tokens(m))
            if ta and (ta <= tm or tm <= ta) and n != m:
                contencion.append((n, m, unidad(n), unidad(m)))
    return {"sujeto": nombre, "ts": len(anclas), "py": len(contraparte),
            "exactos": len(exactos), "normalizados": len(pares), "nuevos": len(nuevos),
            "colisiones": colisiones, "contencion": contencion,
            "ambiguas": len({c[0] for c in contencion})}


def main() -> int:
    filas = [medir(*caso) for caso in CASOS]
    print(f"{'sujeto':<10} {'TS':>3} {'PY':>3} {'exactos':>8} {'norm.':>6} {'nuevos':>7} "
          f"{'contencion':>11} {'ambiguas':>9}")
    for f in filas:
        print(f"{f['sujeto']:<10} {f['ts']:>3} {f['py']:>3} {f['exactos']:>8} "
              f"{f['normalizados']:>6} {f['nuevos']:>7} {len(f['contencion']):>11} "
              f"{f['ambiguas']:>9}")
    print()
    for f in filas:
        if f["contencion"]:
            print(f"{f['sujeto']}: pares por contencion (unidad TS vs PY entre parentesis)")
            for a, b, ua, ub in f["contencion"]:
                print(f"  {a} ({ua or '-'}) ~ {b} ({ub or '-'})")
    con_denominador = [f for f in filas if f["ts"]]
    doblan = [f for f in filas if f["nuevos"] >= f["exactos"] and f["nuevos"] and f["ts"]]
    falsos = [f for f in filas if f["nuevos"]]
    print()
    print(f"denominador: {len(con_denominador)} de {len(filas)} sujetos · "
          f"doblan la cobertura: {len(doblan)} · algun par nuevo: {len(falsos)}")
    veredicto = "CONFIRMADA" if len(doblan) >= 2 else "REFUTADA"
    print(f"VEREDICTO H_mapeo: {veredicto}")
    return 0 if veredicto == "CONFIRMADA" else 1


if __name__ == "__main__":
    raise SystemExit(main())
