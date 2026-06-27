from utils.image_downloader import ImageDownloader
from utils.pexels_client import PexelsClient


class ImageService:

    def __init__(self):
        self.client = PexelsClient()
        self.downloader = ImageDownloader()

    def download_subcategory(
        self,
        category: str,
        subcategory: str,
        count: int = 10,
    ):

        urls = self.client.get_image_urls(
            query=subcategory,
            per_page=count,
        )

        local_paths = []

        for index, url in enumerate(urls, start=1):

            path = self.downloader.download_image(
                image_url=url,
                category=category,
                subcategory=subcategory,
                image_number=index,
            )

            local_paths.append(path)

        return local_paths