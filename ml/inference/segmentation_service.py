
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import SimpleITK as sitk

from PIL import Image, ImageOps


# --------------------------------------------------
# Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SEGMENTATION_PROJECT = (
    PROJECT_ROOT
    / "ml"
    / "segmentation"
)

SEGMENTATION_PACKAGE = (
    SEGMENTATION_PROJECT
    / "segment_lung_cxr"
)

SEGMENTATION_INFERENCE = (
    SEGMENTATION_PACKAGE
    / "inference"
)

SEGMENTATION_MODEL_PATH = (
    SEGMENTATION_PACKAGE
    / "data"
    / "weights"
    / "cxr_lung_segment_excluding_heart_224.pt"
)


# --------------------------------------------------
# Resolve cloned project's original import structure
# --------------------------------------------------

# The cloned inference script imports:
# from segment_lung_cxr.inference.utils import ...
#
# Add the directory containing segment_lung_cxr
# so Python can resolve that original import.

if str(SEGMENTATION_PROJECT) not in sys.path:
    sys.path.insert(
        0,
        str(SEGMENTATION_PROJECT),
    )


# Import original functions without modifying
# any file inside the cloned segmentation project.

from segment_lung_cxr.inference.inference_lung_segment import (
    _load_model,
    _predict_prob_model_input_size,
    _resample_prob_to_original_size,
    postprocess_segmentation,
    _srgb2gray,
)


# --------------------------------------------------
# Existing segmentation configuration
# --------------------------------------------------

IMAGE_SIZE = [224, 224]
PATCH_SIZE = [224, 224]

MASK_THRESHOLD = 0.5
POST_PROCESS = True


# --------------------------------------------------
# Load segmentation model once
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_segmentation_model():
    """
    Load the existing TorchScript segmentation model once.
    """

    if not SEGMENTATION_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Segmentation checkpoint not found: "
            f"{SEGMENTATION_MODEL_PATH}"
        )

    model, device = _load_model(
        SEGMENTATION_MODEL_PATH
    )

    print(
        f"Lung segmentation model loaded on: {device}"
    )

    return model, device


# --------------------------------------------------
# Convert uploaded image to SimpleITK
# --------------------------------------------------

def convert_pil_to_sitk(image: Image.Image):
    """
    Convert an uploaded PIL image into the grayscale
    SimpleITK representation expected by the original model.
    """

    image = ImageOps.exif_transpose(
        image
    ).convert("RGB")

    image_array = np.asarray(
        image,
        dtype=np.uint8,
    )

    sitk_image = sitk.GetImageFromArray(
        image_array,
        isVector=True,
    )

    grayscale_image = _srgb2gray(
        sitk_image
    )

    return grayscale_image


# --------------------------------------------------
# Generate lung segmentation mask
# --------------------------------------------------

def generate_lung_mask(image: Image.Image):
    """
    Generate a binary lung mask for one uploaded X-ray.
    """

    model, device = load_segmentation_model()

    original_sitk_image = convert_pil_to_sitk(
        image
    )

    # Use original cloned model inference function.
    probability_map = _predict_prob_model_input_size(
        original_sitk_image,
        model,
        device,
        IMAGE_SIZE,
        PATCH_SIZE,
    )

    # Restore probability map to original dimensions.
    probability_map_original = (
        _resample_prob_to_original_size(
            probability_map,
            original_sitk_image,
        )
    )

    # Apply original threshold.
    binary_mask = (
        probability_map_original > MASK_THRESHOLD
    )

    # Apply original post-processing.
    if POST_PROCESS:
        binary_mask = postprocess_segmentation(
            binary_mask
        )

    mask_array = sitk.GetArrayFromImage(
        binary_mask
    )

    mask_array = (
        mask_array > 0
    ).astype(np.uint8) * 255

    mask_image = Image.fromarray(
        mask_array
    )

    return mask_image


# --------------------------------------------------
# Create lung-only X-ray
# --------------------------------------------------

def create_lung_only_image(
    original_image: Image.Image,
    mask_image: Image.Image,
):
    """
    Remove pixels outside the predicted lung mask.

    Uses the same masking logic as the existing
    lung-only dataset preprocessing.
    """

    original_image = ImageOps.exif_transpose(
        original_image
    ).convert("RGB")

    original_array = np.asarray(
        original_image
    ).copy()

    mask_array = np.asarray(
        mask_image.convert("L")
    )

    if original_array.shape[:2] != mask_array.shape:
        raise ValueError(
            "Original image and segmentation mask "
            "dimensions do not match."
        )

    binary_mask = mask_array > 0

    original_array[~binary_mask] = 0

    return Image.fromarray(
        original_array,
        mode="RGB",
    )


# --------------------------------------------------
# Complete uploaded X-ray segmentation pipeline
# --------------------------------------------------

def segment_uploaded_xray(image: Image.Image):
    """
    Segment one uploaded chest X-ray.

    Returns:
        lung_only_image: PIL RGB image
        mask_image: PIL grayscale binary mask
    """

    mask_image = generate_lung_mask(
        image
    )

    lung_only_image = create_lung_only_image(
        image,
        mask_image,
    )

    return {
        "lung_only_image": lung_only_image,
        "mask_image": mask_image,
    }

