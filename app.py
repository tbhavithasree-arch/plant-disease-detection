from flask import Flask, render_template, request
from PIL import Image
import numpy as np
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    if "image" not in request.files:
        return "No image uploaded"

    file = request.files["image"]

    if file.filename == "":
        return "No image selected"

    # Save uploaded image
    image_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(image_path)

    # Open image
    image = Image.open(image_path).convert("RGB")
    image = image.resize((224, 224))

    # Convert image to array
    img = np.array(image)

    # Calculate average RGB values
    red = np.mean(img[:, :, 0])
    green = np.mean(img[:, :, 1])
    blue = np.mean(img[:, :, 2])

    # Simple plant health estimation
    green_ratio = green / (red + green + blue + 1)

    healthy_percentage = min(100, max(0, green_ratio * 250))
    unhealthy_percentage = 100 - healthy_percentage

    if healthy_percentage >= 50:
        status = "Healthy"
    else:
        status = "Unhealthy"

    confidence = max(healthy_percentage, unhealthy_percentage)

    return render_template(
        "result.html",
        image_path="/" + image_path.replace("\\", "/"),
        status=status,
        healthy=round(healthy_percentage, 2),
        unhealthy=round(unhealthy_percentage, 2),
        confidence=round(confidence, 2)
    )


if __name__ == "__main__":
    app.run(debug=True)