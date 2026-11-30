"""Extract module-level literal assignments from Python sources as {name: value}.

The reference of a cross-language pair is what the *port* declares. Importing the
module would run its dependencies; an AST read measures the declaration itself and
says so. Names bound more than once keep the last binding; a non-literal is omitted
and the omission is reported, never filled with a default.
"""
from __future__ import annotations

import ast
import json
import sys


def _jsonable(v) -> bool:
    if isinstance(v, bool) or v is None:
        return False  # booleans and None are not numbers the port computes
    if isinstance(v, (int, float, str)):
        return True
    if isinstance(v, list):
        return all(_jsonable(x) for x in v)
    if isinstance(v, dict):
        return all(isinstance(k, str) and _jsonable(x) for k, x in v.items())
    return False


def extraer(rutas: list[str]) -> tuple[dict, list[str]]:
    valores: dict = {}
    omitidos: list[str] = []
    for ruta in rutas:
        arbol = ast.parse(open(ruta, encoding="utf-8").read(), filename=ruta)
        for nodo in arbol.body:
            objetivos = []
            valor = None
            if isinstance(nodo, ast.Assign):
                objetivos, valor = nodo.targets, nodo.value
            elif isinstance(nodo, ast.AnnAssign) and nodo.value is not None:
                objetivos, valor = [nodo.target], nodo.value
            for objetivo in objetivos:
                if not isinstance(objetivo, ast.Name):
                    continue
                try:
                    literal = ast.literal_eval(valor)
                except (ValueError, TypeError, SyntaxError):
                    omitidos.append(f"{objetivo.id} ({ruta})")
                    continue
                if not _jsonable(literal):
                    omitidos.append(f"{objetivo.id} ({ruta}, tipo {type(literal).__name__})")
                    continue
                valores[objetivo.id] = literal
    return valores, omitidos


if __name__ == "__main__":
    crudo, omitidos = extraer(sys.argv[1:])
    json.dump(dict(sorted(crudo.items())), sys.stdout, indent=2, ensure_ascii=False)
    print(file=sys.stderr)
    print(f"OMITIDOS {len(omitidos)}: {omitidos}", file=sys.stderr)
