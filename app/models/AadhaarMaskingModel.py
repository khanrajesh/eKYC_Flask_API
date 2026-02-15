import re

import cv2
import numpy as np
import pytesseract
from pytesseract import Output


class AadhaarMaskingModel:

    def __init__(self):
        self.aadhaar_pattern = re.compile(r'\b\d{4}\s?\d{4}\s?\d{4}\b')

    def _extract_aadhaar_number(self, text):
        match = self.aadhaar_pattern.search(text or "")
        if not match:
            return ""

        digits = re.sub(r"\D", "", match.group())
        if len(digits) != 12:
            return ""
        return f"{digits[:4]} {digits[4:8]} {digits[8:]}"

    def imgprocess(self, img):

        # basic operation on image.
        # this is used check wether the image contains aadhaar number
        # if ssadhar number is not found it will raise an exception
        text = pytesseract.image_to_string(img)
        aadhaar_number = self._extract_aadhaar_number(text)

        if aadhaar_number == "":
            image = img
            kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
            img = cv2.filter2D(src=image, ddepth=-1, kernel=kernel)
            text = pytesseract.image_to_string(img)
            aadhaar_number = self._extract_aadhaar_number(text)

        if aadhaar_number == "":
            raise ValueError("Aadhaar number not detected in image")

        # From here it masking process starts.
        # This function returns data such as coordinates of text
        d = pytesseract.image_to_data(img, output_type=Output.DICT)

        # aadhaar number with two indices ar split into two group
        anum = aadhaar_number.split()
        img = np.array(img)
        _img = img.copy()
        masked_tokens = 0

        for i in range(len(d['text'])):
            token = re.sub(r"\D", "", d['text'][i] or "")
            if token == anum[0] or token == anum[1]:
                x, y, w, h = d['left'][i], d['top'][i], d['width'][i], d['height'][i]
                # mask first 8 digits
                _img = cv2.rectangle(_img, (x, y), (x + w, y + h), (1, 1, 1), -1)
                masked_tokens += 1

        if masked_tokens == 0:
            raise ValueError("Aadhaar number detected but masking coordinates were not found")

        return _img
