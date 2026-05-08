#!/usr/bin/env python3
"""
generate_images.py — Generador de carruseles Instagram para @ft.duranatalia

Usage:
    python generate_images.py --theme "bienestar emocional" --slides 4 --output ./img/
    python generate_images.py --theme "vínculo prenatal" --slides 3 --style white --output ./img/
"""

import argparse
import json
import os
import sys
from pathlib import Path
from io import BytesIO

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("Error: Pillow no está instalado. Ejecuta: pip install Pillow")

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False
    print("Advertencia: 'anthropic' no instalado. El texto de los slides será genérico.")

try:
    from google import genai as genai_client
    HAS_GOOGLE = bool(os.environ.get("GOOGLE_API_KEY"))
except ImportError:
    HAS_GOOGLE = False
    genai_client = None

sys.path.insert(0, str(Path(__file__).parent))
from design_system import (
    WIDTH, HEIGHT,
    BG_BEIGE, BG_WHITE, TEXT_PRIMARY, TEXT_SECONDARY,
    ACCENT_GOLD, ACCENT_RUST, CARD_BEIGE, CARD_SAND,
    draw_background, draw_swirl, draw_arc_decoration, draw_blob,
    draw_thin_lines_background, draw_rounded_card, draw_handle,
    draw_multiline_centered, draw_bullet_list, wrap_text,
    get_fonts,
)


# ── Content generation ─────────────────────────────────────────────────────────

CONTENT_PROMPT = """Eres una experta en acompañamiento de doula y bienestar prenatal.
Para el tema: "{theme}"

Genera contenido para {n_slides} slides de Instagram en español.
Responde SOLO con JSON válido, sin markdown, sin explicaciones adicionales.

El JSON debe tener esta estructura exacta:
{{
  "slides": [
    {{
      "type": "cover",
      "headline": "FRASE PRINCIPAL EN MAYÚSCULAS (máximo 10 palabras, inspiradora)",
      "subtitle": "subtítulo breve opcional (puede ser vacío)",
      "emoji": "un emoji relevante"
    }},
    {{
      "type": "body",
      "headline": "TÍTULO DEL SLIDE EN MAYÚSCULAS",
      "body": "Párrafo reflexivo de 2-3 oraciones sobre el tema.",
      "bullets": ["punto clave 1", "punto clave 2", "punto clave 3"],
      "emoji": "emoji relevante"
    }},
    ... (repetir type body para slides intermedios)
    {{
      "type": "closing",
      "headline": "LLAMADA A LA ACCIÓN",
      "body": "Frase de cierre cálida y motivadora.",
      "emoji": "emoji de cierre"
    }}
  ]
}}

Reglas:
- Tono: cálido, empoderador, científicamente informado
- Idioma: español
- Headlines siempre en MAYÚSCULAS
- Máximo {n_slides} slides en total
- El primer slide siempre es "cover", el último siempre es "closing"
"""


def generate_slide_content(theme: str, n_slides: int) -> list[dict]:
    if not HAS_ANTHROPIC or not os.environ.get("ANTHROPIC_API_KEY"):
        print("Advertencia: usando contenido de ejemplo (falta ANTHROPIC_API_KEY)")
        return _fallback_content(theme, n_slides)

    client = anthropic.Anthropic()
    prompt = CONTENT_PROMPT.format(theme=theme, n_slides=n_slides)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = message.content[0].text.strip()
    # strip accidental markdown fences
    if raw.startswith("```"):
        raw = "\n".join(raw.split("\n")[1:])
    if raw.endswith("```"):
        raw = "\n".join(raw.split("\n")[:-1])
    data = json.loads(raw)
    return data["slides"]


def _fallback_content(theme: str, n_slides: int) -> list[dict]:
    slides = [
        {
            "type": "cover",
            "headline": theme.upper(),
            "subtitle": "Tu bienestar importa",
            "emoji": "🌸",
        }
    ]
    for i in range(1, n_slides - 1):
        slides.append({
            "type": "body",
            "headline": f"PARTE {i}",
            "body": f"Reflexión sobre {theme}. Cada etapa del embarazo es única y valiosa.",
            "bullets": ["Escucha tu cuerpo", "Busca apoyo", "Confía en el proceso"],
            "emoji": "✨",
        })
    slides.append({
        "type": "closing",
        "headline": "DA EL PRIMER PASO",
        "body": "Estás haciendo un trabajo increíble. ¡Sigue adelante!",
        "emoji": "💪",
    })
    return slides


# ── Illustration generation ────────────────────────────────────────────────────

LOCAL_IMAGE_API = os.environ.get("LOCAL_IMAGE_API", "")


def generate_illustration_local(prompt: str, size: tuple[int, int]) -> Image.Image | None:
    import urllib.request
    import json as _json
    try:
        url = f"{LOCAL_IMAGE_API}/generate"
        data = _json.dumps({"prompt": prompt, "width": 512, "height": 512}).encode()
        req = urllib.request.Request(url, data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            result = _json.loads(resp.read())
        import base64 as _b64
        img_bytes = _b64.b64decode(result["image_b64"])
        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        return pil_img.resize(size, Image.LANCZOS)
    except Exception as e:
        print(f"Advertencia: imagen local falló ({e}). Usando decoración Pillow.")
    return None


def generate_illustration_google(prompt: str, size: tuple[int, int]) -> Image.Image | None:
    if not HAS_GOOGLE or genai_client is None:
        return None
    try:
        client = genai_client.Client(api_key=os.environ["GOOGLE_API_KEY"])
        full_prompt = (
            f"Watercolor flat illustration for Instagram wellness post. "
            f"Theme: {prompt}. Pregnant woman or pregnancy wellness imagery. "
            f"Soft beige and terracotta palette. No text. Minimalist. Warm."
        )
        response = client.models.generate_images(
            model="imagen-4.0-generate-001",
            prompt=full_prompt,
            config={"number_of_images": 1, "aspect_ratio": "3:4"},
        )
        if response.generated_images:
            pil_img = response.generated_images[0].image._pil_image
            return pil_img.resize(size, Image.LANCZOS)
    except Exception as e:
        print(f"Advertencia: Imagen 3 falló ({e}). Usando decoración Pillow.")
    return None


# ── Slide composers ────────────────────────────────────────────────────────────

def _new_canvas(style: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw_background(img, style)
    return img, ImageDraw.Draw(img)


def compose_cover(slide: dict, illustration: Image.Image | None,
                  style: str, fonts: dict, seed: int) -> Image.Image:
    img, draw = _new_canvas(style)

    # decorative blobs in corners
    draw_blob(img, 80, 80, ACCENT_GOLD, radius=180, seed=seed, alpha=45)
    draw_blob(img, WIDTH - 80, HEIGHT - 80, ACCENT_RUST, radius=160, seed=seed + 1, alpha=35)
    draw_swirl(draw, WIDTH // 2 + 200, HEIGHT // 2 - 200, ACCENT_GOLD, size=220, seed=seed + 2)

    # illustration or placeholder
    if illustration:
        ill_w, ill_h = 520, 520
        ill = illustration.resize((ill_w, ill_h), Image.LANCZOS)
        img.paste(ill, (WIDTH // 2 - ill_w // 2, 280))
        text_top = 870
    else:
        draw_blob(img, WIDTH // 2, 480, CARD_BEIGE, radius=260, seed=seed + 3, alpha=100)
        draw_arc_decoration(draw, WIDTH // 2, 480, ACCENT_GOLD, radius=200, seed=seed + 4)
        text_top = 800

    # emoji
    emoji_font = fonts["headline_body"]
    draw.text((WIDTH // 2 - 24, text_top - 60), slide.get("emoji", "🌸"),
              font=emoji_font, fill=ACCENT_RUST)

    # headline
    headline = slide.get("headline", "").upper()
    lines = wrap_text(headline, fonts["headline_cover"], WIDTH - 120)
    y = draw_multiline_centered(draw, lines, fonts["headline_cover"], TEXT_PRIMARY,
                                 WIDTH // 2, text_top, line_spacing=14)

    # subtitle
    subtitle = slide.get("subtitle", "")
    if subtitle:
        y += 20
        sub_lines = wrap_text(subtitle, fonts["small"], WIDTH - 160)
        draw_multiline_centered(draw, sub_lines, fonts["small"], TEXT_SECONDARY,
                                 WIDTH // 2, y, line_spacing=8)

    draw_handle(draw, fonts["handle"])
    return img


def compose_body(slide: dict, illustration: Image.Image | None,
                 style: str, fonts: dict, seed: int, idx: int) -> Image.Image:
    img, draw = _new_canvas(style)

    # thin line-art decoration on alternating slides
    if idx % 2 == 0:
        draw_thin_lines_background(draw, (*ACCENT_GOLD, 80), seed=seed)
    else:
        draw_swirl(draw, 80, HEIGHT - 200, ACCENT_GOLD, size=180, seed=seed + 10)
        draw_arc_decoration(draw, WIDTH - 80, 120, ACCENT_RUST, radius=120, seed=seed + 11)

    # small illustration or decorative accent top-right
    if illustration:
        ill = illustration.resize((360, 360), Image.LANCZOS)
        img.paste(ill, (WIDTH - 400, 60))
        content_x = 60
        content_width = WIDTH - 460
    else:
        draw_blob(img, WIDTH - 140, 200, CARD_BEIGE, radius=180, seed=seed + 5, alpha=90)
        content_x = 60
        content_width = WIDTH - 140

    y = 80

    # emoji
    draw.text((content_x, y), slide.get("emoji", "✨"),
              font=fonts["headline_body"], fill=ACCENT_RUST)
    y += 80

    # headline
    headline = slide.get("headline", "").upper()
    lines = wrap_text(headline, fonts["headline_body"], content_width - 20)
    for line in lines:
        draw.text((content_x, y), line, font=fonts["headline_body"], fill=TEXT_PRIMARY)
        bb = draw.textbbox((0, 0), line, font=fonts["headline_body"])
        y += (bb[3] - bb[1]) + 10
    y += 20

    # body text
    body_text = slide.get("body", "")
    if body_text:
        body_lines = wrap_text(body_text, fonts["body"], content_width - 20)
        for line in body_lines:
            draw.text((content_x, y), line, font=fonts["body"], fill=TEXT_SECONDARY)
            bb = draw.textbbox((0, 0), line, font=fonts["body"])
            y += (bb[3] - bb[1]) + 8
        y += 30

    # bullets in a card
    bullets = slide.get("bullets", [])
    if bullets:
        card_pad = 30
        card_x0 = content_x
        card_y0 = y - 10
        # measure card height
        line_h = fonts["small"].size + 18
        card_h = len(bullets) * (line_h * 2) + card_pad * 2
        card_x1 = content_x + content_width - 20
        card_y1 = card_y0 + card_h
        draw_rounded_card(draw, [card_x0, card_y0, card_x1, card_y1], CARD_BEIGE, radius=24)
        y = draw_bullet_list(draw, bullets, fonts["small"], TEXT_PRIMARY,
                              content_x + card_pad, card_y0 + card_pad,
                              content_width - 20 - card_pad * 2)

    draw_handle(draw, fonts["handle"])
    return img


def compose_closing(slide: dict, illustration: Image.Image | None,
                    style: str, fonts: dict, seed: int) -> Image.Image:
    img, draw = _new_canvas(style)

    # bold decorative background
    draw_blob(img, WIDTH // 2, HEIGHT // 2, CARD_BEIGE, radius=480, seed=seed, alpha=60)
    draw_swirl(draw, 100, HEIGHT - 100, ACCENT_GOLD, size=300, seed=seed + 1)
    draw_swirl(draw, WIDTH - 100, 100, ACCENT_RUST, size=200, seed=seed + 2)

    if illustration:
        ill = illustration.resize((400, 400), Image.LANCZOS)
        img.paste(ill, (WIDTH // 2 - 200, 200))
        text_top = 650
    else:
        draw_arc_decoration(draw, WIDTH // 2, 400, ACCENT_GOLD, radius=250, seed=seed + 3)
        text_top = 560

    # emoji large
    draw.text((WIDTH // 2 - 24, text_top), slide.get("emoji", "💪"),
              font=fonts["headline_body"], fill=ACCENT_RUST)
    text_top += 90

    # headline
    headline = slide.get("headline", "").upper()
    lines = wrap_text(headline, fonts["headline_body"], WIDTH - 140)
    y = draw_multiline_centered(draw, lines, fonts["headline_body"], TEXT_PRIMARY,
                                 WIDTH // 2, text_top, line_spacing=14)

    # body
    body_text = slide.get("body", "")
    if body_text:
        y += 30
        b_lines = wrap_text(body_text, fonts["body"], WIDTH - 180)
        draw_multiline_centered(draw, b_lines, fonts["body"], TEXT_SECONDARY,
                                 WIDTH // 2, y, line_spacing=10)

    draw_handle(draw, fonts["handle"])
    return img


# ── Series numbering ───────────────────────────────────────────────────────────

def get_next_series_number(output_dir: Path) -> int:
    max_n = 0
    for f in output_dir.glob("*.jpeg"):
        parts = f.stem.split(".")
        if len(parts) >= 1 and parts[0].isdigit():
            max_n = max(max_n, int(parts[0]))
    return max_n + 1


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Genera carruseles Instagram para @ft.duranatalia"
    )
    parser.add_argument("--theme", required=True,
                        help="Tema o frase reflexiva de doula")
    parser.add_argument("--slides", type=int, default=4, choices=[3, 4],
                        help="Número de slides (3 o 4)")
    parser.add_argument("--style", default="beige", choices=["beige", "white"],
                        help="Estilo de fondo")
    parser.add_argument("--output", default="./img",
                        help="Directorio de salida")
    parser.add_argument("--content-json",
                        help="JSON con {\"slides\": [...]} generado externamente (omite llamada a la API)")
    parser.add_argument("--content-file",
                        help="Ruta a archivo JSON con {\"slides\": [...]} generado externamente")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.content_json:
        slides_content = json.loads(args.content_json)["slides"]
        print(f"Usando contenido externo para: «{args.theme}»...")
    elif args.content_file:
        with open(args.content_file) as f:
            slides_content = json.load(f)["slides"]
        print(f"Usando contenido de archivo para: «{args.theme}»...")
    else:
        print(f"Generando contenido para: «{args.theme}»...")
        slides_content = generate_slide_content(args.theme, args.slides)

    fonts = get_fonts()
    series = get_next_series_number(output_dir)
    print(f"Serie número: {series}")

    generated = []
    for idx, slide in enumerate(slides_content):
        seed = series * 100 + idx
        print(f"  Componiendo slide {idx} ({slide['type']})...")

        # illustration: local service > Google Imagen > Pillow fallback
        if LOCAL_IMAGE_API:
            illustration = generate_illustration_local(args.theme, (600, 600))
        else:
            illustration = generate_illustration_google(args.theme, (600, 600))

        if slide["type"] == "cover":
            img = compose_cover(slide, illustration, args.style, fonts, seed)
        elif slide["type"] == "closing":
            img = compose_closing(slide, illustration, args.style, fonts, seed)
        else:
            img = compose_body(slide, illustration, args.style, fonts, seed, idx)

        out_path = output_dir / f"{series}.{idx}.jpeg"
        img.save(out_path, "JPEG", quality=92)
        generated.append(str(out_path))
        print(f"  Guardado: {out_path}")

    print("\nImágenes generadas:")
    for path in generated:
        print(f"  {path}")


if __name__ == "__main__":
    main()
