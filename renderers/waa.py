from asset_loader import main
from pathlib import Path
from PIL import Image

data_path = Path("./data/dont_commit/")
data = data_path.glob("*.json")


main()