# Oráculo empírico TS↔Python — `H_drift-ts-py`

Medido el 29-Nov-2026 con este repositorio en `main` (`e544b62` + los dos arreglos del lector que
esta misma medición exigió). Los doce recibos se reproducen con `sh evidencia/reproducir.sh`, que
antes baja cada sujeto a su commit exacto con `evidencia/obtener_sujetos.sh`. Los sujetos no se
commitean: `refs/` guarda la referencia derivada y `manifiestos/` la correspondencia firmada, que es
lo que se mide.

## Qué se mide

**Hipótesis.** En frameworks híbridos que mantienen clientes/runtimes en TypeScript y motores en
Python, al menos 2 de 4 pares presentan deriva silenciosa o asimetría de cobertura en constantes
críticas (timeouts, límites de reintento, tamaños de buffer, puertos) al auditarlos con
`ts-py-anchor-guard --exigir-cobertura-total`.

**Falsador.** Si los 4 pares dan `CONFORME` con cobertura total (`peor error absoluto == 0.000e+00`
y cero anclas ausentes), la deriva preexistente es rara y la guarda se posiciona sólo como medida
preventiva de CI.

## Método

1. **Universos declarados.** Lado TS: el archivo de constantes que el propio repositorio publica como
   tal. Lado Python: los módulos que el mapa de importaciones del mismo repo señala como contraparte
   (configuración del servidor, utilidades del cliente, constantes base). Nada se adivina por nombre
   de archivo: cada ruta va con su `HEAD`.
2. **Contraparte Python como referencia.** `evidencia/extraer_literales.py` (58 líneas, stdlib
   `ast`) extrae `NOMBRE = <literal>` de nivel de módulo y publica los omitidos; los valores no
   representables en JSON se declaran en lugar de convertirse. Su salida para cada sujeto está en
   `evidencia/refs/` y se regenera con el mismo comando: las tres se reprodujeron idénticas el
   29-Nov-2026 partiendo de los sujetos recién bajados.
3. **Dos preguntas distintas, dos comandos distintos.** La *cobertura por nombre* se mide con
   `--exigir-cobertura-total`, que es **bidireccional**: nombra en el recibo las constantes de
   cualquiera de los dos lados que no tienen par. La *deriva* se mide con un `--manifest`, cuyo
   `mapeos` convierte un par de nombres distintos en una afirmación medible.

## Tabla de los cinco sujetos

| sujeto | HEAD | superficie TS | anclas TS (decl./leídas/evaluables) | contraparte Python | nombres comunes | deriva | cobertura |
|---|---|---|---|---|---|---|---|
| `gradio-app/gradio` | `6265530` | `client/js/src/constants.ts` | 37 / 37 / 36 | `client/python/gradio_client/{utils,client,data_classes}.py` (21 literales) | 15 | **RC 1** · 3 de texto divergentes | 15/37 = 40,5 % |
| `streamlit/streamlit` | `04884fb` | `frontend/connection/src/constants.ts` | 14 / 12 / 11 | `lib/streamlit/web/server/starlette/starlette_server_config.py` (12) | 0 | **RC 1** · `PING_TIMEOUT_MS` 15 000 vs 30 000 · `peor_rel` 0,5 | 0/12 |
| `langgenius/dify` | `71b525f` | `packages/dev-proxy/src/config.ts` | 15 / 10 / 6 | `api/configs/feature/__init__.py` (3) | 0 | **RC 2** · número contra texto | 0/3 |
| `reflex-dev/reflex` | `6f5c39c` | `packages/reflex-frontend/types/globals.d.ts` | 0 / 0 / 0 | `packages/reflex-base/src/reflex_base/constants/base.py` (`INTERVAL = 25`, `:362`) | — | **NO_MEDIDO** | — |
| PostHog HogVM | pestaña 8 | constantes del cliente | — | intérprete HogVM | — | **RC 2** · `DEFAULT_MAX_ASYNC_STEPS` ausente | — |

La fila de PostHog es el recibo de la pestaña 8 y **no se re-midió aquí**; las cuatro primeras son de
primera mano y cada una se reproduce con un bloque de `reproducir.sh`.

## Recibos

**S1 · gradio.** El censo lee las 37 anclas y evalúa 36; la 37ª es la única plantilla que interpola
(`SPACE_NOT_FOUND_MSG`). Sobre los 15 nombres que ambos lados declaran, tres divergen:

```
DIVERGE API_INFO_URL · texto · obtenido 'info' esperado 'info?all_endpoints=True' · igualdad exacta
DIVERGE API_URL · texto · obtenido 'predict/' esperado 'api/predict/' · igualdad exacta
DIVERGE HEARTBEAT_URL · texto · obtenido 'heartbeat' esperado 'heartbeat/{session_hash}' · igualdad exacta
```

La cobertura total nombra las 6 constantes que sólo existen en Python (`FILE_DATA_FORMATS`,
`HEARTBEAT_RETRY_DELAY_MAX`, `HEARTBEAT_RETRY_DELAY_MIN`, `HEARTBEAT_RETRY_RESET_AFTER`,
`STATE_COMPONENT`, `WS_URL`), y las 22 que sólo existen en TS son las `*_MSG` y las rutas de
composición. Un cambio de contrato en `SSE_URL` o en `HEARTBEAT_URL` cambia el número de anclas que
el cliente y el servidor comparten sin que ninguna prueba de ninguno de los dos lados lo note.

**S2 · streamlit.** El par no comparte **ningún** nombre: el cliente habla de `PING_*_MS` y el
servidor de `DEFAULT_WEBSOCKET_PING_*`. La cobertura por nombre es 0/12 y no es un artefacto del
instrumento: son dos vocabularios. El `mapeos` del manifiesto declara el único par semántico que sus
nombres y unidades permiten (`PING_TIMEOUT_MS` ms ↔ `DEFAULT_WEBSOCKET_PING_TIMEOUT` s × 1000) y el
resultado es una deriva de 2×:

```
DIVERGE streamlit-connection-ping · PING_TIMEOUT_MS · obtenido 15000.0 esperado 30000.0 · peor_rel 0.5
```

**S3 · dify.** El `dev-proxy` declara `DEFAULT_PROXY_PORT = 5001`; el lado Python no declara ese
número: lo tiene dentro de un texto, en `api/configs/feature/__init__.py:440`
(`TRIGGER_URL ... default="http://localhost:5001"`). El oráculo lo dice con su causa:

```
NO_MEDIDO dify-devproxy-port · ANCLA_NO_EVALUABLE · fuera del subconjunto legible:
  DEFAULT_PROXY_PORT (la referencia espera texto y el oraculo da float)
```

El control con la misma forma a ambos lados (`{"PUERTO": 5001}`) da `CONFORME`, así que el `RC 2` es
una afirmación sobre el sujeto y no sobre el lector.

**S4 · reflex.** El repositorio entero tiene dos archivos `.ts`: un `.d.ts` de contratos de `window` y
un hook. El censo del primero declara 0 anclas y el del segundo 0 evaluables. El número del ping vive
en Python (`INTERVAL = 25`); en TS sólo se declara su tipo (`PING: string`,
`types/globals.d.ts:12`). Es `NO_MEDIDO` en el sentido estricto: **no hay superficie numérica que
medir**, y eso es un dato sobre el sujeto, no un cero.

## Veredicto

**`H_drift-ts-py` no queda refutada: 3 de 4 sujetos medidos presentan deriva o asimetría.**

- Deriva silenciosa y medida: **2** (gradio, con 3 divergencias de texto; streamlit, con un timeout
  de ping que difiere al doble).
- Asimetría de cobertura en una constante crítica: **2** (gradio 15/37; dify 0/3, con el puerto
  guardado como subcadena de una URL).
- `NO_MEDIDO` por falta de superficie: **1** (reflex).

El falsador pedía cuatro verdes con cobertura total; hay uno (`dify` en su control interno, que mide
el lector y no al sujeto). Por tanto la guarda no es sólo preventiva: **encuentra defectos
preexistentes en repositorios de primera línea**, y el argumento de adopción es el que la hipótesis
predecía — `action.yml` en CI para equipos que mantienen SDK duales.

## Dos arreglos que la medición exigió, y un hueco que ella misma destapó

1. **Plantilla sin sustitución** (`anchor_oracle._TOKEN`). Una plantilla con backtick y sin `${` denota
   la misma cadena que unas comillas. Se rechazaba como `PLANTILLA_LITERAL`: en `gradio` eso leía 18
   anclas evaluables donde hay 36. Falsado por
   `tests/test_anchor_oracle.py::test_la_plantilla_sin_sustitucion_es_el_mismo_texto` y por el
   autotest del módulo, que ahora usa una plantilla **con** interpolación para el caso estructural.
2. **Causa nombrada en el recibo.** `ANCLA_NO_EVALUABLE` publicaba sólo los nombres: el `RC 2` de
   dify decía «fuera del subconjunto legible» sobre un ancla que sí se había leído. El motivo por
   ancla ya se calculaba y se descartaba; ahora viaja en el `detalle`. Falsado por
   `tests/test_anchor_oracle.py::test_un_no_evaluable_publica_su_motivo`.
3. **Denominador vacío: cerrado en `0.10.1`.** Un censo sobre una superficie vacía imprimía
   `0 declarada(s) · 0 leida(s) (NO_MEDIDO)` y devolvía **RC 0**: el texto sabía que no había medido
   y el código decía conforme. Es el caso de `reflex`. Ahora las dos salidas —texto y `--json`, que
   sigue siendo parseable en `stdout`— responden `NO_MEDIDO · DENOMINADOR_VACIO`, RC `2`. Falsado por
   `tests/test_anchor_oracle.py::test_un_censo_sin_denominador_es_no_medido`, que corre ambas y falla
   contra `0`. La moratoria de la pestaña 8 era no mover la semántica de RC dentro del acto de un
   release; éste es su acto propio.

## `H_mapeo` — la correspondencia se declara, no se adivina

**Hipótesis pre-registrada** (antes de ejecutar, 29-Nov-2026): en al menos 2 de los 4 sujetos, un
mapeo normalizado (camelCase ↔ snake_case, prefijo `DEFAULT_`, sufijo temporal `_MS`/`_S` con
invariante dimensional explícito) recupera **≥2×** la cobertura del nombre exacto con cero
emparejamientos entre magnitudes distintas.

**Falsador:** si no dobla la cobertura en 2 de 4, o si un solo par une dos magnitudes distintas, la
correspondencia se declara y no se infiere.

Medido con `evidencia/medir_h_mapeo.py` (solo lectura sobre `sujetos/` y `refs/`):

| sujeto | TS | PY | nombre exacto | normalizado | nuevos | contención | anclas ambiguas |
|---|---|---|---|---|---|---|---|
| `gradio` | 37 | 21 | 15 | 15 | **0** | 18 | 9 |
| `streamlit` | 12 | 12 | 0 | 0 | **0** | 2 | 2 |
| `dify` | 10 | 3 | 0 | 0 | **0** | 0 | 0 |
| `reflex` | 0 | 0 | — | — | — | — | — |

**Veredicto: `H_mapeo` REFUTADA.** Cero pares nuevos en los 3 sujetos con denominador; la
normalización declarada no mueve ni una celda. El motivo es de vocabulario, no de ortografía: donde
falta el par, la distancia no es `camelCase` contra `snake_case` sino **otra palabra** —
`PING_TIMEOUT_MS` contra `DEFAULT_WEBSOCKET_PING_TIMEOUT`, y en dify el número ni siquiera es una
constante Python sino una subcadena de una URL.

**El coste de la regla que sí cruza esa distancia**, medida para no volver a proponerla: contención
de tokens. En `gradio` empareja 18 de 37 anclas —todas falsas, variantes de composición de URL
(`API_URL ~ API_INFO_URL`, `SSE_URL ~ SSE_DATA_URL_V0`)— y deja 9 anclas peleando por nombres
distintos. En `streamlit` produce 2 pares para un solo nombre Python: `PING_TIMEOUT_MS` es el par
correcto (con factor 1000 declarado) y `WEBSOCKET_TIMEOUT_MS` es un falso. Un 50 % de falsos y una
ambigüedad por nombre no es una heurística: es una lotería.

**Decisión dictada por la medición.** No se integra normalización difusa. Se publica
`--plantilla-manifiesto`: emite el esqueleto del manifiesto con **una celda vacía por ancla sin par
exacto**, la expresión declarada como pista, y `exigir_cobertura_total: true`. Lo que queda por
rellenar a mano, medido sobre los mismos sujetos: **22 celdas** en gradio, **12** en streamlit,
**10** en dify. Una plantilla sin rellenar no corre: `manifiesto.cargar` nombra cada celda en blanco.
Falsado por `tests/test_anchor_oracle.py::PlantillaDeManifiestoTest` (4 casos: celdas contadas y no
adivinadas, plantilla vacía rechazada por el manifiesto, denominador vacío ⇒ `NO_MEDIDO`, aridad).

**Lo que la medición no ejercitó:** la guardia dimensional `_MS`/`_S` no se disparó ni una vez —
cero pares normalizados nuevos en tres sujetos. Queda como invariante declarado en el falsador, sin
evidencia empírica a su favor en este corpus.

## 0.10.3 — la precedencia publicada, medida en el mismo sujeto

El recibo publica desde `0.9.x` que **una divergencia medida manda sobre un hueco**. No era cierto
para el hueco `ANCLA_NO_DECLARADA`: la comprobación de nombres ausentes iba antes que la de
divergencias, así que un sujeto que divergía *y además* dejaba nombres sin declarar devolvía `2` con
el hueco impreso y la divergencia callada — dentro de `--json`, fuera de la línea.

Apareció reproduciendo el recibo de S1 para un lector, no en el fixture. Con los sujetos de este
documento (`gradio@6265530`, referencia extraída de los tres `.py`), `0.10.2` imprimía **sólo**:

```
NO_MEDIDO · ANCLA_NO_DECLARADA · la fuente no declara FILE_DATA_FORMATS, HEARTBEAT_RETRY_DELAY_MAX, HEARTBEAT_RETRY_DELAY_MIN, HEARTBEAT_RETRY_RESET_AFTER, STATE_COMPONENT, WS_URL
RC=2
```

y el mismo comando en `0.10.3` imprime las tres divergencias de texto y, en `stderr`, el hueco:

```
DIVERGE API_INFO_URL · texto · obtenido 'info' esperado 'info?all_endpoints=True' · igualdad exacta
DIVERGE API_URL · texto · obtenido 'predict/' esperado 'api/predict/' · igualdad exacta
DIVERGE HEARTBEAT_URL · texto · obtenido 'heartbeat' esperado 'heartbeat/{session_hash}' · igualdad exacta
NO_MEDIDO · ANCLA_NO_DECLARADA · la fuente no declara FILE_DATA_FORMATS, HEARTBEAT_RETRY_DELAY_MAX, HEARTBEAT_RETRY_DELAY_MIN, HEARTBEAT_RETRY_RESET_AFTER, STATE_COMPONENT, WS_URL
RC=1
```

S2 y S3 no cambian (`2`), porque en ellos el número de nombres compartidos es **cero** y sin
divergencia no hay nada que preceda al hueco: es el control de que el arreglo no convierte un hueco
en verde. Falsado por
`tests/test_anchor_oracle.py::test_una_divergencia_manda_sobre_un_nombre_que_la_fuente_no_declara` y
`::test_la_cli_publica_la_divergencia_y_el_hueco_en_la_misma_corrida`.

## 0.10.4 · el recibo que un desconocido puede correr

Los cuatro manifiestos de demostración de `evidencia/manifiestos/` apuntaban a `../sujetos/…` y a
`../refs/…`, y `evidencia/sujetos/` está en `.gitignore`: quien descargaba el JSON obtenía
`INSUMO_FALTA` y **nunca** veía la divergencia que el propio documento describe. El fallo no era de
lectura, era de superficie: el recibo se podía leer y no se podía reproducir.

Un par acepta ahora sus dos entradas embebidas — `"fuente": {"texto": …}` y `"referencia":
{nombre: valor}` — y las dos formas (ruta y embebida) se mezclan por par. La clave opcional
`procedencia` (texto, se rechaza si no lo es) nombra repo, commit y ruta del extracto: un recibo con
las entradas embebidas es una medición sin sujeto si no dice de dónde salió. `totales.embebidos`
cuenta los pares que no necesitaron archivo.

Medido en un directorio que contenía **un solo archivo**, copiado desde el árbol:

```
$ cd $(mktemp -d) && cp .../evidencia/manifiestos/streamlit_ping.json m.json && ls
m.json
$ PYTHONPATH=<árbol> python3.12 -m ts_py_anchor_guard.anchor_oracle --manifest m.json; echo rc=$?
DIVERGE streamlit-connection-ping · PING_TIMEOUT_MS · obtenido 15000 esperado 30000.0 · peor_rel 0.5
MANIFIESTO · 1 par(es) · 0 conforme(s) · 1 divergente(s) · 0 no medido(s) · 1 declarada(s) · 1 comparada(s) · 0 omitida(s) · 0 ignorada(s)
rc=1
```

El extracto en línea se evalúa con `node` (el lector por defecto cuando está en `PATH`) y por eso la
cifra sale entera; el manifiesto `streamlit.json` por ruta, medido en S2, cayó en el lector estático y
salió `15000.0` con el mismo `peor_rel 0.5`. Es el mismo par y la misma deriva: cambia el lector, y
la fila `DIVERGE` no lo nombra — sólo `CONFORME` lo hace. Se documenta, no se maquilla; la asimetría
queda como deuda de 0.10.5.

`gradio_urls.json` en las mismas condiciones: `3 declarada(s) · 3 comparada(s) · 0 omitida(s)` y las
tres divergencias de texto de S1 (`API_URL`, `API_INFO_URL`, `HEARTBEAT_URL`). Los extractos son las
líneas medidas, no los archivos enteros, y la procedencia lleva el SHA completo del sujeto.

El mismo acto dejó de imprimir `punto None` al lado de una constante en el recibo de manifiesto: un
punto es estado de una función, y un `None` ahí se lee como defecto del instrumento cuando es
ausencia de la magnitud.

Falsado por `tests/test_manifiesto.py::ManifiestoAutonomoTest` — cinco pruebas, de las cuales la que
copia el JSON **publicado** a un directorio vacío es la única que se pone roja si un manifiesto de
demostración vuelve a apuntar a `../sujetos/`.
