import random

from deepface import DeepFace
import numpy as np

from app.utils import URL_Type
from app.utils import UrlType
from app.utils import base64_to_img
from app.utils import url_to_img


class FaceMatchingModel:
    def __init__(self):
        self.models = [
            "VGG-Face",
            "Facenet",
            "Facenet512",
            "OpenFace",
            "DeepFace",
            "DeepID",
            "ArcFace",
            "Dlib",
            "SFace",
        ]
        self.metrics = ["cosine", "euclidean", "euclidean_l2"]
        self.backends = [
            'opencv',
            'ssd',
            'dlib',
            'mtcnn',
            'retinaface',
            'mediapipe',
            'yolov8',
            'yunet',
            'fastmtcnn',
        ]
        self.available_models = []
        self.preferred_models = [
            "ArcFace",
            "Facenet512",
            "VGG-Face",
            "OpenFace",
            "DeepID",
            "SFace",
            "Facenet",
            "DeepFace",
            "Dlib",
        ]
        self.default_metric = "cosine"
        self.default_backend = "opencv"
        self.is_setup_done = False

    def setup(self):
        self.available_models = []
        for model in self.models:
            try:
                print("Building Model: " + model)
                DeepFace.build_model(model)
                self.available_models.append(model)
            except Exception:
                print("Error occured while building Model: " + model)
        self.is_setup_done = True

    def _pick_model(self, requested_model=None):
        if requested_model:
            return requested_model

        for model in self.preferred_models:
            if model in self.available_models:
                return model

        if self.available_models:
            return self.available_models[0]

        return random.choice(self.models)

    @staticmethod
    def _normalize_image(image, image_type):
        if image_type is UrlType.URL:
            image = url_to_img(image)
        elif image_type is UrlType.BASE64:
            image = base64_to_img(image)

        if isinstance(image, np.ndarray):
            if image.ndim == 2:
                image = np.stack([image] * 3, axis=-1)
            elif image.ndim == 3 and image.shape[2] == 4:
                # DeepFace fails with alpha channel images (RGBA).
                image = image[:, :, :3]

        return image

    def verify(
            self, image1, image2, models=None, metrics=None, backends=None, enforce=False
    ):
        input_type1 = URL_Type.check(image1)
        input_type2 = URL_Type.check(image2)

        if input_type1 is UrlType.NONE or input_type2 is UrlType.NONE:
            return {
                "status": -1,
                "error": "Invalid input: Inputs should be either Base64 or Url or Numpy Array",
            }, 400
        elif input_type1 != input_type2:
            return {
                "status": -1,
                "error": "Both inputs should be either Base64 or Url or Numpy Array",
            }, 400

        if not self.is_setup_done:
            self.setup()

        if not self.available_models:
            return {
                "status": -3,
                "error": "No supported face models are available in current runtime.",
                "verified": False,
            }, 503

        try:
            normalized_image1 = self._normalize_image(image1, input_type1)
            normalized_image2 = self._normalize_image(image2, input_type2)
        except Exception as e:
            return {
                "status": -1,
                "error": "Unable to parse image input. Provide a valid image URL or base64 payload.",
                "devMsg": str(e),
                "verified": False,
            }, 400

        selected_models = self._pick_model(models)
        selected_metrics = metrics or self.default_metric
        selected_backends = backends or self.default_backend

        try:
            result = DeepFace.verify(
                normalized_image1,
                normalized_image2,
                model_name=selected_models,
                distance_metric=selected_metrics,
                detector_backend=selected_backends,
                enforce_detection=enforce,
            )
        except Exception as e:
            error_text = str(e)
            status_code = 400
            if "face could not be detected" in error_text.lower():
                status_code = 422
            return {
                "status": -2,
                "error": error_text,
                "model": selected_models,
                "similarity_metric": selected_metrics,
                "detector_backend": selected_backends,
                "enforce_detection": enforce,
                "verified": False,
            }, status_code

        return result
