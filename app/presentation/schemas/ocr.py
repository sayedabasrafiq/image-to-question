from typing import Any

from pydantic import BaseModel


class OCRResponseSchema(BaseModel):
    success: bool
    filename: str
    plain_text: str
    latex_text: str
    html_text: str
    raw_result: Any
    message: str


class OCRErrorResponseSchema(BaseModel):
    success: bool
    message: str
