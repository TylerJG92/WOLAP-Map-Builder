from UnityPy import load
from UnityPy.files import ObjectReader
from UnityPy.classes import Sprite, Texture2D
from pathlib import Path
from PIL import Image

assets_path = Path("./assets/West of Loathing_Data/")
assets = load(str(assets_path))
asset_obj_sprites: dict[str, ObjectReader] = {}
asset_obj_texture2d: dict[str, ObjectReader] = {}

def build_dictionaries():
    for obj in assets.objects:
        if obj.peek_name() is None:
            continue
        if obj.type.name == "Sprite":
            if obj.container is not None:
                if obj.container.endswith(".prefab") and obj.peek_name() in asset_obj_sprites:
                    continue
            if obj.peek_name() in asset_obj_sprites:
                continue
            asset_obj_sprites[obj.peek_name()] = obj
        if obj.type.name == "Texture2D":
            if obj.container is not None:
                if obj.container.endswith(".prefab") and obj.peek_name in asset_obj_texture2d:
                    continue
            if obj.peek_name() in asset_obj_texture2d:
                continue
            asset_obj_texture2d[obj.peek_name()] = obj

def get_sprite(asset_name: str) -> Sprite:
    obj = asset_obj_sprites.get(asset_name)
    if obj is None:
        raise KeyError(f"Sprite asset '{asset_name}' was not found.")
    return obj.parse_as_object()

def get_texture(asset_name: str) -> Texture2D:
    obj = asset_obj_texture2d.get(asset_name)
    if obj is None:
        raise KeyError(f"Texture2D asset '{asset_name}' was not found.")
    return obj.parse_as_object()

def get_image(asset: Sprite | Texture2D) -> Image.Image:
    return asset.image

def load_assets():
    build_dictionaries()