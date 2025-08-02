#!/usr/bin/env python3
import os
import re
import shutil
import json
from auxFunctions import searchMedia, adjust_exif, setFileCreationTime, progressBar, fixTitle
from PIL import Image
from pillow_heif import register_heif_opener

# JSON genéricos que ignoramos
GLOBAL_JSON = {
    'metadata', 'metadatos',
    'print-subscriptions',
    'shared_album_comments',
    'user-generated-memory-titles'
}

# Extensiones que procesamos vía PIL+EXIF
PIEXIF_CODECS = {'.tif', '.tiff', '.jpeg', '.jpg', '.heic', '.png'}

# Extensiones que copiamos directamente (vídeo/GIF)
DIRECT_COPY_EXTS = {'.mp4', '.mov', '.gif', '.3gp', '.avi', '.mkv'}

register_heif_opener()

CLR = "\x1B[0K"
CURSOR_UP = lambda n: f"\x1B[{n}A"
CURSOR_DOWN = lambda n: f"\x1B[{n}B"

def get_images_from_folder(folder: str, edited_word: str):
    files = []
    for entry in os.scandir(folder):
        if entry.is_dir():
            files += get_images_from_folder(entry.path, edited_word)
            continue

        if not entry.name.lower().endswith('.json'):
            continue

        base = entry.name[:-5]  # quita “.json”
        if base.lower() in GLOBAL_JSON:
            continue

        # extrae nombre_base.ext real, quitando sufijos variables
        m = re.match(r'^(?P<raw>.+\.[^\.]+)\.[^\.]+$', base)
        raw = m.group('raw') if m else base

        ext = os.path.splitext(raw)[1].lower()
        # descartamos solo si NO está ni en PIL ni en copia directa
        if ext not in PIEXIF_CODECS and ext not in DIRECT_COPY_EXTS:
            continue

        candidate = raw
        if not ext:
            for e in ('.jpg', '.jpeg', '.png', '.heic'):
                if os.path.exists(os.path.join(folder, raw + e)):
                    candidate = raw + e
                    break

        img_path = searchMedia(folder, candidate, edited_word)
        files.append((entry.path, img_path))
    return files

def get_output_filename(root_folder, out_folder, image_path):
    name, ext = os.path.splitext(os.path.basename(image_path))
    new_name = name + ".jpg"
    rel_dir = os.path.relpath(os.path.dirname(image_path), root_folder)
    return os.path.join(out_folder, rel_dir, new_name)

def processFolder(root_folder: str, edited_word: str, optimize: int, out_folder: str, max_dimension):
    errorCounter = 0
    successCounter = 0

    images = get_images_from_folder(root_folder, edited_word)
    print("Total images found:", len(images))

    for metadata_path, image_path in progressBar(images, upLines=2):
        print("\n", "Current file:", image_path or metadata_path, CLR)

        if not image_path:
            print(CURSOR_UP(2), "Missing image for:", metadata_path, CLR, CURSOR_DOWN(2))
            errorCounter += 1
            continue

        _, ext = os.path.splitext(image_path)
        ext = ext.lower()

        # 1) Copia directa de vídeo/GIF + JSON
        if ext in DIRECT_COPY_EXTS:
            out_media = get_output_filename(root_folder, out_folder, image_path)
            out_media = out_media.rsplit('.jpg', 1)[0] + ext
            os.makedirs(os.path.dirname(out_media), exist_ok=True)
            shutil.copy2(image_path, out_media)
            shutil.copy2(metadata_path, out_media + '.json')
            successCounter += 1
            continue

        # 2) Procesado vía PIL+EXIF
        if ext not in PIEXIF_CODECS:
            print(CURSOR_UP(2), 'Photo format is not supported:', image_path, CLR, CURSOR_DOWN(2))
            errorCounter += 1
            continue

        try:
            image = Image.open(image_path).convert('RGB')
        except OSError as e:
            print(f" Skipping {image_path}: {e}")
            errorCounter += 1
            continue

        exif = image.getexif()
        orient = exif.get(274)
        if orient == 3:
            image = image.rotate(180, expand=True)
        elif orient == 6:
            image = image.rotate(270, expand=True)
        elif orient == 8:
            image = image.rotate(90, expand=True)

        if max_dimension:
            image.thumbnail(max_dimension)

        new_image_path = get_output_filename(root_folder, out_folder, image_path)
        os.makedirs(os.path.dirname(new_image_path), exist_ok=True)

        with open(metadata_path, encoding="utf8") as f:
            metadata = json.load(f)
        timestamp = int(metadata['photoTakenTime']['timestamp'])

        try:
            exif_bytes = adjust_exif(image.info.get("exif", b''), metadata)
            image.save(new_image_path, quality=optimize, exif=exif_bytes)
        except:
            image.save(new_image_path, quality=optimize)

        setFileCreationTime(new_image_path, timestamp)
        successCounter += 1

    print()
    print('Metadata merging has been finished')
    print('Success', successCounter)
    print('Failed', errorCounter)
