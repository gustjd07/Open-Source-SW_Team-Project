"""FaceShield: launch desktop GUI, or use --input and --output for CLI."""
import argparse
import sys
from pathlib import Path
from privacy import FaceDetector, read_image, save_image, protect_faces


def main():
    parser = argparse.ArgumentParser(description='FaceShield: automatic face masking')
    parser.add_argument('--input', type=Path, help='Input image')
    parser.add_argument('--output', type=Path, help='Output PNG or JPG')
    parser.add_argument('--strength', type=int, choices=range(1, 101), default=80,
                        metavar='1-100')
    parser.add_argument('--mode', choices=['pixelate', 'blur'], default='pixelate')
    args = parser.parse_args()
    if args.input is None and args.output is None:
        from gui import launch
        launch()
        return 0
    if args.input is None or args.output is None:
        parser.error('--input and --output must be used together')
    if args.input.resolve() == args.output.resolve():
        parser.error('Choose a different output path to preserve the original.')
    try:
        image = read_image(args.input)
        faces = FaceDetector().detect(image)
        if not faces:
            print('No faces detected. No file saved; check the input.', file=sys.stderr)
            return 2
        save_image(args.output, protect_faces(image, faces, args.strength, args.mode))
        print(f'Detected faces: {len(faces)} | Saved: {args.output}')
        return 0
    except (OSError, ValueError, RuntimeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
