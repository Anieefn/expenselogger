import cv2
import numpy as np
from PIL import Image
import pytesseract
def extract_text_from_image(img_file):
    # Convert uploaded image to OpenCV format
    image = Image.open(img_file).convert('RGB')
    open_cv_image = np.array(image)
    open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_RGB2BGR)

    # Preprocessing: grayscale, blur, threshold
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    thresh = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2
    )

    # Optional: dilate to strengthen text
    kernel = np.ones((2, 2), np.uint8)
    processed = cv2.dilate(thresh, kernel, iterations=1)

    # Convert back to PIL for Tesseract
    pil_img = Image.fromarray(processed)
    text = pytesseract.image_to_string(pil_img)

    return text