import streamlit as st
import requests
from PIL import Image

from utils import get_recycling_instruction


# -----------------------------
# Configuration
# -----------------------------
API_URL = "http://127.0.0.1:5000/predict"  # CHANGE THIS


# -----------------------------
# Page setup
# -----------------------------
st.set_page_config(
    page_title="Smart Waste Classification",
    layout="centered"
)

st.title("Smart Waste Classification System")
st.write(
    "Upload an image of waste. The system will classify the item "
    "and provide appropriate recycling instructions."
)


# -----------------------------
# Image uploader
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload a waste image",
    type=["jpg", "jpeg", "png"]
)


# -----------------------------
# API call function
# -----------------------------
def send_image_to_api(image_bytes: bytes) -> dict:
    files = {
        "file": ("image.jpg", image_bytes, "image/jpeg")
    }
    response = requests.post(
        API_URL,
        files=files,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# -----------------------------
# Main logic
# -----------------------------
if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(
        image,
        caption="Uploaded Image",
        use_column_width=True
    )

    with st.spinner("Analyzing image..."):
        try:
            result = send_image_to_api(
                uploaded_file.getvalue()
            )
        except requests.exceptions.RequestException as e:
            st.error(
                "Unable to connect to the classification service."
            )
            st.stop()

    # Extract API results
    predicted_class = result["class"]
    confidence = result["confidence"]

    recycling_instruction = get_recycling_instruction(
        predicted_class
    )

    # -----------------------------
    # Results display
    # -----------------------------
    st.subheader("Prediction Results")
    st.write(f"**Waste Type:** {predicted_class}")
    st.write(f"**Confidence:** {confidence:.2f}")

    st.subheader("Recycling Instructions")
    st.success(recycling_instruction)
