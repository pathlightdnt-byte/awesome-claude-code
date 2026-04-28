#!/usr/bin/env python3
"""Batch image generation using Nano Banana (Gemini image API).

Generates images for each manifest entry and saves as img_{index}.jpg.
"""
import base64
import io
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

MANIFEST = [
    {"svgIndex": 19, "prompt": "A student sitting at a classroom desk, studying, realistic photo"},
    {"svgIndex": 20, "prompt": "A school teacher standing at front of class, realistic photo"},
    {"svgIndex": 21, "prompt": "A laboratory technician in a school science lab, realistic photo"},
    {"svgIndex": 22, "prompt": "A young secondary school student with a backpack, realistic photo"},
    {"svgIndex": 23, "prompt": "A cluttered school classroom with wooden desks, realistic photo"},
    {"svgIndex": 24, "prompt": "A tidy shelf unit in a classroom, realistic photo"},
    {"svgIndex": 25, "prompt": "A school science laboratory bench with equipment, realistic photo"},
    {"svgIndex": 26, "prompt": "A school tote tray trolley with coloured trays, realistic photo"},
    {"svgIndex": 27, "prompt": "A messy school desk covered in papers and stationery, realistic photo"},
    {"svgIndex": 28, "prompt": "Books and papers falling off an overloaded shelf, realistic photo"},
    {"svgIndex": 29, "prompt": "Unlabelled boxes causing confusion, realistic photo"},
    {"svgIndex": 30, "prompt": "A broken zip-lock bag spilling contents, realistic photo"},
    {"svgIndex": 31, "prompt": "Labelled tote trays organised on a shelf, realistic photo"},
    {"svgIndex": 32, "prompt": "A neat desk organiser with stationery, realistic photo"},
    {"svgIndex": 33, "prompt": "A wall-mounted pocket chart with numbered pockets, realistic photo"},
    {"svgIndex": 34, "prompt": "An under-desk hook bag for school supplies, realistic photo"},
    {"svgIndex": 35, "prompt": "A nurse in hospital corridor, realistic photo"},
    {"svgIndex": 36, "prompt": "A hospital doctor in ward, realistic photo"},
    {"svgIndex": 37, "prompt": "An elderly patient in a hospital bed, realistic photo"},
    {"svgIndex": 38, "prompt": "A hospital caregiver assisting a patient, realistic photo"},
    {"svgIndex": 39, "prompt": "A hospital ward with beds and bedside tables, realistic photo"},
    {"svgIndex": 40, "prompt": "A hospital bedside table with medical items, realistic photo"},
    {"svgIndex": 41, "prompt": "A hospital nurses station, realistic photo"},
    {"svgIndex": 42, "prompt": "A hospital medication room with cabinets, realistic photo"},
    {"svgIndex": 43, "prompt": "Cluttered hospital bedside table with medication and personal items, realistic photo"},
    {"svgIndex": 44, "prompt": "Medical items falling from an overloaded hospital shelf, realistic photo"},
    {"svgIndex": 45, "prompt": "Unlabelled medication bottles on hospital tray, realistic photo"},
    {"svgIndex": 46, "prompt": "Medical equipment difficult to locate quickly in hospital, realistic photo"},
    {"svgIndex": 47, "prompt": "Colour-coded zones on hospital bedside storage, realistic photo"},
    {"svgIndex": 48, "prompt": "Organised hospital bedside caddy with compartments, realistic photo"},
    {"svgIndex": 49, "prompt": "RFID-tracked medicine bin in hospital, realistic photo"},
    {"svgIndex": 50, "prompt": "Waterproof sealed bin for hospital waste, realistic photo"},
    {"svgIndex": 51, "prompt": "A family at HDB flat entrance hallway, realistic photo Singapore"},
    {"svgIndex": 52, "prompt": "A parent with young children at home entrance, realistic photo Singapore"},
    {"svgIndex": 53, "prompt": "An elderly couple at HDB home entrance, realistic photo"},
    {"svgIndex": 54, "prompt": "A teenager taking off shoes at HDB flat entrance, realistic photo"},
    {"svgIndex": 55, "prompt": "A cluttered HDB flat entrance hallway with shoes, realistic photo Singapore"},
    {"svgIndex": 56, "prompt": "Shoes piled at HDB front door, realistic photo Singapore"},
    {"svgIndex": 57, "prompt": "An HDB flat shoe rack near entrance, realistic photo Singapore"},
    {"svgIndex": 58, "prompt": "A narrow HDB corridor entrance with bags and shoes, realistic photo Singapore"},
    {"svgIndex": 59, "prompt": "Shoes scattered messily at HDB entrance, realistic photo Singapore"},
    {"svgIndex": 60, "prompt": "Bags and jackets piled at home entrance with no hooks, realistic photo"},
    {"svgIndex": 61, "prompt": "Unlocked padlock on storage box, realistic photo"},
    {"svgIndex": 62, "prompt": "Cluttered narrow hallway with no organisation, realistic photo"},
    {"svgIndex": 63, "prompt": "Colour-coded shoe racks at HDB entrance, realistic photo Singapore"},
    {"svgIndex": 64, "prompt": "Wall-mounted key station with hooks and shelf, realistic photo"},
    {"svgIndex": 65, "prompt": "Slim shoe cabinet for narrow HDB hallway, realistic photo"},
    {"svgIndex": 66, "prompt": "Under-bench shoe storage at flat entrance, realistic photo"},
    {"svgIndex": 71, "prompt": "Wooden pegs on a wall organiser, product sketch style, white background"},
    {"svgIndex": 73, "prompt": "Magnetic hooks on a wall panel, product sketch style, white background"},
    {"svgIndex": 75, "prompt": "A storage box product, simple product sketch, white background"},
    {"svgIndex": 76, "prompt": "A seat or stool, simple product sketch, white background"},
    {"svgIndex": 79, "prompt": "A standard-sized storage organiser, simple product sketch, white background"},
    {"svgIndex": 81, "prompt": "A shoe rack for hallway, simple product sketch, white background"},
    {"svgIndex": 83, "prompt": "A shoe rack that also holds potted plants, concept sketch, white background"},
    {"svgIndex": 87, "prompt": "Ceiling-hung storage system, concept sketch, white background"},
    {"svgIndex": 88, "prompt": "An umbrella stand, simple product sketch, white background"},
    {"svgIndex": 89, "prompt": "A cactus-shaped umbrella holder design concept, product sketch, white background"},
    {"svgIndex": 90, "prompt": "A cactus plant, nature reference photo, white background"},
    {"svgIndex": 91, "prompt": "A coat and bag rack with hooks, product sketch, white background"},
    {"svgIndex": 92, "prompt": "A ladybird / ladybug, nature reference photo, white background"},
    {"svgIndex": 93, "prompt": "Modular snap-fit desk organiser, front view technical sketch with dimensions 148mm wide 148mm tall, architectural drawing style"},
    {"svgIndex": 94, "prompt": "Modular snap-fit desk organiser, 3D isometric product sketch, birch plywood material, clean white background"},
    {"svgIndex": 95, "prompt": "Snap-fit connector joint detail technical drawing, push-connect mechanism, engineering sketch style"},
    {"svgIndex": 96, "prompt": "Cactus-shaped coat rack, front view technical sketch with dimensions 148mm wide 178mm tall, architectural drawing style"},
    {"svgIndex": 97, "prompt": "Cactus-shaped coat rack, 3D isometric product sketch, painted MDF and green acrylic, clean white background"},
    {"svgIndex": 98, "prompt": "Cactus plant arms as coat hooks, nature-to-design sketch showing shape borrowing concept"},
    {"svgIndex": 99, "prompt": "Fold-down wall-mounted shelf, front view sketch showing open and closed positions, technical drawing style"},
    {"svgIndex": 100, "prompt": "Fold-down wall shelf, 3D isometric product sketch, clear acrylic shelf material, white background"},
    {"svgIndex": 101, "prompt": "Piano hinge mechanism detail drawing, 90-degree rotation technical sketch, engineering diagram style"},
]

MODEL = "gemini-3.1-flash-image-preview"
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
OUTPUT_DIR = Path("/home/user/awesome-claude-code")


def generate_image(prompt: str, api_key: str) -> bytes:
    url = f"{API_BASE}/{MODEL}:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": "1:1", "imageSize": "1K"},
        },
    }
    data = json.dumps(body).encode("utf-8")

    for attempt in range(3):
        req = urllib.request.Request(
            url, data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            body_text = e.read().decode("utf-8") if e.fp else ""
            if e.code == 429 and attempt < 2:
                wait = 2 ** (attempt + 1)
                print(f"  Rate limited, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code}: {body_text[:200]}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"Network error: {e.reason}")
    else:
        raise RuntimeError("Max retries exceeded")

    candidates = result.get("candidates", [])
    if not candidates:
        reason = result.get("promptFeedback", {}).get("blockReason", "unknown")
        raise RuntimeError(f"No candidates returned (blocked: {reason})")

    for part in candidates[0].get("content", {}).get("parts", []):
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])

    finish = candidates[0].get("finishReason", "unknown")
    raise RuntimeError(f"No image in response (finishReason: {finish})")


def save_as_jpg(png_bytes: bytes, path: Path) -> None:
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    img.save(path, "JPEG", quality=92)


def main():
    api_key = os.environ.get("GOOGLE_AI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("ERROR: No API key found. Set GOOGLE_AI_API_KEY or GOOGLE_API_KEY.", file=sys.stderr)
        sys.exit(1)

    total = len(MANIFEST)
    succeeded = 0
    failed = []

    for i, item in enumerate(MANIFEST, 1):
        idx = item["svgIndex"]
        prompt = item["prompt"]
        out_path = OUTPUT_DIR / f"img_{idx}.jpg"

        if out_path.exists():
            print(f"[{i}/{total}] img_{idx}.jpg already exists, skipping.", flush=True)
            succeeded += 1
            continue

        print(f"[{i}/{total}] Generating img_{idx}.jpg ...", flush=True)
        print(f"        Prompt: {prompt[:80]}", flush=True)

        try:
            png_bytes = generate_image(prompt, api_key)
            save_as_jpg(png_bytes, out_path)
            print(f"        Saved {out_path.name} ({len(png_bytes)//1024}KB)", flush=True)
            succeeded += 1
        except Exception as e:
            print(f"        FAILED: {e}", flush=True)
            failed.append((idx, str(e)))

        # Small pause to avoid hammering the API
        if i < total:
            time.sleep(0.5)

    print(f"\nDone: {succeeded}/{total} succeeded, {len(failed)} failed.")
    if failed:
        print("Failed indices:", [f[0] for f in failed])
        sys.exit(1)


if __name__ == "__main__":
    main()
