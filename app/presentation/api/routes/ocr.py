from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from app.application.services.ocr_service import (
    OCRProcessingError,
    OCRService,
    OCRValidationError,
)
from app.core.dependencies import get_ocr_service
from app.presentation.schemas.ocr import OCRErrorResponseSchema, OCRResponseSchema

router = APIRouter(prefix="/ocr", tags=["ocr"])


@router.post(
    "/extract",
    response_model=OCRResponseSchema | OCRErrorResponseSchema,
    summary="Extract OCR text from an image",
    description="Uploads a PNG or JPEG image and extracts text, formulas, and layout data.",
)
def extract_ocr(
    file: UploadFile = File(...),
    ocr_service: OCRService = Depends(get_ocr_service),
) -> JSONResponse:
    try:
        result = ocr_service.extract(file)
        return JSONResponse(status_code=status.HTTP_200_OK, content=result)
    except OCRValidationError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"success": False, "message": str(exc)},
        )
    except OCRProcessingError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "message": str(exc)},
        )
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "message": "Unexpected OCR extraction error."},
        )
