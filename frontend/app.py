import streamlit as st
import requests
from PIL import Image
from collections import defaultdict
import time

# Make sure this file exists in the same folder
from utils import get_recycling_instruction

# -----------------------------
# API
# -----------------------------
API_URL = "https://waste-classification-backend-655557326334.us-central1.run.app/predict"

# -----------------------------
# CLASSIFY FUNCTION (MUST BE AT THE TOP!)
# -----------------------------
def classify_image(image_bytes: bytes) -> dict:
    files = {"file": ("image.jpg", image_bytes, "image/jpeg")}
    try:
        response = requests.post(API_URL, files=files, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None

# -----------------------------
# PAGE SETUP
# -----------------------------
st.set_page_config(page_title="Smart Waste Classifier", layout="wide")
st.title("Smart Waste Classification")
st.markdown("Upload multiple images → instantly group them by waste type")

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:
    st.header("How to Use")
    st.markdown("1. Upload images\n2. Click **Process All Images**\n3. See results + recycling tips")

    st.header("Waste Types")
    st.markdown("- Cardboard\n- Glass\n- Metal\n- Paper\n- Plastic\n- Trash")

# -----------------------------
# UPLOADER
# -----------------------------
uploaded_files = st.file_uploader(
    "Choose images",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
    label_visibility="collapsed"
)

# -----------------------------
# PREVIEW (always open, nice grid)
# -----------------------------
if uploaded_files:
    st.markdown(f"**{len(uploaded_files)} image(s) ready**")

    with st.expander("Preview Uploaded Images", expanded=True):
        cols = st.columns(6)
        for i, file in enumerate(uploaded_files):
            with cols[i % 6]:
                img = Image.open(file)
                img.thumbnail((120, 120))
                st.image(img, use_column_width=True)
                name = file.name if len(file.name) < 18 else file.name[:15] + "..."
                st.caption(f"{i+1}. {name}")

    # -----------------------------
    # PROCESS BUTTON (ONLY ONE!)
    # -----------------------------
    if st.button("Process All Images", type="primary", use_container_width=True):
        progress = st.progress(0)
        status = st.empty()
        results = defaultdict(list)

        for idx, file in enumerate(uploaded_files):
            progress.progress((idx + 1) / len(uploaded_files))
            status.text(f"Processing {idx+1}/{len(uploaded_files)} → {file.name}")

            data = classify_image(file.getvalue())

            if data and "class" in data:
                waste = data["class"].lower()
                conf = data.get("confidence", 0)

                img = Image.open(file)
                img.thumbnail((220, 220))

                results[waste].append({
                    "img": img,
                    "conf": conf,
                    "name": file.name,
                    "num": idx + 1
                })

        progress.empty()
        status.empty()

        # -----------------------------
        # SHOW RESULTS
        # -----------------------------
        if results:
            st.success(f"Done! Processed {len(uploaded_files)} images")

            # Summary
            cols = st.columns(len(results))
            for col, (wt, items) in zip(cols, results.items()):
                col.metric(wt.title(), len(items), f"{len(items)/len(uploaded_files)*100:.0f}%")

            st.markdown("---")

            # Grouped results
            for waste_type, items in results.items():
                with st.expander(f"{waste_type.upper()} — {len(items)} items", expanded=True):
                    st.info(f"Recycling: {get_recycling_instruction(waste_type)}")

                    for i in range(0, len(items), 3):
                        row = st.columns(3)
                        for col, item in zip(row, items[i:i+3]):
                            with col:
                                st.image(item["img"],
                                         caption=f"#{item['num']} • {item['conf']:.1%}",
                                         use_column_width=True)
                                st.caption(item["name"][:28] + ("..." if len(item["name"]) > 28 else ""))

            # Report download only
            st.markdown("---")
            report = [
                "WASTE CLASSIFICATION REPORT",
                f"Date: {time.strftime('%Y-%m-%d %H:%M')}",
                f"Total images: {len(uploaded_files)}",
                "",
            ]
            for wt, cnt in results.items():
                report.append(f"{wt.upper()}: {len(cnt)} images")

            st.download_button(
                "Download Report.txt",
                "\n".join(report),
                file_name=f"waste_report_{time.strftime('%Y%m%d_%H%M')}.txt",
                use_container_width=True
            )

            if st.button("Clear & Upload New Images"):
                st.rerun()

        else:
            st.error("No images classified. Check your internet or image files.")

else:
    st.info("Upload images to start classifying")

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption("Smart Waste Classifier • 2025")