import streamlit as st
import tempfile
from utils.predict_single_image import predict_season
from utils.color_palettes import SEASON_PALETTES
from PIL import Image, ImageDraw, ImageFont
import io

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="Seasonal Color Analysis",
    layout="centered"
)

st.title("🎨 Seasonal Color Analysis")
st.write("Upload a clear, front-facing photo in natural lighting.")

# ===============================
# FILE UPLOAD
# ===============================
uploaded_file = st.file_uploader(
    "Upload your photo",
    type=["jpg", "png", "jpeg"]
)

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded_file.read())

    st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)

    season = predict_season(tfile.name)

    if season:
        st.markdown(f"## ✨ Your Season: {season}")
        palette = SEASON_PALETTES[season]

        # ===============================
        # COMPACT SWATCH GRID
        # ===============================
        def show_palette(title, colors_dict):
            st.markdown(f"### {title}")

            cols = st.columns(4)

            for i, (name, hex_code) in enumerate(colors_dict.items()):
                with cols[i % 4]:
                    st.markdown(
                        f"""
                        <div style="
                            width:100%;
                            height:90px;
                            background:{hex_code};
                            border-radius:10px;
                            display:flex;
                            align-items:end;
                            justify-content:center;
                            padding-bottom:6px;
                            box-shadow:0 2px 8px rgba(0,0,0,0.3);
                        ">
                            <span style="
                                font-weight:900;
                                font-size:14px;
                                color:{'white' if int(hex_code[1:3],16)<120 else 'black'};
                                letter-spacing:1px;
                            ">
                                {hex_code.replace('#','')}
                            </span>
                        </div>

                        <div style="
                            text-align:center;
                            font-size:13px;
                            margin-top:4px;
                            font-weight:600;
                        ">
                            {name}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        show_palette("🎨 Best Colors", palette["best_colors"])
        show_palette("🚫 Colors To Avoid", palette["avoid_colors"])

        # ===============================
        # DOWNLOADABLE PALETTE (COMPACT)
        # ===============================
        def get_text_color(hex_color):
            r = int(hex_color[1:3], 16)
            g = int(hex_color[3:5], 16)
            b = int(hex_color[5:7], 16)
            brightness = (r*299 + g*587 + b*114) / 1000
            return "black" if brightness > 140 else "white"

        def generate_palette_image(season_name, colors_dict):
            width = 1600
            height = 160  # 🔥 VERY COMPACT

            img = Image.new("RGB", (width, height), "white")
            draw = ImageDraw.Draw(img)

            try:
                font_title = ImageFont.truetype("arial.ttf", 40)
                font_hex = ImageFont.truetype("arial.ttf", 42)
            except:
                font_title = ImageFont.load_default()
                font_hex = ImageFont.load_default()

            # ---- SMALL TITLE ----
            title_text = season_name.upper()
            text_w = draw.textlength(title_text, font=font_title)

            draw.text(
                ((width - text_w) / 2, 5),
                title_text,
                fill="black",
                font=font_title
            )

            # ---- COLOR STRIP ----
            colors_list = list(colors_dict.items())
            n = len(colors_list)
            block_w = width // n

            strip_top = 50
            strip_h = 90

            for i, (name, hex_code) in enumerate(colors_list):
                x1 = i * block_w
                x2 = x1 + block_w

                # rectangle
                draw.rectangle(
                    [x1, strip_top, x2, strip_top + strip_h],
                    fill=hex_code
                )

                # HEX TEXT INSIDE BLOCK
                hex_text = hex_code.replace("#", "")
                text_w = draw.textlength(hex_text, font=font_hex)

                text_color = get_text_color(hex_code)

                draw.text(
                    (
                        x1 + (block_w - text_w) / 2,
                        strip_top + (strip_h - 42) / 2
                    ),
                    hex_text,
                    fill=text_color,
                    font=font_hex
                )

            return img

        st.markdown("## 🎨 Your Downloadable Palette")

        palette_image = generate_palette_image(
            season,
            palette["best_colors"]
        )

        st.image(palette_image, use_container_width=True)

        buffer = io.BytesIO()
        palette_image.save(buffer, format="PNG")
        buffer.seek(0)

        st.download_button(
            label="⬇ Download Palette",
            data=buffer,
            file_name=f"{season}_palette.png",
            mime="image/png"
        )