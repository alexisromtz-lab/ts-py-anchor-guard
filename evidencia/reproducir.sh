#!/bin/sh
# Reproduce every receipt quoted in `oraculo_ts_py_20261129.md`, one block per subject.
# Run from the repository root: `sh evidencia/reproducir.sh`.
# Each block prints its own exit code: 0 conforming · 1 diverging · 2 not measured.
set -u
PY="${PYTHON:-python3}"
E="evidencia"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"

sh "$E/obtener_sujetos.sh" >/dev/null

bloque() {
    nombre="$1"; shift
    echo "=== $nombre"
    "$PY" -m ts_py_anchor_guard.anchor_oracle "$@" 2>&1
    echo "--- RC=$?"
}

# S1 gradio-app/gradio@6265530
bloque "S1 censo" --fuente "$E/sujetos/gradio_constants.ts" --censo
bloque "S1 nombres comunes (15)" --fuente "$E/sujetos/gradio_constants.ts" \
    --referencia "$E/refs/gradio_ref_comun.json"
bloque "S1 cobertura total" --fuente "$E/sujetos/gradio_constants.ts" \
    --referencia "$E/refs/gradio_py_ref.json" --exigir-cobertura-total

# S2 streamlit/streamlit@04884fb
bloque "S2 censo" --fuente "$E/sujetos/streamlit_connection_constants.ts" --censo
bloque "S2 cobertura total" --fuente "$E/sujetos/streamlit_connection_constants.ts" \
    --referencia "$E/refs/streamlit_py_ref.json" --exigir-cobertura-total
bloque "S2 deriva del ping (mapeo semantico)" --manifest "$E/manifiestos/streamlit.json"

# S3 langgenius/dify@71b525f
bloque "S3 censo" --fuente "$E/sujetos/dify_devproxy_config.ts" --censo
bloque "S3 cobertura total" --fuente "$E/sujetos/dify_devproxy_config.ts" \
    --referencia "$E/refs/dify_feature_ref.json" --exigir-cobertura-total
bloque "S3 el puerto es numero en TS y texto en PY" --manifest "$E/manifiestos/dify_texto.json"
bloque "S3 control: misma forma a ambos lados" --manifest "$E/manifiestos/dify_numero.json"

# S4 reflex-dev/reflex@6f5c39c
bloque "S4 censo globals.d.ts" --fuente "$E/sujetos/globals.d.ts" --censo
bloque "S4 censo hook" --fuente "$E/sujetos/use-isomorphic-layout-effect.ts" --censo
