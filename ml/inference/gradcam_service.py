
from functools import lru_cache
from io import BytesIO

import numpy as np
import torch
import torch.nn.functional as F

from PIL import Image, ImageOps

from ml.inference.prediction_service import (
    CLASS_NAMES,
    DEVICE,
    load_prediction_model,
    preprocess_lung_image,
)


IMAGE_SIZE = 224
OVERLAY_ALPHA = 0.4


class GradCAM:

    def __init__(self, model, target_layer):
        self.model = model
        self.activations = None
        self.gradients = None

        target_layer.register_forward_hook(
            self.save_activations
        )

    def save_activations(self, module, inputs, output):

        # Prediction inference pass does not require Grad-CAM.
        # Skip hook registration when gradients are disabled.
        if not output.requires_grad:
            return

        self.activations = output.detach()

        output.register_hook(self.save_gradients)

    def save_gradients(self, gradient):

        self.gradients = gradient.detach()

    def generate(self, image_tensor, class_index):

        self.model.zero_grad(set_to_none=True)

        self.activations = None
        self.gradients = None

        # Explicitly disable inference mode and enable gradients.
        with torch.inference_mode(False):

            with torch.enable_grad():

                # Convert input into a normal tensor.
                image_tensor = image_tensor.detach().clone()

                output = self.model(image_tensor)

                if not output.requires_grad:
                    raise RuntimeError(
                        "Model output does not require gradients. "
                        "Check model parameters."
                    )

                probability = torch.sigmoid(
                    output[0, class_index]
                ).item()

                target_score = output[0, class_index]

                target_score.backward()

        if self.activations is None or self.gradients is None:
            raise RuntimeError(
                "Grad-CAM could not capture activations or gradients."
            )

        weights = torch.mean(
            self.gradients,
            dim=(2, 3),
            keepdim=True,
        )

        cam = torch.sum(
            weights * self.activations,
            dim=1,
            keepdim=True,
        )

        cam = F.relu(cam)

        cam = F.interpolate(
            cam,
            size=(IMAGE_SIZE, IMAGE_SIZE),
            mode="bilinear",
            align_corners=False,
        )

        cam = cam[0, 0]

        cam_min = cam.min()
        cam_max = cam.max()

        cam = (
            (cam - cam_min)
            / (cam_max - cam_min + 1e-8)
        )

        return cam.detach().cpu().numpy(), probability


@lru_cache(maxsize=1)
def load_gradcam():

    # Reuse the exact same model loaded by prediction_service.
    model = load_prediction_model()

    target_layer = model.features.denseblock4

    return GradCAM(model, target_layer)


def create_overlay(original_image, heatmap):

    original_image = original_image.convert("RGB")

    heatmap_array = np.clip(
        heatmap * 255,
        0,
        255,
    ).astype(np.uint8)

    heatmap_image = Image.fromarray(heatmap_array)

    heatmap_image = heatmap_image.resize(
        original_image.size,
        Image.Resampling.BILINEAR,
    )

    colored_heatmap = ImageOps.colorize(
        heatmap_image,
        black="#000040",
        mid="#ffff00",
        white="#ff0000",
    )

    overlay = Image.blend(
        original_image,
        colored_heatmap,
        0.25,
    )

    width, height = original_image.size

    comparison = Image.new(
        "RGB",
        (width * 2, height),
        color="white",
    )

    comparison.paste(original_image, (0, 0))
    comparison.paste(overlay, (width, 0))

    output = BytesIO()

    comparison.save(output, format="PNG")

    return output.getvalue()


def generate_gradcam(
    original_image,
    lung_only_image,
    class_index,
):

    if class_index not in range(len(CLASS_NAMES)):
        raise ValueError("Invalid condition index.")

    image_tensor = preprocess_lung_image(lung_only_image)

    gradcam = load_gradcam()

    heatmap, probability = gradcam.generate(
        image_tensor,
        class_index,
    )

    overlay_bytes = create_overlay(
        original_image,
        heatmap,
    )

    return {
        "condition": CLASS_NAMES[class_index],
        "class_index": class_index,
        "probability": round(probability * 100, 2),
        "image_bytes": overlay_bytes,
    }


def generate_gradcam_for_top_prediction(
    original_image,
    lung_only_image,
    probabilities,
):

    top_condition = max(
        probabilities,
        key=probabilities.get,
    )

    class_index = CLASS_NAMES.index(top_condition)

    return generate_gradcam(
        original_image,
        lung_only_image,
        class_index,
    )
