import pandas as pd

from category_parser import parse_category_tree

df = pd.read_csv("src/scripts\catalog\clean_products.csv")

for row in df["product_category_tree"].head(5):

    category, sub_category, path = parse_category_tree(row)

    print("=" * 60)
    print("Category :", category)
    print("Sub Category :", sub_category)
    print("Full Path :", path)