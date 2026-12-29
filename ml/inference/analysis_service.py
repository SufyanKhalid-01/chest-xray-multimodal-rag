
import base64
from io import BytesIO

from PIL import Image

from ml.inference.segmentation_service import (
    segment_uploaded_xray,
)

from ml.inference.prediction_service import (
    predict_lung_only_image,
)

from ml.inference.gradcam_service import (
    generate_gradcam_for_top_prediction,
)

from ml.inference.uncertainty_service import (
    estimate_uncertainty,
)


def image_to_base64(image: Image.Image) -> str:
    """
    Convert a PIL image into a base64 PNG string.
    """

    output = BytesIO()

    image.save(
        output,
        format="PNG",
    )

    return base64.b64encode(
        output.getvalue()
    ).decode("utf-8")


def analyze_xray(original_image: Image.Image):
    """
    Complete chest X-ray analysis pipeline.

    Steps:
        1. Lung segmentation.
        2. Lung-only image generation.
        3. DenseNet121 prediction.
        4. Grad-CAM generation for top prediction.

    Returns:
        Dictionary containing predictions,
        lung mask, lung-only image and Grad-CAM.
    """

    # ------------------------------------------
    # Step 1: Validate image
    # ------------------------------------------

    if original_image is None:
        raise ValueError(
            "No X-ray image was provided."
        )

    original_image = original_image.convert(
        "RGB"
    )

    # ------------------------------------------
    # Step 2: Lung segmentation
    # ------------------------------------------

    segmentation_result = segment_uploaded_xray(
        original_image
    )

    lung_only_image = segmentation_result[
        "lung_only_image"
    ]

    mask_image = segmentation_result[
        "mask_image"
    ]

    # ------------------------------------------
    # Step 3: DenseNet121 prediction
    # ------------------------------------------

    prediction_result = predict_lung_only_image(
        lung_only_image
    )

    probabilities = prediction_result[
        "probabilities"
    ]

    predicted_conditions = prediction_result[
        "predicted_conditions"
    ]

    # ------------------------------------------
    # Step 3b: Uncertainty (US-16, MC Dropout)
    # ------------------------------------------

    uncertainty_result = estimate_uncertainty(
        lung_only_image
    )

    # ------------------------------------------
    # Step 4: Grad-CAM
    # ------------------------------------------

    gradcam_result = generate_gradcam_for_top_prediction(
        original_image,
        lung_only_image,
        probabilities,
    )

    gradcam_base64 = base64.b64encode(
        gradcam_result["image_bytes"]
    ).decode("utf-8")

    # ------------------------------------------
    # Step 5: Prepare response
    # ------------------------------------------

    return {
        "predictions": {
            "probabilities": probabilities,
            "predicted_conditions": predicted_conditions,
        },

        "uncertainty": uncertainty_result,

        "gradcam": {
            "condition": gradcam_result["condition"],
            "class_index": gradcam_result["class_index"],
            "probability": gradcam_result["probability"],
            "image_base64": gradcam_base64,
        },

        "segmentation": {
            "mask_base64": image_to_base64(mask_image),
            "lung_only_base64": image_to_base64(
                lung_only_image
            ),
        },
    }
