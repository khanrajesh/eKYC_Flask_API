import base64

import cv2

from app.models import AadhaarMaskingModel
from app.utils import URL_Type, UrlType, base64_to_img, url_to_img


class AadhaarMaskingController:

    def __init__(self):
        self.model = AadhaarMaskingModel()

    def get_aadhaar_masking(self, image):
        """
        This method is used to get the aadhaar masking result
        :param image: image base64 encoded
        :return:
        """
        url_type = URL_Type.check(image)
        if url_type == UrlType.URL:
            img = url_to_img(image)

        elif url_type == UrlType.BASE64:
            img = base64_to_img(image)

        elif url_type == UrlType.NUMPY:
            img = image

        else:
            return {
                "status": -1,
                "message": "Invalid Input it accepts URLs,Base64 Only",
                "code": "INA"
            }

        try:
            masked_image = self.model.imgprocess(img)

            # cv2.imwrite("imshow.jpg", masked_image)
            # with open("imshow.jpg", "rb") as img_file:
            #     my_string = base64.b64encode(img_file.read())

            _, im_arr = cv2.imencode(
                ".jpg",
                masked_image)  # im_arr: image in Numpy one-dim array format.
            # im_bytes = im_arr.tobytes()
            my_string = base64.b64encode(im_arr)

            # my_string = base64.encodebytes(masked_image)

            return {
                "status": 0,
                "message": "Image Masked Successfully",
                "image": str(my_string)[2:-1],
            }
        except Exception as e:
            error_text = str(e)
            if "aadhaar number" in error_text.lower():
                return {
                    "status": -1,
                    "message": "Aadhaar number not detected in image.",
                    "image": "",
                    "devMsg": error_text,
                    "code": "ANF",
                }, 422
            return {
                "status": -1,
                "message": "Sorry!, unable to process image.Please recapture and try again",
                "image": "",
                "devMsg": error_text,
                "code": "MB"
            }, 400
