# =============================================================================
# SECTION 0: IMPORTS & CONFIGURATION
# =============================================================================
from pathlib import Path
import json
import pandas as pd
from PIL import Image

from ml.inference.prediction_service import (
    CLASS_NAMES,
    load_prediction_model,
    preprocess_lung_image,
)
import torch


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Where to save the computed reliability results (used later by backend)
OUTPUT_JSON_PATH = PROJECT_ROOT / "ml" / "evaluation" / "reliability_results.json"

# Number of confidence bins (0.0-0.1, 0.1-0.2, ... 0.9-1.0)
NUM_BINS = 10


# =============================================================================
# SECTION 1: CALIBRATION MATH (RELIABILITY BINS)
# =============================================================================
def compute_reliability_bins(y_true, y_prob, num_bins=NUM_BINS):
    """
    Compare predicted confidence vs. observed accuracy for one condition.

    y_true: list of 0/1 ground-truth labels
    y_prob: list of predicted probabilities (0.0 to 1.0)
    """
    bins = []
    total_samples = len(y_true)

    if total_samples == 0:
        return {"bins": [], "ece": None, "samples": 0}

    ece = 0.0  # Expected Calibration Error

    for i in range(num_bins):
        low = i / num_bins
        high = (i + 1) / num_bins

        # Select predictions whose confidence falls into this bin
        indices = [
            idx for idx, p in enumerate(y_prob)
            if (low <= p < high) or (i == num_bins - 1 and p == 1.0)
        ]

        count = len(indices)

        if count > 0:
            avg_confidence = sum(y_prob[idx] for idx in indices) / count
            observed_accuracy = sum(y_true[idx] for idx in indices) / count
            ece += (count / total_samples) * abs(avg_confidence - observed_accuracy)
        else:
            avg_confidence = None
            observed_accuracy = None

        bins.append({
            "bin_start": round(low, 2),
            "bin_end": round(high, 2),
            "count": count,
            "mean_confidence": round(avg_confidence, 4) if avg_confidence is not None else None,
            "observed_accuracy": round(observed_accuracy, 4) if observed_accuracy is not None else None,
        })

    return {
        "bins": bins,
        "ece": round(ece, 4),
        "samples": total_samples,
    }


# =============================================================================
# SECTION 2: HELPER TO MATCH CSV COLUMNS & IMAGE PATHS
# =============================================================================
def find_column(df, possible_names):
    """Finds a column in DataFrame ignoring case/underscores."""
    normalized = {col.lower().replace("_", ""): col for col in df.columns}
    for name in possible_names:
        key = name.lower().replace("_", "")
        if key in normalized:
            return normalized[key]
    return None


def resolve_image_path(row, images_root: Path):
    """Finds the lung-only image path for a CSV row."""
    for col in ["lung_only_path", "image_path", "filename", "image"]:
        if col in row and pd.notna(row[col]):
            path = Path(str(row[col]))
            if path.is_absolute() and path.exists():
                return path
            candidate = images_root / path
            if candidate.exists():
                return candidate
    return None


# =============================================================================
# SECTION 3: RUN OFFLINE EVALUATION ON HELD-OUT TEST CSV
# =============================================================================
def evaluate_held_out_dataset(csv_path: Path, images_root: Path):
    """
    Runs the trained model on a held-out test CSV and computes
    reliability bins for the 3 target conditions.
    """
    df = pd.read_csv(csv_path)
    model = load_prediction_model()

    # Locate ground-truth label columns
    label_columns = {
        "Cardiomegaly": find_column(df, ["Cardiomegaly", "cardiomegaly"]),
        "Pleural Effusion": find_column(df, ["Pleural Effusion", "pleural_effusion"]),
        "Atelectasis": find_column(df, ["Atelectasis", "atelectasis"]),
    }

    # Store raw true labels and model probabilities per condition
    y_true_map = {name: [] for name in CLASS_NAMES}
    y_prob_map = {name: [] for name in CLASS_NAMES}

    for _, row in df.iterrows():
        img_path = resolve_image_path(row, images_root)
        if img_path is None or not img_path.exists():
            continue  # Skip missing images safely

        image = Image.open(img_path)
        input_tensor = preprocess_lung_image(image)

        with torch.inference_mode():
            logits = model(input_tensor)
            probs = torch.sigmoid(logits)[0].cpu().tolist()

        for class_name, prob in zip(CLASS_NAMES, probs):
            label_col = label_columns[class_name]
            if label_col is None:
                continue
            y_true_map[class_name].append(int(row[label_col]))
            y_prob_map[class_name].append(float(prob))

    # Build reliability output per condition
    results = {"conditions": {}}
    for class_name in CLASS_NAMES:
        results["conditions"][class_name] = compute_reliability_bins(
            y_true=y_true_map[class_name],
            y_prob=y_prob_map[class_name],
        )

    return results


# =============================================================================
# SECTION 4: SAVE RESULTS FOR BACKEND / CLI EXECUTION
# =============================================================================
def save_results(results: dict, output_path: Path = OUTPUT_JSON_PATH):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Saved reliability results to: {output_path}")


if __name__ == "__main__":
    # Adjust these two paths to point to your held-out test CSV and lung-only images folder
    TEST_CSV = PROJECT_ROOT / "data" / "metadata" / "test_data.csv"
    IMAGES_ROOT = PROJECT_ROOT / "data" / "lung_only" / "images"

    if TEST_CSV.exists():
        output = evaluate_held_out_dataset(TEST_CSV, IMAGES_ROOT)
        save_results(output)
    else:
        print(f"Test CSV not found at {TEST_CSV}. Update TEST_CSV path in Section 4.")
