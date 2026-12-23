
import streamlit as st
import secrets
from pathlib import Path
from PIL import Image

from database import (
    initialize_database,
    register_user,
    authenticate_user,
    add_clothing,
    get_wardrobe,
    delete_clothing
)

from image_processing import detect_color
from recommendation import generate_outfits

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="StyleMate AI",
    page_icon="👗",
    layout="wide"
)

ROOT = Path(__file__).parent
WARDROBE_DIR = ROOT / "data" / "wardrobe"
WARDROBE_DIR.mkdir(parents=True, exist_ok=True)

initialize_database()

CATEGORIES = [
    "Top", "Bottom", "Dress",
    "Shoes", "Outerwear", "Accessory"
]

OCCASIONS = [
    "Casual", "College", "Office",
    "Party", "Formal", "Traditional",
    "Travel", "Any"
]

STYLES = [
    "Casual", "Smart casual", "Formal",
    "Streetwear", "Traditional", "Sporty", "Any"
]

# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- LOGIN ----------------

def login_page():

    st.title("👗 StyleMate")
    st.subheader("Your Personal AI Fashion Assistant")

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    with login_tab:

        username = st.text_input(
            "Username", key="login_username"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):

            user = authenticate_user(
                username, password
            )

            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid username or password")

    with register_tab:

        new_user = st.text_input(
            "Create Username", key="new_user"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="new_password"
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password"
        )

        if st.button("Register"):

            if len(new_user.strip()) < 3:
                st.error("Username must have at least 3 characters.")

            elif len(new_password) < 8:
                st.error("Password must have at least 8 characters.")

            elif new_password != confirm:
                st.error("Passwords do not match")

            elif register_user(new_user, new_password):
                st.success("Account created! Please login.")

            else:
                st.error("Username already exists")


if st.session_state.user is None:
    login_page()
    st.stop()

user = st.session_state.user
user_id = user["id"]

# ---------------- HEADER ----------------

st.title("👗 StyleMate – AI Clothing Generator")

st.write(
    f"Welcome, **{user['username']}**! "
    "Create beautiful outfit combinations."
)

if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

# ---------------- TABS ----------------

add_tab, generate_tab, wardrobe_tab = st.tabs([
    "➕ Add Clothes",
    "✨ Generate Outfit",
    "🧺 My Wardrobe"
])

# ---------------- ADD CLOTHES ----------------

with add_tab:

    st.header("Upload Your Clothing")

    with st.form("upload_form"):

        uploaded = st.file_uploader(
            "Upload clothing image",
            type=["jpg", "jpeg", "png", "webp"]
        )

        name = st.text_input("Clothing Name")

        category = st.selectbox(
            "Category", CATEGORIES
        )

        occasion = st.selectbox(
            "Suitable Occasion", OCCASIONS
        )

        style = st.selectbox(
            "Clothing Style", STYLES
        )

        submit = st.form_submit_button("Save Clothes")

    if submit:

        if uploaded is None:
            st.error("Please upload an image.")

        else:

            try:
                image = Image.open(uploaded).convert("RGB")

                color, hex_color = detect_color(image)

                folder = WARDROBE_DIR / str(user_id)
                folder.mkdir(parents=True, exist_ok=True)

                filename = secrets.token_hex(12) + ".jpg"

                image.thumbnail((1200, 1200))
                image.save(folder / filename, "JPEG", quality=88)

                add_clothing(
                    user_id,
                    name.strip() or category,
                    category,
                    color,
                    hex_color,
                    occasion,
                    style,
                    filename
                )

                st.success(
                    f"Saved successfully! Detected color: {color}"
                )

                st.rerun()

            except Exception as e:
                st.error(f"Image processing failed: {e}")

# ---------------- GENERATE OUTFITS ----------------

with generate_tab:

    st.header("Find Your Perfect Outfit")

    items = get_wardrobe(user_id)

    if not items:

        st.info("Upload some clothes first.")

    else:

        occasion = st.selectbox(
            "Select Occasion", OCCASIONS[:-1]
        )

        style = st.selectbox(
            "Select Style", STYLES[:-1]
        )

        if st.button("Generate Outfit ✨"):

            clothes = [
                {
                    "id": row[0],
                    "name": row[2],
                    "category": row[3],
                    "color": row[4],
                    "color_hex": row[5],
                    "occasion": row[6],
                    "style": row[7],
                    "image_name": row[8]
                }
                for row in items
            ]

            outfits = generate_outfits(
                clothes, occasion, style
            )

            if not outfits:

                st.warning(
                    "No matching outfit found. "
                    "Add a top, bottom and shoes, "
                    "or a dress and shoes."
                )

            else:

                for number, outfit in enumerate(
                    outfits, start=1
                ):

                    st.subheader(f"Outfit {number}")

                    cols = st.columns(
                        len(outfit["items"])
                    )

                    for col, item in zip(
                        cols, outfit["items"]
                    ):

                        with col:

                            image_path = (
                                WARDROBE_DIR /
                                str(user_id) /
                                item["image_name"]
                            )

                            if image_path.exists():
                                st.image(
                                    Image.open(image_path),
                                    use_container_width=True
                                )

                            st.write(f"**{item['name']}**")
                            st.caption(
                                f"{item['category']} | "
                                f"{item['color']}"
                            )

                    percentage = int(
                        outfit["score"] * 100
                    )

                    st.progress(
                        percentage,
                        text=f"Color matching: {percentage}%"
                    )

                    st.divider()

# ---------------- DIGITAL WARDROBE ----------------

with wardrobe_tab:

    st.header("My Digital Wardrobe")

    items = get_wardrobe(user_id)

    if not items:

        st.info("Your wardrobe is empty.")

    else:

        category_filter = st.selectbox(
            "Filter by category",
            ["All"] + CATEGORIES
        )

        for row in items:

            item_id = row[0]
            item_category = row[3]

            if (
                category_filter != "All"
                and category_filter != item_category
            ):
                continue

            col1, col2, col3 = st.columns([1, 3, 1])

            image_path = (
                WARDROBE_DIR /
                str(user_id) /
                row[8]
            )

            with col1:

                if image_path.exists():
                    st.image(
                        Image.open(image_path),
                        width=110
                    )

            with col2:

                st.write(f"**{row[2]}**")

                st.caption(
                    f"{row[3]} | {row[4]} | "
                    f"{row[6]} | {row[7]}"
                )

            with col3:

                if st.button(
                    "Delete",
                    key=f"delete_{item_id}"
                ):

                    delete_clothing(
                        user_id, item_id
                    )

                    st.rerun()

# ---------------- FOOTER ----------------

st.sidebar.divider()

st.sidebar.title("About StyleMate")

st.sidebar.write(
    "Your digital wardrobe and outfit recommendation assistant."
)

st.sidebar.caption(
    "Built with Python, Streamlit and image processing."
)
