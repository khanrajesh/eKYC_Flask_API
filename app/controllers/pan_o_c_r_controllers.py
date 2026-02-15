from ultralytics import YOLO

from app.models.panOCR import PANOCRModel
from app.utils import Path


class PANOCRController:
    def __init__(self):
        model_path = Path.resolve_model_path()
        self.object_detector = YOLO(model_path)
        self.model = PANOCRModel(self.object_detector)

    def process_image(self, image):
        # ultralytics.checks()
        try:
            return self.model.extract_text(image)
        except Exception as e:
            error_text = str(e)
            if "tesseract" in error_text.lower():
                return {
                    "status": -1,
                    "message": "OCR engine is not configured.",
                    "code": "OCR",
                    "devMsg": error_text,
                }, 503
            return {"status": -1, "message": "Please recapture ", "code": "MB", "devMsg": error_text}, 400
