import ast


def parse_images(image_column):
    """
    Convert Flipkart image column into a Python list.

    Example:

    Input:
    '["url1","url2","url3"]'

    Output:
    ["url1","url2","url3"]
    """

    if not image_column:
        return []

    try:

        images = ast.literal_eval(image_column)

        if isinstance(images, list):

            images = [
                img.strip()
                for img in images
                if img.strip()
            ]

            return images

    except Exception:

        pass

    return []