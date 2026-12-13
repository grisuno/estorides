# Crear tu propia fuente

Una fuente le dice a Estorides cómo preguntar algo: qué programa correr o qué
página consultar, y qué leer de la respuesta. Es un archivo de texto corto, en
formato YAML. No hace falta programar.

Tus fuentes se guardan en `~/.config/estorides/sources/`. Las que vienen con
Estorides no se tocan: si cambias una, se hace una copia tuya y siempre puedes
volver a la original.

## El camino fácil: la página

1. Abre Estorides con `estorides serve` y entra en **Sources**, arriba a la
   derecha.
2. Pulsa **New source** y elige un programa instalado. El botón **Its help**
   muestra sus opciones.
3. Escribe los argumentos, uno por línea. Pon `{query}` donde va el objetivo.
4. En **Try it**, escribe un objetivo tuyo y pulsa **Run test**. Verás la
   respuesta, lo que se leyó y lo que llegaría al grafo.
5. Cuando te sirva, pulsa **Save**. Se usa desde la siguiente búsqueda.

Si algo está mal, el aviso aparece junto al campo y dice cómo arreglarlo.

## El camino de la terminal

```bash
estorides tool list                           # programas que puedes usar
estorides source new mis_puertos --tool nmap  # crea un archivo con notas
estorides source validate                     # dice qué está mal y cómo arreglarlo
estorides source test mis_puertos 127.0.0.1   # la prueba
estorides source list --mine                  # tus fuentes
```

## Qué significa cada línea

| Línea | Qué poner |
| --- | --- |
| `name` | Nombre único: minúsculas, números y `_` |
| `category` | Grupo donde aparece en la lista |
| `contact` | `none` si no toca al objetivo, `broker` si lo toca un tercero, `active` si te conectas tú |
| `applies_to` | Qué le puedes dar: `domain`, `ipv4`, `cidr`, `email`, `username`, `phone`, `url`... |
| `tool` | El programa y sus argumentos, o la dirección web |
| `parse` | Cómo leer la respuesta |
| `reliability` | Cuánto te fías, de `A` (registro oficial) a `F` |

Los nombres que pones en `fields` importan: con `domain`, `ipv4`, `email` o
`username`, Estorides reconoce el dato y lo lleva al grafo.

## Cinco ejemplos

Cópialos en un archivo `.yaml` dentro de `~/.config/estorides/sources/`, o
pégalos en la página con **Import YAML**.

### 1. Un programa que escribe líneas

Se queda con las líneas que contienen `open`.

```yaml
name: puertos_rapidos
description: Los 100 puertos más comunes
category: Mis fuentes
contact: active
applies_to: [ipv4, domain]
tool:
  binary: nmap
  args: ["-F", "{query}"]
  timeout: 120
parse:
  format: lines
  match: "open"
```

### 2. Sacar columnas con un patrón

Cada `(?P<nombre>...)` se convierte en una columna.

```yaml
name: dueno_del_dominio
description: Correos y servidores que aparecen en whois
category: Mis fuentes
contact: none
applies_to: [domain]
tool:
  binary: whois
  args: ["{query}"]
  timeout: 60
parse:
  format: regex
  match: '(?i)name server:\s*(?P<domain>\S+)'
reliability: A
source_type: primary
```

### 3. Un programa que escribe un archivo

`{outdir}` es una carpeta privada que se borra al terminar.

```yaml
name: servicios_detallados
description: Puertos abiertos y qué programa responde en cada uno
category: Mis fuentes
contact: active
applies_to: [ipv4, domain]
on_request: true
tool:
  binary: nmap
  args: ["-sV", "--top-ports", "100", "-oX", "{outdir}/r.xml", "{query}"]
  output_file: "{outdir}/r.xml"
  timeout: 600
parse:
  format: xml
  each: ".//port"
  fields:
    port: "@portid"
    service: "service/@name"
    product: "service/@product"
```

`on_request: true` hace que solo corra cuando un perfil la nombra. Sirve para
programas lentos o ruidosos.

### 4. Una página que responde JSON

```yaml
name: certificados
description: Nombres que aparecen en certificados públicos
category: Mis fuentes
contact: none
applies_to: [domain]
tool:
  url: "https://crt.sh/"
  params:
    q: "{query}"
    output: json
parse:
  format: json
  each: "*"
  fields:
    domain: common_name
    issued: not_before
```

### 5. Una página con tu clave

La clave nunca va en el archivo. Ponla en una variable que empiece con
`ESTORIDES_SRC_` antes de abrir Estorides:
`export ESTORIDES_SRC_MISITIO=tu-clave`.

```yaml
name: mi_sitio
description: Consulta con mi clave
category: Mis fuentes
contact: none
applies_to: [email]
requires_key: true
key_env: ESTORIDES_SRC_MISITIO
tool:
  url: "https://api.example.com/v1/people"
  headers:
    Authorization: "Bearer {api_key}"
  params:
    email: "{query}"
parse:
  format: json
  fields:
    person: name
    username: accounts.*.login
```

## Usar un programa que no está en la lista

```bash
estorides tool trust mi_programa
```

Se hace una sola vez, y solo desde la terminal: así, quien entre a la página no
puede hacer que tu computadora corra cualquier cosa. No se aceptan terminales
ni lenguajes como `bash` o `python`.

## Perfiles: varias fuentes en orden

Un perfil es una investigación lista. Va en `~/.config/estorides/profiles/`:

```yaml
name: mi_revision
description: Reviso uno de mis servidores
applies_to: [ipv4, domain]
contact: active
sources: [puertos_rapidos, servicios_detallados, dueno_del_dominio]
depth: 1
deadline: 900
```

Lo eliges junto al botón **Run**, o con
`estorides run 127.0.0.1 --profile mi_revision`.

## Si algo no sale

| Qué ves | Qué hacer |
| --- | --- |
| La fuente no aparece | `estorides source validate` dice qué línea corregir |
| `wrong-target` | Agrega ese tipo en `applies_to` |
| `consent-needed` | La fuente se conecta al objetivo: marca la casilla del permiso |
| `TOOL_NOT_FOUND` | `estorides tool install NOMBRE` |
| Respondió, pero no se leyó nada | Compara la respuesta con `parse`. En la terminal: `--raw` |
| `TOOL_TIMEOUT` | Sube `timeout`, o pide menos con los argumentos |

Escanea solo equipos tuyos, o con permiso escrito de quien los administra.
