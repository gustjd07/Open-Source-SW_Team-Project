"""Image quality metrics and a dominant-color palette using OpenCV."""
from pathlib import Path
import cv2
import numpy as np


def load_image(path):
    """Support Windows paths containing Korean characters."""
    image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Cannot decode this image.')
    return image


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, data = cv2.imencode(path.suffix or '.png', image)
    if not ok:
        raise ValueError('Cannot encode output image.')
    data.tofile(str(path))


def fit_image(image, width, height):
    h, w = image.shape[:2]
    scale = min(width / w, height / h, 1.0)
    return cv2.resize(image, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA)


def analyze(image, colors=5):
    if image is None or image.ndim != 3 or image.shape[2] != 3 or image.size == 0:
        raise ValueError('Expected a non-empty BGR image.')
    if not 1 <= colors <= 10:
        raise ValueError('Choose 1 to 10 colors.')
    h, w = image.shape[:2]
    # Standardize analysis size to reduce resolution-dependent sharpness variation.
    sample = fit_image(image, 640, 640)
    gray = cv2.cvtColor(sample, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(sample, cv2.COLOR_BGR2HSV)
    pixels = sample.reshape(-1, 3)
    rng = np.random.default_rng(42)
    if len(pixels) > 20000:
        pixels = pixels[rng.choice(len(pixels), 20000, replace=False)]
    k = min(colors, len(np.unique(pixels, axis=0)))
    cv2.setRNGSeed(42)
    _, labels, centers = cv2.kmeans(pixels.astype(np.float32), k, None,
        (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 35, 0.2), 3, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.ravel(), minlength=k)
    palette = []
    for i in np.argsort(-counts):
        b, g, r = np.clip(np.rint(centers[i]), 0, 255).astype(int)
        palette.append({'hex': f'#{r:02X}{g:02X}{b:02X}', 'share_pct': round(100 * int(counts[i]) / len(pixels), 2)})
    return {'width': w, 'height': h, 'aspect_ratio': round(w / h, 3),
            'brightness': round(float(gray.mean()) / 255 * 100, 2),
            'contrast': round(float(gray.std()) / 127.5 * 100, 2),
            'saturation': round(float(hsv[:, :, 1].mean()) / 255 * 100, 2),
            'sharpness': round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 2),
            'palette': palette}


def render_report(image, result):
    """Create an English-labeled PNG report (no external fonts needed)."""
    canvas = np.full((660, 1000, 3), (27, 27, 27), np.uint8)
    font = cv2.FONT_HERSHEY_SIMPLEX
    def put(s, x, y, scale=.6, color=(230, 230, 230), thickness=1):
        cv2.putText(canvas, str(s), (x, y), font, scale, color, thickness, cv2.LINE_AA)
    put('THUMBNAIL ANALYZER', 30, 48, .95, thickness=2)
    put('OpenCV image metrics and dominant colors', 32, 78, .55, (165, 165, 165))
    preview = fit_image(image, 600, 370)
    ph, pw = preview.shape[:2]
    x, y = 30 + (600-pw)//2, 100 + (370-ph)//2
    canvas[y:y+ph, x:x+pw] = preview
    put('IMAGE METRICS', 660, 120, .65, thickness=2)
    metrics = [('Dimensions', f"{result['width']} x {result['height']}"), ('Aspect ratio', str(result['aspect_ratio'])),
               ('Brightness', f"{result['brightness']:.1f} / 100"), ('Contrast', f"{result['contrast']:.1f} / 100"),
               ('Saturation', f"{result['saturation']:.1f} / 100"), ('Sharpness (variance)', f"{result['sharpness']:.1f}")]
    for i, (label, value) in enumerate(metrics):
        yy = 155 + i * 49
        put(label, 660, yy, .45, (165, 165, 165))
        put(value, 660, yy+23, .65)
    put('DOMINANT COLORS', 30, 505, .65, thickness=2)
    n = len(result['palette'])
    for i, c in enumerate(result['palette']):
        x0 = 30 + i * 940 // n
        x1 = 30 + (i+1)*940//n - 5
        rgb = tuple(int(c['hex'][j:j+2], 16) for j in (1,3,5))
        cv2.rectangle(canvas, (x0, 523), (x1, 583), rgb[::-1], -1)
        put(c['hex'], x0, 605, .42)
        put(f"{c['share_pct']:.1f}%", x0, 628, .42, (165,165,165))
    return canvas
