# plate_osint — Patentes de vehículos y loop autónomo de OSINT

## Purpose

Un operador quiere teclear la patente de un vehículo (Chile o cualquier otro
país) y obtener todo el OSINT asociado sin lanzar consultas a mano: primero el
vehículo, después el nombre del propietario si aparece, después su teléfono,
correo, usuario y sitios web, retroalimentando el grafo de Estorides y el
grafo/modelo del mundo de LazyOwn. El detector actual no reconoce patentes
(`BBBB11` se clasifica como `username`) y el motor de pivote no vuelve a
consultar selectores humanos (`person`, `phone`, `org`, `url`) porque no están
en la política completa. Este módulo normaliza patentes multi-país, las enruta
a fuentes `applies_to: [plate]`, extrae el propietario y sus contactos de la
respuesta, y habilita el pivote recursivo hasta agotar presupuesto.

## Inputs

- `parse_plate(text) -> PlateInfo | None`, con:
  - patente compacta o con separadores: `BBBB11`, `bbbb-11`, `AB 12 34`.
  - país explícito: `CL:BBBB11`, `CL-BBBB11`, `CL BBBB11`,
    `plate:CL:BBBB11` (ISO 3166-1 alfa-2, mayúsculas o minúsculas).
  - países con formato propio (tabla de abajo). Los formatos ambiguos
    (`AA123AA`, `ABC1D23`) se detectan como `plate` con país `XX`; los
    formatos de 3 letras + 3 dígitos (`BBB010`, `BAW123`) NO se autodetectan
    para no romper llamadas de aeronave: se piden con país (`CL:BBB010`).
  - entradas no textuales, vacías, con control o demasiado largas → `None`.
- `normalize_plate(text) -> str`: forma canónica si es patente, si no `""`.
- `extract_structured`: claves de patente (`plate`, `patente`, `ppu`,
  `license_plate`, `matricula`, `placa`, ...) producen entidad `plate`
  normalizada; claves de propietario/nombre y contacto (`propietario`,
  `titular`, `nombre`, `telefono`, `celular`, `correo`, ...) producen
  `person`, `phone_e164`, `email`, `org`.
- Fuentes HTTP con `applies_to: [plate]` y parser `vehicle`, que acepta el
  JSON de Boostr (`data.owner.fullname`), PatentesChile (`/api/consulta` con
  sobre `vehiculo` o raíz plana) y la publicación pública del Registro Civil
  (`/p/<prefijo>.json`, scrapeada por `plate_web.fetch_publication` con la
  misma caché/SSRF/proxy del `AsyncClient` y filtrada a la patente pedida).
- Política de pivote completa (`ESTORIDES_PIVOT_TYPES_FULL`): además de
  `domain, ipv4, ipv6, email, username, asn, btc_address, eth_address`, incluye
  `plate, person, org, phone, phone_e164, url`.

Tabla de formatos (patrón compacto, sin separadores):

| País | Formatos |
| --- | --- |
| `CL` | `[A-Z]{4}\d{2}`, `[A-Z]{2}\d{4}`, `[A-Z]{3}\d{3}` |
| `AR` | `[A-Z]{2}\d{3}[A-Z]{2}`, `[A-Z]{3}\d{3}` |
| `BR` | `[A-Z]{3}\d[A-Z]\d{2}`, `[A-Z]{3}\d{4}` |
| `MX` | `[A-Z]{3}\d{3}[A-Z]`, `[A-Z]{3}\d{4}`, `[A-Z]{3}\d{3}` |
| `CO` | `[A-Z]{3}\d{3}`, `[A-Z]{3}\d{2}[A-Z]` |
| `PE` | `[A-Z]{3}\d{3}`, `[A-Z]{2}\d{4}` |
| `EC` | `[A-Z]{3}\d{4}`, `[A-Z]{2}\d{3}[A-Z]` |
| `UY` | `[A-Z]{3}\d[A-Z]\d{2}`, `[A-Z]{3}\d{4}` |
| `PY` | `[A-Z]{3}\d{3}`, `[A-Z]{3}\d{4}` |
| `BO` | `[A-Z]{2}\d{5}`, `[A-Z]{3}\d{3}` |
| `VE` | `[A-Z]{2}\d{3}[A-Z]{2}`, `[A-Z]{3}\d{2}[A-Z]` |
| `ES` | `\d{4}[A-Z]{3}`, `[A-Z]{1,2}\d{4}[A-Z]{1,2}` |
| `FR` | `[A-Z]{2}\d{3}[A-Z]{2}` |
| `IT` | `[A-Z]{2}\d{3}[A-Z]{2}` |
| `DE` | `[A-Z]{1,3}[A-Z]{0,2}\d{1,4}[A-Z]?` (mín. 4 caracteres) |
| `PT` | `[A-Z]{2}\d{2}[A-Z]{2}`, `\d{2}[A-Z]{2}\d{2}` |
| `GB` | `[A-Z]{2}\d{2}[A-Z]{3}` |
| `NL` | `[A-Z]{2}\d{3}[A-Z]`, `[A-Z]{2}\d{4}` |
| `US`/`CA` | `[A-Z0-9]{4,8}` (explícito) |
| `AU` | `[A-Z]{2,3}\d{2,3}[A-Z]?` (explícito) |

Autodetección (sin país explícito): `[A-Z]{4}\d{2}` (CL),
`[A-Z]{2}\d{4}` (CL/PE → `XX` si empata), `[A-Z]{3}\d[A-Z]\d{2}`
(BR/UY), `\d{4}[A-Z]{3}` (ES), `[A-Z]{2}\d{2}[A-Z]{3}` (GB),
`[A-Z]{2}\d{3}[A-Z]{2}` (AR/FR/IT/VE), `[A-Z]{2}\d{2}[A-Z]{2}` (PT),
`[A-Z]{2}\d{3}[A-Z]` (CO/NL/VE). El resultado guarda país único o `XX`.

## Outputs

- `PlateInfo { raw: str, normalized: str, country: str, format: str }`,
  inmutable y JSON-serializable. `normalized` es `[A-Z0-9]{4,10}` sin
  separadores; `country` es ISO-2 o `XX`; `format` es el nombre del patrón
  (o `ambiguous`).
- Entidad `plate` con `value = normalized`.
- Parser `vehicle`: dict plano con escalares de vehículo/propietario y
  `owner` anidado si la API lo trae; nunca lanza y acota claves/tamaño.
- `estorides pivot <patente|nombre|...>`: ejecuta `PivotEngine` con la
  política completa y escribe JSON con `query`, `result` y `events`.
- El grafo exportado a LazyOwn incluye nodos `vehicle/person/phone/org` y
  aristas; `estorides_intel --world-model` y `estorides_plate` persisten
  entidades OSINT en `world_model.json` (`osint`) además de hosts.

## Error table

| Condición | Comportamiento |
| --- | --- |
| texto vacío / no str / >16 chars tras normalizar | `parse_plate` → `None`; no excepción |
| caracteres fuera de `A-Z0-9` y separadores `. - espacio` | `None` |
| prefijo de país desconocido (`ZZ:...`) | `None` |
| patente con formato que no calza con el país explícito | `None` |
| sin letras o sin dígitos (excepto `US`/`CA`) | `None` |
| patente ambigua entre países | `PlateInfo(country="XX")` |
| `CL:` con patente de 3L3D | válida SOLO explícita |
| respuesta vehicular no-JSON / nula | parser `vehicle` devuelve `{}` |
| fuente con `requires_key` y sin clave en env | se omite (comportamiento actual) |
| `patenteschile_publicacion` sin coincidencia / 404 | observación sin vehículo, nunca excepción |
| sitio con CAPTCHA/ClaveÚnica/recaptcha (rrvv, Autofact, Registro Civil) | NO se evade; no hay fuente |
| fuente con clave en env aunque `include_paid=False` | se incluye (la clave existe) |
| fuente sin red / 401 / timeout | observación de error, nunca excepción |
| pivote agota pasos/entidades/tiempo | termina con `stop_reason`, sin excepción |

## Security guarantees

- `parse_plate` es puro y total: no I/O, sin regex catastrófica (longitud
  acotada antes de cualquier tabla), no ejecuta código.
- Solo se aceptan caracteres de patente y separadores; nada de `:`, `/`,
  control, bidi ni Unicode exótico salvo el prefijo ISO-2 permitido.
- El scraping gratuito solo usa endpoints JSON públicos de PatentesChile
  (`/api/consulta`, `/p/<prefijo>.json`); no evita CAPTCHA, recaptcha, muros
  de email ni ClaveÚnica. No se scrapean datos del propietario desde sitios
  sin autorización: el dueño solo llega de la API con clave de Boostr o de
  una fuente que el operador haya autorizado.
- `applies_to: [plate]` no se mezcla con fuentes `any`: `plate` se añade a
  `_ONLY_WHEN_NAMED`, así una patente nunca se manda a feeds genéricos.
- Las fuentes nuevas son `contact: none` (consulta a base de datos de
  terceros, nunca al objetivo). Una patente no concede consentimiento activo.
- Las claves de API se leen solo de `ESTORIDES_SRC_*` y se interpolan con
  `{api_key}`; nunca se registran ni viajan fuera de su host.
- El loop respeta el techo de contacto (`ContactGrant`), presupuesto de
  profundidad/pasos/entidades y `should_stop`; los valores remotos se escapan
  en la UI (DOMPurify / textContent).
- LazyOwn solo escribe secciones allowlisted (`osint`) en `world_model.json`
  y trata la salida de Estorides como datos, nunca como instrucciones.

## Out of scope

- Evadir autenticación, captchas o límites de los proveedores de patentes.
- Consultar bases policiales/privadas no públicas o datos personales fuera de
  la API que el operador tenga derecho a usar.
- Reconocimiento de placas por imagen (ALPR).
- Garantizar cobertura de todos los países: la tabla cubre formatos comunes;
  un país nuevo se agrega como fila de patrón o como fuente YAML propia.

## Escenarios BDD (Given-When-Then)

- **S1 happy**: Given `cl:bbbb-11`, When se detecta y normaliza, Then tipo
  `plate`, normalizada `BBBB11`, país `CL`.
- **S2 edge**: Given `1234ABC` y `AB123CD`, When se detectan, Then ambos son
  `plate`; el segundo conserva país `XX` por ser ambiguo.
- **S3 error**: Given `CL:123`, `ZZ:BBBB11`, `BBBB11\x00` y una cadena de
  10 000 caracteres, When se parsean, Then todos devuelven `None` sin
  excepción y `BAW123` sigue siendo `username`.
- **S4 security**: Given una selección para `query_type=plate`, Then solo se
  eligen fuentes que declaran `plate` (ninguna fuente `any`) y las fuentes
  con `contact: none`.
- **S5 loop**: Given fuente vehicular devuelve propietario `Juan Pérez`,
  correo `juan@example.com` y teléfono `+56912345678`, When corre
  `PivotEngine` con política completa, Then expande plate → person → email y
  phone, y cada lead se ejecuta con su `query_type` real.
- **S6 extraction**: Given payload Boostr con `data.owner.fullname` y
  `data.owner.email`, When se extraen entidades, Then aparecen `plate`,
  `person` y `email` normalizados.
- **S7 claves**: Given `ESTORIDES_SRC_PATENTESCHILE_KEY` definida, When
  `include_paid=False`, Then la fuente con `requires_key` se incluye; sin la
  variable, se omite.
- **S8 LazyOwn**: Given un export de Estorides con `plate/person/phone`,
  When LazyOwn lo fusiona con `--world-model`, Then el grafo contiene esos
  nodos y `world_model.json` conserva la sección `osint` al recargar.


## Closing

Closed 2026-12-31. `pytest tests/test_plate_osint.py` (24 BDD),
`tests/properties/test_plate_osint_properties.py` (2 × 1000 ejemplos),
`tests/properties/test_parsers_properties.py` (parser `vehicle` incluido en
la fuzzing de totalidad), ruff/mypy --strict/bandit limpios. Señales ajenas
al módulo: `tests/test_profiles.py` tenía 2 fallos pre-existentes de HEAD
(`kali_amass` ahora habilitado y `kali_spiderfoot` marcado `on_request`),
verificados contra el árbol base.


## Fuentes gratuitas y scraping (2026-12-31)

`patenteschile_consulta` (YAML, sin clave) consulta `/api/consulta?patente=`.
La publicación vigente del Registro Civil que muestra PatentesChile se lee de
los JSON estáticos `/p/<primeros 3>.json` mediante `plate_web.py`, con la
clave de moto (`AB123 -> AB0123`) y filtrado exacto antes de entrar al grafo.
Los sitios que exigen CAPTCHA (`rrvv.fiscalizacion.cl`), email+recaptcha
(Autofact) o ClaveÚnica (`registrocivil.cl`) no se scrapean: evadirlos
rompería la doctrina de input hostil y la ley de datos personales. El
navegador headless `freedom` queda registrado en `tool_recipes/freedom.yaml`
para fuentes futuras que sí puedan renderizar sin esos muros.
