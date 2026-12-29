
import base64
import io
import shutil
import uuid

from datetime import datetime
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)

from PIL import Image, UnidentifiedImageError

from sqlalchemy.orm import Session

from app.core.dependencies import require_radiologist
from app.database.session import get_db

from app.models.user import User
from app.models.case import Case
from app.models.case_image import CaseImage
from app.models.prediction import Prediction
from app.models.uncertainty_result import UncertaintyResult

from app.services.uncertainty_service import build_uncertainty_summary

from ml.inference.analysis_service import analyze_xray


router = APIRouter(
    prefix="/api/analysis",
    tags=["X-ray Analysis"],
)


MAX_FILE_SIZE = 20 * 1024 * 1024

PROJECT_ROOT = Path(__file__).resolve().parents[2]

STORAGE_DIR = PROJECT_ROOT / "storage" / "cases"

MODEL_VERSION = "DenseNet121-LungOnly-v1"


@router.post("/predict")
async def predict_xray(
    file: UploadFile = File(...),
    current_user: User = Depends(require_radiologist),
    db: Session = Depends(get_db),
):
    """
    Analyze an uploaded chest X-ray.

    Saves successful analysis to existing database tables:
    - cases
    - case_images
    - predictions

    No database schema changes are performed.
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file selected.",
        )

    if file.content_type not in {
        "image/png",
        "image/jpeg",
        "image/jpg",
    }:
        raise HTTPException(
            status_code=415,
            detail="Only PNG and JPEG images are supported.",
        )

    case_directory = None

    try:
        # ------------------------------------------
        # Step 1: Read uploaded image
        # ------------------------------------------

        image_bytes = await file.read(
            MAX_FILE_SIZE + 1
        )

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image exceeds the 20 MB size limit.",
            )

        try:
            image = Image.open(
                io.BytesIO(image_bytes)
            )

            image.verify()

            image = Image.open(
                io.BytesIO(image_bytes)
            ).convert("RGB")

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid or unsupported image file.",
            )

        # ------------------------------------------
        # Step 2: Run existing ML pipeline
        # ------------------------------------------

        result = analyze_xray(image)

        probabilities = result["predictions"]["probabilities"]

        # Convert percentage values (0-100)
        # into database values (0-1).

        cardiomegaly_probability = (
            float(probabilities["Cardiomegaly"]) / 100
        )

        pleural_effusion_probability = (
            float(probabilities["Pleural Effusion"]) / 100
        )

        atelectasis_probability = (
            float(probabilities["Atelectasis"]) / 100
        )

        # US-16: turn the raw MC Dropout numbers into
        # a score, a level and the "estimate only" note.

        uncertainty = build_uncertainty_summary(
            result["uncertainty"]
        )

        # ------------------------------------------
        # Step 3: Generate case identifier
        # ------------------------------------------

        case_uuid = uuid.uuid4()

        report_number = (
            f"CASE-{datetime.now().strftime('%Y%m%d')}-"
            f"{case_uuid.hex[:8].upper()}"
        )

        case_directory = (
            STORAGE_DIR / str(case_uuid)
        )

        case_directory.mkdir(
            parents=True,
            exist_ok=False,
        )

        # ------------------------------------------
        # Step 4: Save original X-ray
        # ------------------------------------------

        original_image_path = (
            case_directory / "original.png"
        )

        image.save(
            original_image_path,
            format="PNG",
        )

        # ------------------------------------------
        # Step 5: Save Grad-CAM image
        # ------------------------------------------

        gradcam_bytes = base64.b64decode(
            result["gradcam"]["image_base64"],
            validate=True,
        )

        gradcam_image_path = (
            case_directory / "gradcam.png"
        )

        with open(gradcam_image_path, "wb") as image_file:
            image_file.write(gradcam_bytes)

        # Store relative paths in the database.

        original_relative_path = (
            original_image_path.relative_to(
                PROJECT_ROOT
            ).as_posix()
        )

        gradcam_relative_path = (
            gradcam_image_path.relative_to(
                PROJECT_ROOT
            ).as_posix()
        )

        # ------------------------------------------
        # Step 6: Create Case record
        # ------------------------------------------

        case = Case(
            case_id=case_uuid,
            report_number=report_number,
            user_id=current_user.user_id,
            status="COMPLETED",
            completed_at=datetime.now(),
        )

        db.add(case)

        # Generate database defaults and make
        # the parent case available for child records.

        db.flush()

        # ------------------------------------------
        # Step 7: Save original image record
        # ------------------------------------------

        original_image_record = CaseImage(
            case_id=case_uuid,
            image_type="ORIGINAL",
            target_condition=None,
            file_path=original_relative_path,
        )

        # ------------------------------------------
        # Step 8: Save Grad-CAM image record
        # ------------------------------------------

        gradcam_image_record = CaseImage(
            case_id=case_uuid,
            image_type="GRAD_CAM",
            target_condition=result["gradcam"]["condition"],
            file_path=gradcam_relative_path,
        )

        db.add(original_image_record)
        db.add(gradcam_image_record)

        # ------------------------------------------
        # Step 9: Save prediction record
        # ------------------------------------------

        prediction = Prediction(
            case_id=case_uuid,

            cardiomegaly_probability=(
                cardiomegaly_probability
            ),

            pleural_effusion_probability=(
                pleural_effusion_probability
            ),

            atelectasis_probability=(
                atelectasis_probability
            ),

            model_version=MODEL_VERSION,
        )

        db.add(prediction)

        # ------------------------------------------
        # Step 9b: Save uncertainty record (US-16)
        # ------------------------------------------

        uncertainty_record = UncertaintyResult(
            case_id=case_uuid,
            uncertainty_score=uncertainty["score"],
            uncertainty_level=uncertainty["level"],
        )

        db.add(uncertainty_record)

        # ------------------------------------------
        # Step 10: Commit all database records
        # ------------------------------------------

        db.commit()

        # ------------------------------------------
        # Step 11: Return existing API response
        # ------------------------------------------

        return {
            "success": True,
            "message": "X-ray analysis completed successfully.",

            "case_id": str(case_uuid),

            "report_number": report_number,

            "filename": file.filename,

            "predictions": result["predictions"],

            "uncertainty": uncertainty,

            "gradcam": result["gradcam"],

            "segmentation": result["segmentation"],
        }

    except HTTPException:
        raise

    except Exception as e:

        db.rollback()

        # Remove files if database saving failed.
        if case_directory is not None:
            shutil.rmtree(
                case_directory,
                ignore_errors=True,
            )

        print(f"X-ray analysis error: {e}")

        raise HTTPException(
            status_code=500,
            detail="X-ray analysis failed. Please try again.",
        )

    finally:
        await file.close()
