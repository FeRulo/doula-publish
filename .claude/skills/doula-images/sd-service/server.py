import base64
import io

from fastapi import FastAPI
from diffusers import AutoPipelineForText2Image
from PIL import Image
import torch

app = FastAPI()

pipe = AutoPipelineForText2Image.from_pretrained(
    "stabilityai/sdxl-turbo",
    torch_dtype=torch.float32,
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate")
def generate(prompt: str, width: int = 512, height: int = 512):
    image = pipe(
        prompt=prompt,
        num_inference_steps=1,
        guidance_scale=0.0,
        width=width,
        height=height,
    ).images[0]
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return {"image_b64": base64.b64encode(buf.getvalue()).decode()}
