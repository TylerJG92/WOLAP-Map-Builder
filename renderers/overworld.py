from asset_loader import load_assets, get_sprite, get_texture, get_image
from pathlib import Path
from PIL import Image
import json
import unittest
import os

map_data = Path("./data/dont_commit/custom_data.json")
data: dict = {}
output_path = Path("./output/overworld/")

def load_data():
    global data
    with map_data.open("r", encoding="utf-8") as file:
        data = json.load(file)








def start():
    load_assets()
    load_data()

start()