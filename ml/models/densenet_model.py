
"""
DenseNet121 Model Architecture
Chest X-Ray Multi-Label Classification

Output labels:
1. Cardiomegaly
2. Pleural Effusion
3. Atelectasis
"""

import torch.nn as nn
from torchvision.models import densenet121, DenseNet121_Weights


# ============================================================
# MODEL CONFIGURATION
# ============================================================

NUM_CLASSES = 3
DROPOUT_RATE = 0.3


# ============================================================
# CREATE DENSENET121 MODEL
# ============================================================

def create_densenet121(pretrained=True):

    # Load pretrained DenseNet121
    if pretrained:
        weights = DenseNet121_Weights.DEFAULT
    else:
        weights = None

    model = densenet121(weights=weights)

    # Get original classifier input features
    input_features = model.classifier.in_features

    # Replace original ImageNet classifier
    model.classifier = nn.Sequential(

        nn.Dropout(p=DROPOUT_RATE),

        nn.Linear(
            input_features,
            NUM_CLASSES
        )
    )

    return model
