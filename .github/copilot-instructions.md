# GitHub Copilot Instructions — doula-publish

## doula-images skill

Cuando el usuario pida **"crea imágenes"**, **"genera carousel"**, **"crea slides"**, **"genera imágenes sobre [tema]"**, o cualquier variante relacionada con carruseles de Instagram para **@ft.duranatalia**:

1. Leer las instrucciones completas del skill en `.claude/skills/doula-images/SKILL.md`
2. Seguir los pasos al pie de la letra:
   - Extraer el tema
   - Elegir una paleta y composición de las tablas del skill (variar en cada ejecución)
   - Generar el contenido editorial (JSON con slides)
   - Producir los prompts en inglés para cada slide
   - Mostrar las instrucciones de guardado en `./img/`
3. **No ejecutar scripts ni llamar APIs** — solo generar los prompts de texto

El directorio de imágenes generadas es `./img/`. La nomenclatura es `<serie>.<índice>.jpeg`.
