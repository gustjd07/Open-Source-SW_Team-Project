import unittest
import tempfile
from pathlib import Path
import cv2
import numpy as np
from analyzer import analyze, save_image, load_image, render_report

class AnalyzerTests(unittest.TestCase):
    def test_black(self):
        result = analyze(np.zeros((100,200,3), dtype=np.uint8))
        self.assertEqual(result['brightness'], 0)
        self.assertEqual(result['contrast'], 0)
        self.assertEqual(result['palette'], [{'hex':'#000000','share_pct':100.0}])
        self.assertEqual(result['aspect_ratio'], 2)
    def test_two_colors(self):
        img = np.zeros((100,100,3), np.uint8)
        img[:, :50] = (0,0,255)
        result = analyze(img)
        self.assertEqual({x['hex'] for x in result['palette']}, {'#000000','#FF0000'})
        self.assertAlmostEqual(sum(x['share_pct'] for x in result['palette']),100,places=1)
    def test_blur_reduces_sharpness(self):
        img = np.zeros((100,100,3), np.uint8)
        img[:,50:] = 255
        self.assertGreater(analyze(img)['sharpness'], analyze(cv2.GaussianBlur(img,(11,11),0))['sharpness'])
    def test_unicode_path_and_report(self):
        img = np.full((30,50,3), 255, np.uint8)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'테스트.png'
            save_image(p,img)
            self.assertTrue(np.array_equal(load_image(p), img))
            self.assertEqual(render_report(img,analyze(img)).shape, (660,1000,3))

if __name__ == '__main__': unittest.main()
