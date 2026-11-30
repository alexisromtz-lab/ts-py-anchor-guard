#!/bin/sh
# Fetch the five subjects at the exact commits the receipts were measured on.
# They are not committed here: what a repository publishes is its own, and a copy of a
# third-party file inside this tree would be a second source of truth about another project.
# The measurement is the derived reference in `refs/`, not the subject.
set -eu
DEST="$(dirname "$0")/sujetos"
mkdir -p "$DEST"
BASE=https://raw.githubusercontent.com

bajar() {
    destino="$1"; url="$2"
    if [ -f "$DEST/$destino" ]; then echo "ya esta  $destino"; return 0; fi
    curl -fsSL "$url" -o "$DEST/$destino"
    echo "bajado    $destino"
}

# gradio-app/gradio@6265530 (sha256 of constants.ts: 6c5cd66edb76fb17e7ba94e81908b8f46709651abd940091866928b497de5db2)
G=$BASE/gradio-app/gradio/626553066c5309d94fedd21bf5e3a7e7ec50b269
bajar gradio_constants.ts            "$G/client/js/src/constants.ts"
bajar gradio_client_utils.py         "$G/client/python/gradio_client/utils.py"
bajar gradio_client_client.py        "$G/client/python/gradio_client/client.py"
bajar gradio_client_data_classes.py  "$G/client/python/gradio_client/data_classes.py"

# streamlit/streamlit@04884fb
S=$BASE/streamlit/streamlit/04884fb17d902c5e8066f60bc4bcc16b371f3ab6
bajar streamlit_connection_constants.ts "$S/frontend/connection/src/constants.ts"
bajar streamlit_server_config.py        "$S/lib/streamlit/web/server/starlette/starlette_server_config.py"

# langgenius/dify@71b525f
D=$BASE/langgenius/dify/71b525f1b054f16bfd8337982ff081525b8b1d73
bajar dify_devproxy_config.ts "$D/packages/dev-proxy/src/config.ts"
bajar dify_feature_init.py    "$D/api/configs/feature/__init__.py"

# reflex-dev/reflex@6f5c39c
R=$BASE/reflex-dev/reflex/6f5c39caccff287453de94b41ed6af9a3cc6f0f9
bajar globals.d.ts "$R/packages/reflex-frontend/types/globals.d.ts"
bajar use-isomorphic-layout-effect.ts \
    "$R/packages/reflex-site-shared/src/reflex_site_shared/styles/assets/homepage/lib/use-isomorphic-layout-effect.ts"
