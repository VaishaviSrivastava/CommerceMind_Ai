import pandas as pd

from image_parser import parse_images

df = pd.read_csv("src/scripts\catalog\clean_products.csv")

for i in range(5):

    print("=" * 80)

    print(df.iloc[i]["product_name"])

    print()

    images = parse_images(
        df.iloc[i]["image"]
    )

    print(images)

    print(f"Total Images : {len(images)}")