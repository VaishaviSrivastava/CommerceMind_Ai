import re


def clean_key(key):
    """
    Convert:
    'Primary Material'
    ->
    'primary_material'
    """

    key = key.lower()
    key = key.replace("&", "and")
    key = key.replace("-", "_")
    key = key.replace(" ", "_")

    return key


def parse_specifications(specification_text):

    if not specification_text:
        return {}

    attributes = {}

    try:

        # Matches:
        # "key"=>"Color", "value"=>"Blue"

        matches = re.findall(
            r'"key"=>"(.*?)",\s*"value"=>"(.*?)"',
            specification_text
        )

        for key, value in matches:

            key = clean_key(key)

            attributes[key] = value.strip()

    except Exception:

        pass

    return attributes