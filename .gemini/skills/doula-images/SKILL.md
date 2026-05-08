---
name: doula-images
description: Genera carruseles de Instagram para la cuenta @ft.duranatalia. Úsalo cuando el usuario pida "crea imágenes para [tema]", "genera carousel de doula", "crea un carousel sobre [tema]" o peticiones similares de creación de contenido visual para doulas.
---

# doula-images

Genera imágenes de carrusel (1080×1350px) siguiendo el sistema de diseño de @ft.duranatalia.

## Proceso

1. **Extraer el tema**: Identifica el tema o frase reflexiva del mensaje del usuario.
2. **Determinar diapositivas**: Por defecto 4. Usa 3 si el tema es simple, 4 si es más profundo.
3. **Determinar estilo**: `beige` (por defecto, cálido) o `white` (limpio/científico). Usa `white` si se mencionan datos, ciencia o hechos.
4. **Generar el JSON de contenido** (tú lo generas — no se necesita llamada a la API):

   Produce un objeto JSON con exactamente esta estructura (el primer slide siempre es `cover`, el último siempre es `closing`):

   ```json
   {
     "slides": [
       {
         "type": "cover",
         "headline": "FRASE PRINCIPAL EN MAYÚSCULAS (máximo 10 palabras, inspiradora)",
         "subtitle": "subtítulo breve opcional (puede estar vacío)",
         "emoji": "un emoji relevante"
       },
       {
         "type": "body",
         "headline": "TÍTULO DEL SLIDE EN MAYÚSCULAS",
         "body": "Párrafo reflexivo de 2-3 oraciones sobre el tema.",
         "bullets": ["punto clave 1", "punto clave 2", "punto clave 3"],
         "emoji": "emoji relevante"
       },
       {
         "type": "closing",
         "headline": "LLAMADA A LA ACCIÓN EN MAYÚSCULAS",
         "body": "Frase de cierre cálida y motivadora.",
         "emoji": "emoji de cierre"
       }
     ]
   }
   ```

   Reglas: tono cálido y empoderador, científicamente informado, headlines siempre en MAYÚSCULAS, idioma español.

5. **Ejecutar el renderizador**: Escribe el JSON a un archivo temporal y ejecuta el script:

```bash
# pip install Pillow google-genai  (anthropic ya no es necesario)
mkdir -p ./img/

# Auto-start del servicio local de imágenes (si LOCAL_IMAGE_API está seteado)
if [ -n "$LOCAL_IMAGE_API" ]; then
  if ! podman ps --format "{{.Names}}" 2>/dev/null | grep -q "^sd-local$"; then
    echo "Iniciando servicio local de imágenes..."
    podman start sd-local 2>/dev/null || \
    podman run -d --name sd-local \
      -p 8000:8000 \
      -v "$HOME/.cache/huggingface:/cache/huggingface:Z" \
      localhost/sd-api:latest
    for i in $(seq 1 30); do
      curl -sf http://localhost:8000/health > /dev/null && break
      sleep 1
    done
  fi
fi

cat > /tmp/doula_slides.json << 'ENDOFSLIDES'
<pega aquí el JSON generado en el paso 4>
ENDOFSLIDES
python3 scripts/generate_images.py --theme "<tema>" --content-file /tmp/doula_slides.json --slides <3|4> --style <beige|white> --output ./img/
```

6. **Informar al usuario**: Lista las rutas de las imágenes generadas (ej. `img/X.Y.jpeg`) y resume brevemente el contenido de cada diapositiva.

## Notas

- No se necesita `ANTHROPIC_API_KEY` — el contenido lo generas tú en el paso 4.
- Si `GOOGLE_API_KEY` está presente, se usarán ilustraciones de Imagen 3.
- Las imágenes incluyen automáticamente `@ft.duranatalia`.
- La numeración de las series se auto-incrementa según los archivos existentes en `./img/`.
- Si `./img/` no existe, créalo antes: `mkdir -p ./img/`.
