import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def convert_gif_to_raw_bin(
    input_path: Path,
    output_bin_path: Path,
    target_cols: int = 48,
    target_rows: int = 48,
    target_fps: float = 30.0,
):
    if not input_path.is_file():
        raise FileNotFoundError(f"Input GIF file does not exist: {input_path}")

    if target_cols <= 0 or target_rows <= 0:
        raise ValueError("Matrix dimensions must be greater than zero")
    if target_fps <= 0:
        raise ValueError("Target FPS must be greater than zero")

    output_bin_path.parent.mkdir(parents=True, exist_ok=True)

    gif = Image.open(input_path)
    if not getattr(gif, "is_animated", False):
        frame_count = 1
    else:
        frame_count = gif.n_frames

    count = 0
    accumulated_fraction = 0.0

    with open(output_bin_path, "wb") as f:
        for frame_index in range(frame_count):
            gif.seek(frame_index)

            frame = gif.convert("RGBA")
            alpha = frame.getchannel("A")
            background = Image.new("RGBA", frame.size, (0, 0, 0, 255))
            background.alpha_composite(frame)

            resized = background.convert("RGB").resize(
                (target_cols, target_rows),
                resample=Image.Resampling.NEAREST,
            )
            rgb = np.asarray(resized, dtype=np.uint8)
            grb = np.stack((rgb[:, :, 1], rgb[:, :, 0], rgb[:, :, 2]), axis=-1)

            duration_ms = float(gif.info.get("duration", 1000.0 / target_fps))
            if duration_ms <= 0:
                duration_ms = 1000.0 / target_fps

            accumulated_fraction += duration_ms * target_fps / 1000.0
            repeat_count = int(accumulated_fraction)
            accumulated_fraction -= repeat_count

            if repeat_count < 1:
                repeat_count = 1

            frame_bytes = grb.tobytes()
            for _ in range(repeat_count):
                f.write(frame_bytes)
                count += 1

    gif.close()
    print(f"Converted {frame_count} GIF frames into {count} raw frames: {input_path} -> {output_bin_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert an animated GIF to a raw GRB .bin file."
    )
    parser.add_argument("input_file", type=Path, help="Path to the input GIF")
    parser.add_argument("output_bin", type=Path, help="Path to the output .bin file")
    parser.add_argument("--cols", type=int, default=48, help="Target matrix columns (default: 48)")
    parser.add_argument("--rows", type=int, default=48, help="Target matrix rows (default: 48)")
    parser.add_argument("--fps", type=float, default=30.0, help="Output frames per second (default: 30)")
    args = parser.parse_args()

    convert_gif_to_raw_bin(
        args.input_file,
        args.output_bin,
        args.cols,
        args.rows,
        args.fps,
    )


if __name__ == "__main__":
    main()
