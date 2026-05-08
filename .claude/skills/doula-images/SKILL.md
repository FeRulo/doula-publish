---
name: doula-images
description: >
  Use this skill when the user asks to "crea imágenes para [tema]",
  "genera carousel de doula", "crea slides de @ft.duranatalia",
  "genera imágenes sobre [frase reflexiva]", "crea imágenes con el diseño de doula",
  "crea un carousel sobre [tema]", or any request to create Instagram carousel
  images for the @ft.duranatalia doula account.
version: 2.0.0
---

# Skill: doula-images

Genera prompts listos para pegar en Gemini Pro que producen carruseles Instagram (1080×1350px) para @ft.duranatalia. No ejecuta scripts ni llama APIs — solo produce los prompts.

## Pasos

### 1. Extraer el tema
Identifica la **frase o tema central** del mensaje del usuario.

### 2. Determinar slides y estilo base
- **Slides**: default 4, rango 3–4. Usa 3 si el tema es simple, 4 para temas ricos.
- **Estilo base**: `beige` (default) o `white` (para temas de datos/ciencia).

### 3. Seleccionar paleta y composición (varía cada vez)

Elige una **paleta** y una **composición** distintas en cada ejecución. Rota entre ellas — nunca repitas la misma combinación consecutiva.

#### Paletas disponibles (elige 1)

| ID | Fondo | Texto | Acento | Decoración |
|---|---|---|---|---|
| `warm-sand` | `#F5EDD8` | `#5C3A1E` | `#C8A45A` | `#B45A32` |
| `dusty-rose` | `#F2E4DC` | `#6B2D2D` | `#D4967A` | `#9E4A3A` |
| `sage-cream` | `#EAE8DC` | `#3A4A2E` | `#8FA86A` | `#6B7A45` |
| `lavender-mist` | `#EDE8F0` | `#4A3060` | `#B09EC8` | `#7A5A9A` |
| `warm-terracotta` | `#EDD8C8` | `#5C2A10` | `#C87A3A` | `#A04020` |
| `mocha-cream` | `#E8DDD0` | `#3C2810` | `#A08060` | `#7A5040` |

Si el estilo base es `white`, usar fondo `#FAFAF7` manteniendo el resto de la paleta elegida.

#### Composiciones disponibles (elige 1)

| ID | Cover | Body slides | Closing |
|---|---|---|---|
| `centered-soft` | Ilustración centrada, texto abajo centrado | Texto centrado, ilustración como fondo suave translúcido | Texto centrado grande, swirls decorativos |
| `lateral-bold` | Ilustración izquierda (~45% ancho), texto alineado a la derecha | Texto izquierda, ilustración a la derecha, separados por línea de acento | Texto izquierda con línea decorativa vertical de acento |
| `full-illustration` | Ilustración full-bleed, overlay semitransparente, texto flotante centrado | Ilustración a sangre top ~60%, tarjeta de texto superpuesta bottom | Ilustración atmosférica full, texto blanco/claro centrado overlay |
| `minimal-text` | Solo decoración geométrica sutil (arcos, blobs), texto protagonista grande | Tarjeta de texto con patrón orgánico de fondo, sin ilustración | Tipografía muy grande, decoración minimalista puntual |

### 4. Generar contenido de los slides

Produce el contenido editorial (en español, tono cálido y empoderador):

```json
{
  "slides": [
    {
      "type": "cover",
      "headline": "FRASE PRINCIPAL EN MAYÚSCULAS (máx 10 palabras)",
      "subtitle": "subtítulo breve opcional",
      "emoji": "emoji relevante",
      "illustration": "descripción en inglés de la ilustración watercolor apropiada al tema"
    },
    {
      "type": "body",
      "headline": "TÍTULO EN MAYÚSCULAS",
      "body": "Párrafo reflexivo de 2-3 oraciones.",
      "bullets": ["punto clave 1", "punto clave 2", "punto clave 3"],
      "emoji": "emoji",
      "illustration": "descripción en inglés de ilustración watercolor complementaria"
    },
    {
      "type": "closing",
      "headline": "LLAMADA A LA ACCIÓN EN MAYÚSCULAS",
      "body": "Frase de cierre cálida y motivadora.",
      "emoji": "emoji de cierre",
      "illustration": "descripción en inglés de ilustración watercolor de cierre"
    }
  ]
}
```

El campo `illustration` describe la imagen que irá en el prompt: debe **armonizar con la paleta elegida** (misma gama de colores) y ser relevante al tema.

### 5. Generar los prompts para Gemini Pro

Construye un prompt por slide usando la paleta y composición elegidas. Los prompts van en **inglés**.

Anuncia primero la variante elegida:
> *Usando paleta **[ID]** con composición **[ID]***

---

#### Plantilla: slide `cover`

```
Instagram carousel slide, 1080x1350px portrait (4:5 ratio).

BACKGROUND: solid color [BG_COLOR from palette].

COMPOSITION ([composition-id]):
[Describe el layout según la composición elegida]:
  - centered-soft: Illustration centered vertically (~520x520px), text block below center.
  - lateral-bold: Illustration left side (~45% width), text right side, vertically centered.
  - full-illustration: Full-bleed illustration, semi-transparent overlay [ACCENT] 30% opacity over bottom half, text centered on overlay.
  - minimal-text: No illustration. Large organic blob [ACCENT] alpha 40% top-left. Text takes full center stage.

ILLUSTRATION (if applies): Minimalist watercolor flat illustration — [illustration field from JSON].
Palette: tones harmonizing with [BG_COLOR], [ACCENT], [DECORATION]. No text in illustration. Soft, dreamy, warm.

TEXT ELEMENTS (rendered as clean text, not part of illustration):
  - Large emoji [emoji] in color [DECORATION]
  - Headline: "[HEADLINE]" — bold uppercase sans-serif, color [TEXT_COLOR], large (≈88px equivalent)
  - Subtitle: "[subtitle]" — regular sans-serif, slightly faded (muted tone of [TEXT_COLOR]), small

BRANDING: Bottom-right corner — the text "@ft.duranatalia" only, in small regular sans-serif, muted tone of [TEXT_COLOR]. Do not add any numbers or percentages next to the handle.

DECORATIVE ACCENTS: 1-2 subtle organic swirl lines in [ACCENT], thin (2-3px), placed to not compete with text.

Overall style: minimal, elegant, warm earth tones, Instagram wellness aesthetic. No harsh borders. Breathable white space.
```

---

#### Plantilla: slide `body`

```
Instagram carousel slide, 1080x1350px portrait (4:5 ratio).

BACKGROUND: solid color [BG_COLOR from palette].

COMPOSITION ([composition-id]):
[Describe el layout según la composición elegida]:
  - centered-soft: All text centered. Soft watercolor illustration as translucent background element (opacity 20-30%).
  - lateral-bold: Text block left-aligned (left 60% of canvas). Illustration right side. Thin vertical accent line [DECORATION] separating them.
  - full-illustration: Top 55% = illustration bleeding edge to edge. Bottom 45% = rounded card [BG_COLOR] darkened 15%, text inside.
  - minimal-text: No illustration. Background has faint scattered thin arcs in [ACCENT] (opacity 15%). Rounded card [ACCENT] at 20% opacity holds text.

ILLUSTRATION (if applies): Compact watercolor illustration (~360x360px) — [illustration field from JSON].
Palette: harmonizing with [BG_COLOR] and [ACCENT]. No text. Warm and soft.

TEXT ELEMENTS:
  - Emoji [emoji] in [DECORATION], medium-large
  - Headline: "[HEADLINE]" — bold uppercase sans-serif, [TEXT_COLOR], medium-large (≈64px)
  - Body text: "[body]" — regular sans-serif, slightly muted tone of [TEXT_COLOR], medium (≈40px)
  - Bullet card: rounded rectangle filled with a very light tint of [ACCENT], corner radius 24px, containing:
      • [bullet 1]
      • [bullet 2]
      • [bullet 3]
    Bold sans-serif, [TEXT_COLOR], small (≈32px)

BRANDING: Bottom-right — the text "@ft.duranatalia" only, small regular sans-serif, muted tone of [TEXT_COLOR]. No numbers or percentages next to the handle.

DECORATIVE ACCENTS: 1 subtle swirl or arc in [DECORATION], thin, placed in a non-text corner.

Style: clean, editorial, warm, Instagram wellness.
```

---

#### Plantilla: slide `closing`

```
Instagram carousel slide, 1080x1350px portrait (4:5 ratio).

BACKGROUND: solid color [BG_COLOR from palette].

COMPOSITION ([composition-id]):
[Describe el layout según la composición elegida]:
  - centered-soft: Large soft centered blob [BG_COLOR] darkened 10%, radius ~480px, alpha 50% (gentle vignette). Text centered vertically.
  - lateral-bold: Text left-aligned, large decorative vertical line [ACCENT] (3px) on left margin. Illustration right side.
  - full-illustration: Atmospheric full-bleed illustration. Dark overlay bottom-third. Text centered, light color for contrast.
  - minimal-text: Pure typography focus. Very large emoji centered. Headline extra large. Minimal swirl in corner.

ILLUSTRATION (if applies): Centered watercolor illustration (~400x400px) — [illustration field from JSON].
Harmonizing palette. Dreamy, uplifting, no text.

TEXT ELEMENTS (centered):
  - Large emoji [emoji] in [DECORATION]
  - Headline: "[HEADLINE]" — bold uppercase sans-serif, [TEXT_COLOR], large (≈72px), centered
  - Body: "[body]" — regular sans-serif, slightly muted tone of [TEXT_COLOR], medium, centered

BRANDING: Bottom-right — the text "@ft.duranatalia" only, small regular sans-serif, muted tone of [TEXT_COLOR]. No numbers or percentages next to the handle.

DECORATIVE ACCENTS: Two swirls — large [ACCENT] bottom-left, smaller [DECORATION] top-right. Thin, organic.

Style: inspiring, warm, closing call-to-action. Breathable. Hopeful mood.
```

---

### 6. Presentar los prompts al usuario

Formato de salida:

```
## Prompts para Gemini Pro — [tema]
*Paleta: **[palette-id]** · Composición: **[composition-id]***
*Copia cada prompt en https://gemini.google.com*

---
### Slide 1 / [N] — Cover
[prompt completo]

---
### Slide 2 / [N] — [HEADLINE abreviado]
[prompt completo]

... (repetir por cada slide)

---
## Cómo guardar las imágenes
1. Genera cada imagen en Gemini Pro con el prompt correspondiente
2. Descarga cada imagen
3. Revisa los archivos existentes en `./img/` para determinar el siguiente número de serie (ej. si el último es `5.x.jpeg`, la nueva serie es `6`)
4. Guárdalas como: `img/<serie>.<índice>.jpeg`
   - Slide 1 (cover) → `img/6.0.jpeg`
   - Slide 2 → `img/6.1.jpeg`
   - Slide 3 → `img/6.2.jpeg`
   - Slide 4 → `img/6.3.jpeg`
```

## Notes

- No se necesita ninguna API key ni script.
- Los prompts están en inglés para mejor rendimiento en Gemini Pro.
- El contenido editorial (headlines, body, bullets) está en español.
- Varía la paleta y composición en cada ejecución para que cada serie se vea diferente.
- La ilustración de cada slide debe armonizar cromáticamente con el fondo elegido.
- El handle `@ft.duranatalia` aparece en todos los slides, esquina inferior derecha.
