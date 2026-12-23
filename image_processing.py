
from PIL import Image, ImageOps
import colorsys


def detect_color(uploaded_file):

    try:
        # Handle an already-opened PIL Image
        if isinstance(uploaded_file, Image.Image):
            img = uploaded_file.copy()

        # Handle Streamlit uploaded files
        else:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)

            img = Image.open(uploaded_file)

        # Correct image orientation
        img = ImageOps.exif_transpose(img)

        # Convert image to RGB
        img = img.convert("RGB")

        # Resize for faster processing
        img.thumbnail((200, 200))

        # Find dominant color
        img = img.quantize(colors=5)
        palette = img.getpalette()
        color_counts = img.getcolors()

        dominant_color = max(color_counts)[1]

        index = dominant_color * 3

        r = palette[index]
        g = palette[index + 1]
        b = palette[index + 2]

        hex_color = "#{:02X}{:02X}{:02X}".format(r, g, b)

        # Convert RGB to HSV
        h, s, v = colorsys.rgb_to_hsv(
            r / 255,
            g / 255,
            b / 255
        )

        # Identify color name
        if v < 0.20:
            color_name = "Black"
        elif s < 0.15 and v > 0.85:
            color_name = "White"
        elif s < 0.15:
            color_name = "Grey"
        elif h < 0.04 or h >= 0.96:
            color_name = "Red"
        elif h < 0.10:
            color_name = "Orange"
        elif h < 0.17:
            color_name = "Yellow"
        elif h < 0.45:
            color_name = "Green"
        elif h < 0.56:
            color_name = "Cyan"
        elif h < 0.72:
            color_name = "Blue"
        elif h < 0.85:
            color_name = "Purple"
        else:
            color_name = "Pink"

        return color_name, hex_color

    except Exception as e:
        raise ValueError(f"Color detection failed: {e}")
