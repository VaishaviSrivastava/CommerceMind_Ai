import ast


def parse_category_tree(category_tree: str):

    if not category_tree:
        return None, None, []

    try:

        tree = ast.literal_eval(category_tree)

        if not tree:
            return None, None, []

        levels = [
            level.strip()
            for level in tree[0].split(">>")
            if level.strip()
        ]

        category = levels[0]

        if len(levels) >= 2:
            sub_category = levels[-2]
        else:
            sub_category = levels[0]

        return category, sub_category, levels

    except Exception:
        return None, None, []