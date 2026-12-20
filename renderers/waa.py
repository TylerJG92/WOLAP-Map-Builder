from asset_loader import load_assets, get_sprite, get_texture, get_image
from image_utils import get_image_dimensions, get_waa, load_data, data
from pathlib import Path
from PIL import Image
import json
import unittest
import os

output_path = Path("./output/waa/")
exclude_elements: list[str] = ["horse", "pardner"]
exclude_asset: list[str] = ["none", None, ""]
before_element_collect_data: list[str] = ["name", "width", "camera", "dark", "darkness", "ground", "groundtexture", "leftwall", "rightwall",
                                          "cornersprite", "parallax1", "parallax2", "horizon", "foregroundparallax", "foregroundparallax1", 
                                          "foregroundparallax2", "cluttersprites", "foregroundbrightness", "foregroundcurtains", "foregroundparallaxoffset", 
                                          "foregroundparallaxalpha", "foregroundparallaxspeed", "horizontilt", "groundspeed", "parallax1shader", 
                                          "elvibrato", "cluttercount", "clutterspeed"]
asset_collect_data: list[str] = ["asset", "x", "z", "height", "width", "flip"]

test_waas = [ #TODO Remove once testing can be broadened
    "railcamp2_before",
    "bandit10",
    "bandit2",
    "dirtwater",
    "tut_mine2",
    "shroomcave_lounge"
]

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
                        image_list.append(get_image(get_sprite(scene)))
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
    
    for waa in test_waas: #TODO change test_waas to waas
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

    parallax_images = scene_image_and_data["railcamp2_before"]["parallax2"]

    scale = 0.34
    current_x = 0

    while current_x < start_image.width:
        for img in parallax_images:
            img_width, img_height = get_image_dimensions(img)

            new_width = round(img_width * scale)
            new_height = round(img_height * scale)

            resized_img = img.convert("RGBA").resize((new_width, new_height))

            tinted_img = Image.new("RGBA", resized_img.size, (180, 180, 180, 255))
            tinted_img.putalpha(resized_img.getchannel("A"))

            y = 403 - new_height

            start_image.paste(tinted_img, (current_x, y), tinted_img)

            current_x += new_width

    parallax1_images = scene_image_and_data["railcamp2_before"]["parallax1"]

    scale = 0.30
    current_x = 0

    while current_x < start_image.width:
        for img in parallax1_images:
            img_width, img_height = get_image_dimensions(img)

            new_width = round(img_width * scale)
            new_height = round(img_height * scale)

            resized_img = img.convert("RGBA").resize((new_width, new_height))

            tinted_img = Image.new("RGBA", resized_img.size, (85, 85, 85, 255))
            tinted_img.putalpha(resized_img.getchannel("A"))

            y = 403 - new_height

            start_image.paste(tinted_img, (current_x, y), tinted_img)

            current_x += new_width

    resized = test_img.resize((1024,173))
    for i in range(0, 5101, 1024):
        start_image.paste(resized, (i, 403))
    
    horizon_img = scene_image_and_data["railcamp2_before"]["horizon"][0]
    horizon_img = horizon_img.convert("RGBA")

    horizon_y = 403 - horizon_img.height

    for x in range(0, start_image.width, horizon_img.width):
        start_image.paste(horizon_img, (x, horizon_y), horizon_img)

    start_image.save(output_path / "railcamp2_before_test.png")
    preview = start_image.crop((450, 0, 1470, 576))
    preview.show()

    parallax1_images = scene_image_and_data["railcamp2_before"]["parallax1"]

    for i, img in enumerate(parallax1_images):
        print(f"Parallax1 image {i}: {get_image_dimensions(img)}")

    total_width = sum(img.width for img in parallax1_images)

    print(f"Total parallax1 width: {total_width}")
    print(f"Parallax1 scale: {start_image.width / total_width}")

    #os.startfile(output_path)

def start():
    load_assets()
    load_data()
    build_canvas()

start()
