"""Image I/O, face detection and privacy filters."""
from pathlib import Path
import cv2
import numpy as np


def read_image(path):
    """Decode images even when their paths contain Korean characters."""
    data = np.fromfile(str(path), dtype=np.uint8)
    if data.size == 0:
        raise ValueError('Empty image file.')
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Cannot decode image.')
    return image


def save_image(path, image):
    ext = Path(path).suffix.lower()
    if ext not in ('.png', '.jpg', '.jpeg'):
        raise ValueError('Use PNG or JPG output.')
    ok, data = cv2.imencode(ext, image)
    if not ok:
        raise ValueError('Cannot encode image.')
    data.tofile(str(path))


class FaceDetector:
    def __init__(self):
        self.cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        if self.cascade.empty():
            raise RuntimeError('Face detector could not be loaded.')

    def detect(self, image):
        # Reduce the longest side for faster detection, then map boxes back.
        h, w = image.shape[:2]
        scale = min(1.0, 1200 / max(h, w))
        small = cv2.resize(image, (max(1, round(w*scale)), max(1, round(h*scale)))) if scale < 1 else image
        gray = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
        faces = self.cascade.detectMultiScale(gray, scaleFactor=1.1,
                                              minNeighbors=5, minSize=(30, 30))
        sx, sy = w / small.shape[1], h / small.shape[0]
        return [(round(x*sx), round(y*sy), round(bw*sx), round(bh*sy))
                for x, y, bw, bh in faces]


def protect_faces(image, faces, strength=80, mode='pixelate'):
    """Return a filtered copy; strength 1–100, higher means stronger masking."""
    if not 1 <= strength <= 100 or mode not in ('pixelate', 'blur'):
        raise ValueError('Invalid strength or mode.')
    result = image.copy()
    height, width = image.shape[:2]
    for x, y, w, h in faces:
        if w <= 0 or h <= 0:
            continue
        px, py = round(w * .15), round(h * .15)
        x1, y1 = max(0, x-px), max(0, y-py)
        x2, y2 = min(width, x+w+px), min(height, y+h+py)
        if x2 <= x1 or y2 <= y1:
            continue
        roi = result[y1:y2, x1:x2]
        rw, rh = x2-x1, y2-y1
        if mode == 'pixelate':
            cells = max(2, round(32 - 30 * strength / 100))
            factor = min(1, cells / max(rw, rh))
            tiny = cv2.resize(roi, (max(1, round(rw*factor)), max(1, round(rh*factor))),
                              interpolation=cv2.INTER_AREA)
            result[y1:y2, x1:x2] = cv2.resize(tiny, (rw, rh), interpolation=cv2.INTER_NEAREST)
        else:
            k = max(3, int(min(rw, rh) * (.08 + .9*strength/100)) | 1)
            result[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (k, k), 0)
    return result
