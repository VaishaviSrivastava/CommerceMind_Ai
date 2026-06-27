from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_ROOT))
from utils.pexels_client import PexelsClient

client = PexelsClient()

urls = client.get_image_urls(
    "Laptop",
    per_page=5
)

for url in urls:
    print(url)