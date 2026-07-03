import pandas as pd

from specification_parser import parse_specifications

df = pd.read_csv("src/scripts\catalog\clean_products.csv")

for i in range(5):

    print("=" * 80)

    print(df.iloc[i]["product_name"])

    print()

    attributes = parse_specifications(
        df.iloc[i]["product_specifications"]
    )

    for key, value in attributes.items():

        print(f"{key} : {value}")

