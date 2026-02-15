from app.models.AadhaarBackOCRModel import AadhaarBackOCRModel


class AadhaarBackOCRController:

    def __init__(self):
        self.model = AadhaarBackOCRModel()

    def process_image(self, image):
        try:
            return self.model.extract_image(image)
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
