import argparse
from pathlib import Path
import cv2
import numpy as np


def convert_video_to_raw_bin(input_path: Path, output_bin_path: Path, target_cols: int = 48, target_rows: int = 48):
    if not input_path.is_file():
        raise FileNotFoundError(f"Input video file does not exist: {input_path}")

    output_bin_path.parent.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {input_path}")

    count = 0
    with open(output_bin_path, "wb") as f:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            small = cv2.resize(frame, (target_cols, target_rows), interpolation=cv2.INTER_NEAREST)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
            grb = np.stack([g, r, b], axis=-1).astype(np.uint8)
            f.write(grb.tobytes())
            count += 1

    cap.release()
    print(f"Converted {count} frames: {input_path} -> {output_bin_path}")


def main():
    parser = argparse.ArgumentParser(description="Convert a single video file (.webm/.mp4) to a raw GRB .bin file.")
    parser.add_argument("input_file", type=Path, help="Path to the input video file (e.g. input.webm)")
    parser.add_argument("output_bin", type=Path, help="Path to the output .bin file (e.g. output.bin)")
    parser.add_argument("--cols", type=int, default=48, help="Target matrix columns (default: 48)")
    parser.add_argument("--rows", type=int, default=48, help="Target matrix rows (default: 48)")
    args = parser.parse_args()

    convert_video_to_raw_bin(args.input_file, args.output_bin, args.cols, args.rows)


if __name__ == "__main__":
    main()
