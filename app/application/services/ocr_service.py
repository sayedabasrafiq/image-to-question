from __future__ import annotations

import html
import os
import tempfile
from pathlib import Path
from typing import Any

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError


class OCRValidationError(Exception):
    """Raised when the uploaded file is not a supported image."""


class OCRProcessingError(Exception):
    """Raised when PaddleOCR cannot process the uploaded image."""


class OCRService:
    allowed_extensions = {".png", ".jpg", ".jpeg"}
    allowed_content_types = {"image/png", "image/jpeg"}

    def __init__(self) -> None:
        self._pipeline: Any | None = None

    def extract(self, file: UploadFile) -> dict[str, Any]:
        suffix = self._validate_file_metadata(file)
        temp_path: str | None = None

        try:
            image_bytes = file.file.read()
            if not image_bytes:
                raise OCRValidationError("Uploaded file is empty.")

            self._validate_image_bytes(image_bytes)
            temp_path = self._save_temp_file(image_bytes, suffix)

            raw_results = self._run_paddleocr(temp_path)
            sanitized_raw = self._make_json_safe(raw_results)
            plain_text = self._extract_plain_text(sanitized_raw)
            latex_text = self._extract_latex_text(sanitized_raw)

            return {
                "success": True,
                "filename": file.filename or "uploaded-image",
                "plain_text": plain_text,
                "latex_text": latex_text,
                "html_text": self._build_html_text(plain_text, latex_text),
                "raw_result": sanitized_raw,
                "message": "OCR extraction completed successfully",
            }
        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

    def _validate_file_metadata(self, file: UploadFile) -> str:
        filename = file.filename or ""
        suffix = Path(filename).suffix.lower()

        if suffix not in self.allowed_extensions:
            raise OCRValidationError("Only PNG, JPG, and JPEG image files are allowed.")

        if file.content_type not in self.allowed_content_types:
            raise OCRValidationError("Uploaded file must be a PNG or JPEG image.")

        return suffix

    def _validate_image_bytes(self, image_bytes: bytes) -> None:
        try:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                temp_file.write(image_bytes)
                validation_path = temp_file.name

            try:
                with Image.open(validation_path) as image:
                    image.verify()
            finally:
                os.remove(validation_path)
        except (UnidentifiedImageError, OSError) as exc:
            raise OCRValidationError("Uploaded file is not a valid image.") from exc

    def _save_temp_file(self, image_bytes: bytes, suffix: str) -> str:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(image_bytes)
            return temp_file.name

    def _run_paddleocr(self, image_path: str) -> list[Any]:
        try:
            pipeline = self._get_pipeline()
            return list(pipeline.predict(image_path))
        except OCRProcessingError:
            raise
        except Exception as exc:
            raise OCRProcessingError(f"OCR processing failed: {exc}") from exc

    def _get_pipeline(self) -> Any:
        if self._pipeline is None:
            try:
                from paddleocr import PPStructureV3
            except ImportError as exc:
                raise OCRProcessingError(
                    "PaddleOCR is not installed. Install paddlepaddle and paddleocr first."
                ) from exc

            self._pipeline = PPStructureV3()

        return self._pipeline

    def _make_json_safe(self, value: Any) -> Any:
        if hasattr(value, "json") and isinstance(value.json, dict):
            return self._make_json_safe(value.json)

        if hasattr(value, "res") and isinstance(value.res, dict):
            return self._make_json_safe(value.res)

        if isinstance(value, dict):
            return {str(key): self._make_json_safe(item) for key, item in value.items()}

        if isinstance(value, (list, tuple, set)):
            return [self._make_json_safe(item) for item in value]

        if hasattr(value, "tolist"):
            return self._make_json_safe(value.tolist())

        if hasattr(value, "item"):
            try:
                return value.item()
            except (ValueError, TypeError):
                pass

        if isinstance(value, (str, int, float, bool)) or value is None:
            return value

        return str(value)

    def _extract_plain_text(self, raw_result: Any) -> str:
        texts: list[str] = []
        self._collect_values_by_key(raw_result, {"rec_texts"}, texts)
        self._collect_values_by_key(raw_result, {"text", "block_content"}, texts)
        return "\n".join(dict.fromkeys(text.strip() for text in texts if text.strip()))

    def _extract_latex_text(self, raw_result: Any) -> str:
        formulas: list[str] = []
        self._collect_values_by_key(raw_result, {"rec_formula", "latex", "latex_text"}, formulas)
        return "\n".join(dict.fromkeys(formula.strip() for formula in formulas if formula.strip()))

    def _collect_values_by_key(
        self,
        value: Any,
        target_keys: set[str],
        results: list[str],
    ) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key in target_keys:
                    self._append_text_values(item, results)
                else:
                    self._collect_values_by_key(item, target_keys, results)
            return

        if isinstance(value, list):
            for item in value:
                self._collect_values_by_key(item, target_keys, results)

    def _append_text_values(self, value: Any, results: list[str]) -> None:
        if isinstance(value, str):
            results.append(value)
            return

        if isinstance(value, list):
            for item in value:
                self._append_text_values(item, results)

    def _build_html_text(self, plain_text: str, latex_text: str) -> str:
        html_parts: list[str] = []

        if plain_text:
            escaped_plain_text = html.escape(plain_text).replace("\n", "<br>")
            html_parts.append(f"<p>{escaped_plain_text}</p>")

        for formula in latex_text.splitlines():
            if formula.strip():
                html_parts.append(f"<div>\\[{html.escape(formula.strip())}\\]</div>")

        return "\n".join(html_parts)
