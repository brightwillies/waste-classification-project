import torch
import torch.nn as nn
from torchvision.models import efficientnet_b3, EfficientNet_B3_Weights
from torchvision import transforms
from PIL import Image
import json
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

# --------------------------------------------------------
# Load class names
# --------------------------------------------------------
with open("class_names.json", "r") as f:
    CLASS_NAMES = json.load(f)

# --------------------------------------------------------
# Eval transforms From Bernice IPYNB
# --------------------------------------------------------
eval_transforms = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])

# --------------------------------------------------------
# Load model function maintaining the model Architecture from the notebook
# --------------------------------------------------------
def load_model(model_path: str):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = efficientnet_b3(weights=EfficientNet_B3_Weights.DEFAULT)

    num_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(num_features, len(CLASS_NAMES))

    state_dict = torch.load(model_path, map_location=device)
    model.load_state_dict(state_dict)

    model.to(device)
    model.eval()
    return model, device

model, device = load_model("my_efficientnet_b3_finetuned_best.pth")

# --------------------------------------------------------
# Prediction helper function
# --------------------------------------------------------
def predict_image_from_file(file) -> dict:
    image = Image.open(file).convert("RGB")
    tensor = eval_transforms(image).unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(tensor)
        probs = torch.softmax(output, dim=1)
        conf, idx = torch.max(probs, dim=1)

    return {
        "class": CLASS_NAMES[idx.item()],
        "confidence": float(conf.item())
    }

# --------------------------------------------------------
# Flask API endpoint
# --------------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    result = predict_image_from_file(file)

    return jsonify(result)


@app.route("/", methods=["GET"])
def home():
    return "<h1>Smart Waste Classification API</h1><p>POST an image file to /predict</p>"

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

