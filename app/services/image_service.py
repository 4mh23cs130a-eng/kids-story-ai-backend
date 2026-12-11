import base64
import os
import uuid

from app.services.cloudflare_service import run_cloudflare_model


def generate_pixel_image(scene_text, photo_url=None):
    if photo_url:
        prompt = f"""
        Ultra detailed Pixar-style 3D animated movie still,
        soft global illumination,
        depth of field,
        cinematic camera angle,
        consistent character design,
        The main character closely resembles a child,
        child-friendly,
        bright vibrant color grading,
        Scene: {scene_text}
        """
    else:
        prompt = f"""
        Ultra detailed Pixar-style 3D animated movie still,
        soft global illumination,
        depth of field,
        cinematic camera angle,
        consistent character design,
        child-friendly,
        bright vibrant color grading,
        Scene: {scene_text}
        """

    return _generate_cloudflare_image(prompt)

def generate_image(prompt: str):
    """Generates an image using Cloudflare Workers AI."""
    return _generate_cloudflare_image(prompt)

def generate_image_from_scene(scene_text: str):
    """Generates a comic panel image using Cloudflare Workers AI."""
    prompt = (
        "Create one colorful, child-friendly comic strip panel with simple shapes. "
        f"Show this scene: {scene_text}"
    )

    return _generate_cloudflare_image(prompt)


def _generate_cloudflare_image(prompt: str) -> str:
    result = run_cloudflare_model(
        "@cf/black-forest-labs/flux-1-schnell",
        {"prompt": prompt},
    )
    image_data = result.get("image")
    if not isinstance(image_data, str) or not image_data:
        raise RuntimeError("Cloudflare Workers AI returned no comic image.")

    os.makedirs("app/static/images", exist_ok=True)
    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = f"app/static/images/{filename}"
    with open(filepath, "wb") as image_file:
        image_file.write(base64.b64decode(image_data, validate=True))
    return filename


