from __future__ import annotations

import os
from pathlib import Path

import requests


class ImageDownloader:
    """
    Downloads images and stores them locally.
    """

    def __init__(self, root_folder: str = "assets/products"):
        self.root = Path(root_folder)

    def create_folder(self, category: str, subcategory: str) -> Path:
        folder = self.root / category / subcategory
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def download_image(
        self,
        image_url: str,
        category: str,
        subcategory: str,
        image_number: int,
    ) -> str:

        folder = self.create_folder(category, subcategory)

        filename = (
            subcategory.lower()
            .replace(" ", "_")
            + f"_{image_number}.jpg"
        )

        filepath = folder / filename

        if filepath.exists():
            print(f"✓ Exists: {filename}")
            return str(filepath)

        response = requests.get(image_url, timeout=60)
        response.raise_for_status()

        with open(filepath, "wb") as file:
            file.write(response.content)

        print(f"Downloaded {filename}")

        return str(filepath)