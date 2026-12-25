"""
US-16: Uncertainty Score using MC Dropout (Monte Carlo Dropout).

The idea in plain words:
    Our DenseNet121 has a dropout layer just before its final layer.
    Dropout randomly switches off some of the information going into
    the final layer. Normally it is switched OFF when we predict, so
    the model gives one fixed answer.

    For uncertainty we switch dropout ON and ask the model the same
    question many times. Each time a different random part is switched
    off, so each answer is slightly different.

    - Answers almost the same every time  -> the model is steady  -> low uncertainty
    - Answers jump around a lot           -> the model is unsure  -> high uncertainty

    The "spread" of the answers (the standard deviation) is the
    uncertainty for each condition.
"""

import torch
import torch.nn.functional as F
from PIL import Image

from ml.models.densenet_model import DROPOUT_RATE

from ml.inference.prediction_service import (
    CLASS_NAMES,
    load_prediction_model,
    preprocess_lung_image,
)


# How many times we ask the model the same question.
# More passes = a steadier estimate. Change this one number if needed.
MC_PASSES = 100

# Dropout is random. Fixing the "seed" makes the random choices
# repeat in the same order, so the same X-ray always gets the same
# uncertainty score instead of a slightly different one each time.
MC_SEED = 42


def estimate_uncertainty(image: Image.Image) -> dict:
    """
    Estimate the uncertainty of each condition with MC Dropout.

    Input:
        PIL image containing the lung-only X-ray
        (the same image the normal prediction uses).

    Output:
        The spread of the answers for each condition, on a 0-1 scale.
        Example: 0.08 means the answers moved by about 8 percentage
        points from one pass to the next.
    """

    # The same model and the same image preparation
    # that the normal prediction uses.
    model = load_prediction_model()

    input_tensor = preprocess_lung_image(image)

    # model.classifier has two parts:
    #   [0] the dropout layer
    #   [1] the final layer that gives the three answers
    final_layer = model.classifier[1]

    # Start the random choices from the same point every time.
    torch.manual_seed(MC_SEED)

    with torch.inference_mode():

        # ------------------------------------------
        # Step 1: Read the image ONCE
        # ------------------------------------------
        # Everything before the dropout layer gives exactly the
        # same result every time, so we only need to run it once.
        # (These three lines are what DenseNet121 does internally
        # before its classifier.)

        feature_maps = F.relu(model.features(input_tensor))

        pooled = F.adaptive_avg_pool2d(feature_maps, (1, 1))

        image_features = torch.flatten(pooled, 1)

        # ------------------------------------------
        # Step 2: Ask the final layer MANY times,
        #         with dropout switched ON
        # ------------------------------------------

        all_passes = []

        for _ in range(MC_PASSES):

            # training=True is what keeps dropout switched on.
            dropped_features = F.dropout(
                image_features,
                p=DROPOUT_RATE,
                training=True,
            )

            logits = final_layer(dropped_features)

            # sigmoid turns the raw numbers into probabilities (0-1).
            probabilities = torch.sigmoid(logits)[0]

            all_passes.append(probabilities)

        # ------------------------------------------
        # Step 3: Measure how much the answers moved
        # ------------------------------------------
        # One row per pass, one column per condition.

        stacked = torch.stack(all_passes)

        # Standard deviation down each column =
        # the spread of the answers for that condition.
        spread = stacked.std(dim=0)

    spread_values = spread.cpu().tolist()

    per_condition = {
        class_name: round(float(value), 4)
        for class_name, value in zip(
            CLASS_NAMES,
            spread_values,
        )
    }

    return {
        "method": "MC Dropout",
        "passes": MC_PASSES,
        "per_condition": per_condition,
    }
