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

#def get_blank_canvas(Waa_ID) -> Image.Image: #TODO add this funtion to be called by build_canvas now so we can supply a list of Waa_ID we want to call it can unpack it and call this for everything called.


def render_parallax(parallax: str, parallax_dict: dict, image_canvas: Image.Image, scale: float) -> None:
    current_x = 0

    while current_x < image_canvas.width:
        for img in parallax_dict:
            img_width, img_height = get_image_dimensions(img)
        
            new_width = round(img_width * scale)
            new_height = round(img_height * scale)
        
            resized_img: Image.Image = img.convert("RGBA").resize((new_width, new_height))
            tinted_img = Image.new("RGBA", resized_img.size, ) #reassigned in the later if statements
            if parallax == "parallax2":
                tinted_img = Image.new("RGBA", resized_img.size, (180, 180, 180, 255))
            if parallax == "parallax1":
                tinted_img = Image.new("RGBA", resized_img.size, (85, 85, 85, 255))
            tinted_img.putalpha(resized_img.getchannel("A"))
        
            y = 403 - new_height
        
            image_canvas.paste(tinted_img, (current_x, y), tinted_img)
        
            current_x += new_width

def render_elements(elements: dict, image_canvas: Image.Image, x_scale: float, z_scale: float) -> None:

    sorted_elements = sorted(
        elements.values(),
        key=lambda element: float(element["z"]),
        reverse=True
    )

    for element in sorted_elements:
        img = element["image"].convert("RGBA")
        img_width, img_height = get_image_dimensions(img)

        width = float(element.get("width", 0)) or img_width
        height = float(element.get("height", 0)) or img_height

        depth = float(element["z"])
        depth_scale = 0.485 - (depth * 0.00054)

        new_width = round(width * depth_scale)
        new_height = round(height * depth_scale)

        img = img.resize((new_width, new_height))

        if element.get("flip", 0):
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        x = round(float(element["x"]) * x_scale)
        z = round(float(element["z"]) * z_scale)

        paste_x = x
        paste_y = image_canvas.height - z - new_height

        image_canvas.paste(img, (paste_x, paste_y), img)

def build_canvas(): #TODO add a called_waas: list as a passed parameter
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
    parallax1_images = scene_image_and_data["railcamp2_before"]["parallax1"]

    render_parallax("parallax2", parallax_images, start_image, 0.34)
    render_parallax("parallax1", parallax1_images, start_image, 0.21)

    resized = test_img.resize((1024,173))
    for i in range(0, 5101, 1024):
        start_image.paste(resized, (i, 403))
    
    horizon_img = scene_image_and_data["railcamp2_before"]["horizon"][0]
    horizon_img = horizon_img.convert("RGBA")

    horizon_y = 403 - horizon_img.height

    for x in range(0, start_image.width, horizon_img.width):
        start_image.paste(horizon_img, (x, horizon_y), horizon_img)

    render_elements(
        assets_images_and_data["railcamp2_before"],
        start_image,
        x_scale=1.30,
        z_scale=0.60
    )

    start_image.save(output_path / "railcamp2_before_test.png")
    preview = start_image.crop((0, 0, 1020, 576))
    preview.show()

    for name, element in assets_images_and_data["railcamp2_before"].items():
        print(f"\nElement: {name}")

        for key, value in element.items():
            if key == "image":
                print(f"  Image dimensions: {get_image_dimensions(value)}")
            else:
                print(f"  {key}: {value}")

    #os.startfile(output_path)

def start():
    load_assets()
    load_data()
    build_canvas()

start()
