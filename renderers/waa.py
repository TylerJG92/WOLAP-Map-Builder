from asset_loader import load_assets, get_sprite, get_texture, get_image
from pathlib import Path
from PIL import Image
import json
import unittest
import os

waa_data = Path("./data/dont_commit/custom_data.json")
data: dict = {}
output_path = Path("./output/waa/")
exclude_elements: list[str] = ["horse", "pardner"]
exclude_asset: list[str] = ["none", None, ""]
before_element_collect_data: list[str] = ["name", "width", "camera", "dark", "darkness", "ground", "groundtexture", "leftwall", "rightwall",
                                          "cornersprite", "parallax1", "parallax2", "horizon", "foregroundparallax", "foregroundparallax1", 
                                          "foregroundparallax2", "cluttersprites", "foregroundbrightness", "foregroundcurtains", "foregroundparallaxoffset", 
                                          "foregroundparallaxalpha", "foregroundparallaxspeed", "horizontilt", "groundspeed", "parallax1shader", 
                                          "elvibrato", "cluttercount", "clutterspeed"]
asset_collect_data: list[str] = ["asset", "x", "z", "height", "width", "flip"]


def load_data():
    global data
    with waa_data.open("r", encoding="utf-8") as file:
        data = json.load(file)

def get_waa(Waa_ID: str) -> dict:
    return data["waas"][Waa_ID]

def get_scene_image_and_data(Waa_ID: str) -> dict:
    json_dict: dict = get_waa(Waa_ID)
    return_dict: dict = {}
    for key, value in json_dict.items():
        if key in before_element_collect_data:
            match key:
                case "ground" | "groundtexture" | "leftwall" | "rightwall" | "cornersprite":
                    if json_dict[key] in exclude_asset:
                        return_dict[key] = json_dict[key]
                        continue
                    return_dict[key] = get_image(get_texture(json_dict[key]))
                    continue
                case "parallax1" | "parallax2" | "horizon" | "foregroundparallax" | "foregroundparallax1" | "foregroundparallax2" | "cluttersprites":
                    str_conversion: str = json_dict[key]
                    scene_list: list = str_conversion.split(",")
                    image_list: list[Image.Image] = []
                    for scene in scene_list:
                        image_list.append(get_image(get_texture(scene)))
                    return_dict[key] = image_list
                    continue
            return_dict[key] = value
    return return_dict

def get_assets_image_and_data(Waa_ID: str) -> dict[str, dict]:
    json_dict: dict = get_waa(Waa_ID)
    element_dict: dict = json_dict["elements"]
    return_dict: dict[str, dict] = {}
    for element, element_data in element_dict.items():
        if element not in exclude_elements and element_data["asset"] not in exclude_asset:
            internal_dict: dict = {}
            internal_dict["image"] = get_image(get_sprite(element_data["asset"]))
            for element_name, data in element_data.items():
                if element_name in asset_collect_data:
                    internal_dict[element_name] = data
            return_dict[element] = internal_dict
    return return_dict

def build_canvas():
    global data
    output_path.mkdir(parents=True, exist_ok=True)
    waas: dict = data["waas"]
    scene_image_and_data: dict = {}
    assets_images_and_data: dict[str, dict] = {}
    blank_canvases: dict[str, tuple[str, tuple, str]] = {}
    width = 2040
    
    for waa in waas:
        scene_image_and_data[waa] = get_scene_image_and_data(waa)
        assets_images_and_data[waa] = get_assets_image_and_data(waa)
        width_str = scene_image_and_data[waa]["width"]
        float_width = float(width_str) * width
        new_width = int(float_width)
        blank_canvases[waa] = ("RGBA", (new_width, 576), "white")
    for name in blank_canvases:
        new_blank = Image.new(*blank_canvases[name])
        new_blank.save(f"{output_path}/{name}.png")

    test_img: Image.Image = scene_image_and_data["railcamp2_before"]["groundtexture"]
    start_image: Image.Image = Image.new(*blank_canvases["railcamp2_before"])
    resized = test_img.resize((1024,173))
    for i in range(0, 5101, 1024):
        start_image.paste(resized, (i, 403))
    for horizon_i in scene_image_and_data["railcamp2_before"]["horizon"]:
        horizon_img: Image.Image = horizon_i
        print(horizon_img.size)
        horizon_img.show()

    #os.startfile(output_path)

def start():
    load_assets()
    load_data()
    build_canvas()

start()
