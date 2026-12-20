from pathlib import Path
from PIL import Image
import json

data_path = Path("./data/")
data: dict = {}


def get_image_dimensions(image: Image.Image) -> tuple[int, int]:
    return image.size


def load_data():
    data.clear()

    json_files = sorted(data_path.glob("*.json"))
    vanilla_files = ["data.json", "house.json"]

    ordered_files = []

    for filename in vanilla_files:
        vanilla_path = data_path / filename

        if vanilla_path in json_files:
            ordered_files.append(vanilla_path)
            json_files.remove(vanilla_path)

    ordered_files.extend(json_files)

    for json_file in ordered_files:
        with json_file.open("r", encoding="utf-8") as file:
            file_data = json.load(file)

        for key, value in file_data.items():
            if isinstance(value, dict):
                data.setdefault(key, {}).update(value)
            else:
                data[key] = value

        print(f"Loaded data: {json_file.name}")

    return data


def get_waa(waa_id: str) -> dict:
    return data["waas"][waa_id]