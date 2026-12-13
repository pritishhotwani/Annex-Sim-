
from pathlib import Path
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageEnhance, ImageFilter

app = FastAPI(
    title="MIRROR AI",
    description="Annex Sim — Creative Media Studio",
    version="1.0.0"
)

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
CSS_DIR = FRONTEND_DIR / "css"
JS_DIR = FRONTEND_DIR / "js"
ASSETS_DIR = FRONTEND_DIR / "assets"

# Create required folders if missing
for folder in [CSS_DIR, JS_DIR, ASSETS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


# -------------------------
# HOME PAGE
# -------------------------

@app.get("/")
async def home():
    index_file = FRONTEND_DIR / "index.html"

    if not index_file.exists():
        raise HTTPException(
            status_code=404,
            detail="Frontend index.html was not found."
        )

    return FileResponse(index_file)


# -------------------------
# API STATUS
# -------------------------

@app.get("/api/status")
async def status():
    return {
        "status": "online",
        "application": "MIRROR AI",
        "version": "1.0.0",
        "message": "MIRROR AI backend is running."
    }


# -------------------------
# FACE STUDIO
# -------------------------

@app.post("/api/face-studio")
async def face_studio(
    image: UploadFile = File(...),
    consent: bool = Form(...)
):
    if not consent:
        raise HTTPException(
            status_code=400,
            detail="Please confirm you have permission to edit this image."
        )

    allowed_types = ["image/jpeg", "image/png", "image/webp"]

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG, or WEBP image."
        )

    try:
        image_bytes = await image.read()

        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Image must be smaller than 10 MB."
            )

        original = Image.open(BytesIO(image_bytes))
        original.load()
        original = original.convert("RGB")

        # Apply a simple artistic enhancement.
        enhanced = ImageEnhance.Color(original).enhance(1.15)
        enhanced = ImageEnhance.Contrast(enhanced).enhance(1.08)
        enhanced = ImageEnhance.Sharpness(enhanced).enhance(1.2)
        enhanced = enhanced.filter(ImageFilter.SMOOTH)

        output = BytesIO()
        enhanced.save(output, format="PNG", optimize=True)
        output.seek(0)

        output_path = ASSETS_DIR / "processed_image.png"
        output_path.write_bytes(output.getvalue())

        return {
            "success": True,
            "message": "Image processed successfully!",
            "image_url": "/assets/processed_image.png"
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not process this image. Try another JPG or PNG file."
        )


# -------------------------
# VOICE STUDIO INFO
# -------------------------

@app.get("/api/voice-studio")
async def voice_studio():
    return {
        "success": True,
        "message": "Voice Studio is ready. Use your browser's built-in speech synthesis."
    }


# -------------------------
# ABOUT
# -------------------------

@app.get("/api/about")
async def about():
    return {
        "name": "MIRROR AI",
        "project": "Annex Sim",
        "description": "A creative media demonstration application.",
        "features": [
            "Artistic image enhancement",
            "Browser-based text-to-speech",
            "Consent-based image processing"
        ]
    }


# IMPORTANT:
# Keep static mounts AFTER all API routes.
# This prevents the root mount from intercepting POST requests.

app.mount("/css", StaticFiles(directory=CSS_DIR), name="css")
app.mount("/js", StaticFiles(directory=JS_DIR), name="js")
app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")
