from __future__ import annotations

import os
from typing import List

import requests
from dotenv import load_dotenv

load_dotenv()


class PexelsClient:
    """
    Handles communication with the Pexels API.
    """

    BASE_URL = "https://api.pexels.com/v1/search"

    def __init__(self):
        self.api_key = os.getenv("PEXELS_API_KEY")

        if not self.api_key:
            raise ValueError(
                "PEXELS_API_KEY not found in .env file."
            )

        self.headers = {
            "Authorization": self.api_key
        }

    def search_images(
        self,
        query: str,
        per_page: int = 10
    ) -> List[dict]:
        """
        Search product images.
        """

        params = {
            "query": query,
            "per_page": per_page
        }

        response = requests.get(
            self.BASE_URL,
            headers=self.headers,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        return data.get("photos", [])

    def get_image_urls(
        self,
        query: str,
        per_page: int = 10
    ) -> List[str]:
        """
        Returns original image URLs.
        """

        photos = self.search_images(
            query=query,
            per_page=per_page
        )

        image_urls = []

        for photo in photos:
            src = photo.get("src", {})

            if "large2x" in src:
                image_urls.append(src["large2x"])

        return image_urls