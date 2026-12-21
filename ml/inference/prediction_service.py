
from functools import lru_cache
from pathlib import Path

import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
from torchvision import transforms

from ml.models.densenet_model import create_densenet121


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "models"
    / "densenet121_lung_only_finetuned_best.pth"
)

# Model configuration
IMAGE_SIZE = 224

CLASS_NAMES = [
    "Cardiomegaly",
    "Pleural Effusion",
    "Atelectasis",
]

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# Same ImageNet normalization used for DenseNet121
preprocess = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])


@lru_cache(maxsize=1)
def load_prediction_model():
    """
    Load the fine-tuned lung-only DenseNet121 once.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found: {MODEL_PATH}"
        )

    model = create_densenet121(pretrained=False)

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=True,
    )

    model.load_state_dict(checkpoint["model_state_dict"])

    model.to(DEVICE)
    model.eval()

    print(f"DenseNet121 loaded on: {DEVICE}")

    return model


def preprocess_lung_image(image: Image.Image):
    """
    Prepare an already generated lung-only image
    for DenseNet121 inference.
    """

    image = image.convert("RGB")

    image = ImageOps.pad(
        image,
        (IMAGE_SIZE, IMAGE_SIZE),
        method=Image.Resampling.BILINEAR,
        color=(0, 0, 0),
    )

    tensor = preprocess(image)

    return tensor.unsqueeze(0).to(DEVICE)


def predict_lung_only_image(image: Image.Image):
    """
    Predict probabilities for all three conditions.

    Input:
        PIL image containing the lung-only X-ray.

    Output:
        Probabilities and predicted conditions.
    """

    model = load_prediction_model()

    input_tensor = preprocess_lung_image(image)

    with torch.inference_mode():
        logits = model(input_tensor)

        probabilities = torch.sigmoid(logits)[0]

    probability_values = probabilities.cpu().tolist()

    predictions = {
        class_name: round(float(probability) * 100, 2)
        for class_name, probability in zip(
            CLASS_NAMES,
            probability_values,
        )
    }

    predicted_conditions = [
        class_name
        for class_name, probability in predictions.items()
        if probability >= 50.0
    ]

    return {
        "probabilities": predictions,
        "predicted_conditions": predicted_conditions,
    }
