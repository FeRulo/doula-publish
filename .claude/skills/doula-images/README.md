# doula-images

Genera carruseles de Instagram (1080×1350px) para `@ft.duranatalia` en el estilo de las imágenes existentes en `img/`.

## Requisitos

```bash
# Instalar dependencias en el venv del proyecto
uv venv .claude/skills/doula-images/.venv
source .claude/skills/doula-images/.venv/bin/activate
uv pip install -r .claude/skills/doula-images/scripts/requirements.txt
```

Variables de entorno necesarias:

| Variable | Para qué | Obligatorio |
|---|---|---|
| `ANTHROPIC_API_KEY` | Genera texto de slides (solo uso standalone desde terminal) | No (Claude Code lo reemplaza) |
| `GOOGLE_API_KEY` | Ilustraciones con Imagen 3 de Google | No (sin ella usa decoración Pillow) |

---

## Claude Code

Escribe cualquiera de estas frases en el chat:

```
crea imágenes sobre el vínculo prenatal
genera carousel de doula sobre la lactancia materna
crea slides de @ft.duranatalia sobre el dolor de parto
crea imágenes para el tema bienestar emocional
```

Claude detecta el skill automáticamente, extrae el tema y corre el script.

---

## Gemini CLI

```bash
# Desde la raíz del proyecto
gemini "crea imágenes sobre el vínculo prenatal"
```

Si Gemini no detecta el skill, llámalo como herramienta de shell:

```bash
gemini --tool bash "
.claude/skills/doula-images/.venv/bin/python \
  .claude/skills/doula-images/scripts/generate_images.py \
  --theme 'vínculo prenatal' \
  --slides 4 \
  --output ./img/
"
```

---

## Terminal (directo)

```bash
.claude/skills/doula-images/.venv/bin/python \
  .claude/skills/doula-images/scripts/generate_images.py \
  --theme "bienestar emocional en el embarazo" \
  --slides 4 \
  --style beige \
  --output ./img/
```

### Opciones

| Flag | Valores | Default | Descripción |
|---|---|---|---|
| `--theme` | texto libre | — | Tema o frase reflexiva (**obligatorio**) |
| `--slides` | `3` o `4` | `4` | Número de slides del carrusel |
| `--style` | `beige` o `white` | `beige` | Color de fondo |
| `--output` | ruta | `./img/` | Carpeta de salida |
| `--content-json` | string JSON | — | JSON `{"slides":[...]}` generado externamente (omite llamada a la API) |
| `--content-file` | ruta | — | Archivo JSON con `{"slides":[...]}` generado externamente |

### Ejemplos

```bash
# Serie mínima, fondo blanco (estilo científico)
python ... --theme "ejercicio y embarazo" --slides 3 --style white

# Serie completa, fondo cálido
python ... --theme "el poder de la respiración en el parto" --slides 4 --style beige
```

---

## Salida

Las imágenes se guardan como `img/<N>.<slide>.jpeg` donde `N` es el siguiente número de serie disponible.

```
img/
├── 1.0.jpeg  ← cover
├── 1.1.jpeg  ← body
├── 1.2.jpeg  ← body
├── 1.3.jpeg  ← closing
├── 2.0.jpeg
...
```
