import tempfile
import unittest
from pathlib import Path
import numpy as np
from privacy import FaceDetector, read_image, save_image, protect_faces


class PrivacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = read_image(Path(__file__).resolve().parents[1] / 'assets/sample.png')
        cls.detector = FaceDetector()

    def test_detect_sample(self):
        self.assertEqual(len(self.detector.detect(self.sample)), 1)

    def test_no_face(self):
        blank = np.zeros((200, 200, 3), dtype=np.uint8)
        self.assertEqual(self.detector.detect(blank), [])
        np.testing.assert_array_equal(protect_faces(blank, []), blank)

    def test_filters_preserve_original_and_background(self):
        image = self.sample.copy()
        for mode in ('pixelate', 'blur'):
            output = protect_faces(image, [(100, 100, 80, 80)], 80, mode)
            self.assertEqual(output.shape, image.shape)
            self.assertFalse(np.array_equal(output[100:180, 100:180], image[100:180, 100:180]))
            np.testing.assert_array_equal(output[:80], image[:80])
            np.testing.assert_array_equal(image, self.sample)

    def test_unicode_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '테스트.png'
            save_image(path, self.sample)
            np.testing.assert_array_equal(read_image(path), self.sample)

    def test_clipped_box(self):
        output = protect_faces(self.sample, [(-10, -10, 30, 30), (900, 900, 20, 20)])
        self.assertEqual(output.shape, self.sample.shape)

    def test_invalid_strength(self):
        with self.assertRaises(ValueError):
            protect_faces(self.sample, [], 101)


if __name__ == '__main__':
    unittest.main()
