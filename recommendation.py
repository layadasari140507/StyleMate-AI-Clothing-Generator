
import colorsys
from itertools import combinations


NEUTRALS = {
    "Black", "White", "Gray",
    "Beige", "Brown", "Navy"
}


def get_hue(hex_color):
    try:
        hex_color = hex_color.lstrip("#")

        r = int(hex_color[0:2], 16) / 255
        g = int(hex_color[2:4], 16) / 255
        b = int(hex_color[4:6], 16) / 255

        return colorsys.rgb_to_hsv(r, g, b)[0] * 360

    except (ValueError, TypeError, AttributeError):
        return None


def color_score(color1, color2):

    if color1 == color2:
        return 1.0

    if color1 in NEUTRALS or color2 in NEUTRALS:
        return 1.0

    hue1 = get_hue(color1)
    hue2 = get_hue(color2)

    if hue1 is None or hue2 is None:
        return 0.5

    difference = abs(hue1 - hue2)
    difference = min(difference, 360 - difference)

    if 145 <= difference <= 215:
        return 0.95
    elif difference <= 45:
        return 0.85
    elif difference <= 145:
        return 0.75
    else:
        return 0.55


def generate_outfits(items, occasion, style):

    # Filter clothes based on occasion and style
    filtered_items = [
        item for item in items
        if (
            (item["occasion"] == "Any"
             or item["occasion"] == occasion)
            and
            (item["style"] == "Any"
             or item["style"] == style)
        )
    ]

    # Separate clothing categories
    tops = [i for i in filtered_items if i["category"] == "Top"]
    bottoms = [i for i in filtered_items if i["category"] == "Bottom"]
    shoes = [i for i in filtered_items if i["category"] == "Shoes"]
    dresses = [i for i in filtered_items if i["category"] == "Dress"]

    outfits = []

    # Top + Bottom + Shoes
    for top in tops:
        for bottom in bottoms:
            for shoe in shoes:

                score = (
                    color_score(top["color_hex"], bottom["color_hex"]) +
                    color_score(top["color_hex"], shoe["color_hex"]) +
                    color_score(bottom["color_hex"], shoe["color_hex"])
                ) / 3

                outfits.append({
                    "items": [top, bottom, shoe],
                    "score": score
                })

    # Dress + Shoes
    for dress in dresses:
        for shoe in shoes:

            score = color_score(
                dress["color_hex"],
                shoe["color_hex"]
            )

            outfits.append({
                "items": [dress, shoe],
                "score": score
            })

    # Sort by best color matching
    outfits.sort(
        key=lambda outfit: outfit["score"],
        reverse=True
    )

    return outfits[:8]
