import os
import time

class RawBinAnimationPlayer:
    def __init__(self, bin_path, cols, rows):
        self.cols = cols
        self.rows = rows
        self.frame_size = cols * rows * 3
        self.frames = []
        self.brightness = 1.0
        self._brightness_from = 1.0
        self._brightness_to = 1.0
        self._brightness_started_at = 0.0
        self._brightness_duration = 0.0

        # Ensure absolute path resolution
        if not os.path.isabs(bin_path):
            base_dir = os.path.dirname(os.path.abspath(__file__))
            bin_path = os.path.abspath(os.path.join(base_dir, "..", bin_path))

        print(f"[RawBinPlayer] Loading binary animation: {bin_path}")
        
        with open(bin_path, "rb") as f:
            while chunk := f.read(self.frame_size):
                if len(chunk) == self.frame_size:
                    self.frames.append(chunk)

        self.total_frames = len(self.frames)
        self.current_idx = 0
        if self.total_frames == 0:
            raise RuntimeError(f"Animation binary file is empty or invalid: {bin_path}")

    @staticmethod
    def ease_in_out(value: float) -> float:
        """Map 0..1 to a smooth eased 0..1 value."""
        value = max(0.0, min(1.0, float(value)))
        if value < 0.5:
            return 2.0 * value * value
        return 1.0 - ((-2.0 * value + 2.0) ** 2) / 2.0

    def set_brightness(self, brightness: float):
        """Set animation brightness immediately (0.0 to 1.0)."""
        self.brightness = max(0.0, min(1.0, float(brightness)))
        self._brightness_from = self.brightness
        self._brightness_to = self.brightness
        self._brightness_duration = 0.0

    def toggle_brightness(self, duration: float = 1.0, low: float = 0.0, high: float = 1.0):
        """Toggle between low and high brightness using ease-in-out."""
        low = max(0.0, min(1.0, float(low)))
        high = max(0.0, min(1.0, float(high)))
        midpoint = (low + high) / 2.0
        target = low if self.brightness >= midpoint else high

        self._brightness_from = self.brightness
        self._brightness_to = target
        self._brightness_started_at = time.monotonic()
        self._brightness_duration = max(0.0, float(duration))

        if self._brightness_duration == 0.0:
            self.set_brightness(target)

    def update_brightness(self):
        """Advance an active brightness transition; safe to call every frame."""
        if self._brightness_duration <= 0.0:
            return

        elapsed = time.monotonic() - self._brightness_started_at
        progress = min(1.0, elapsed / self._brightness_duration)
        eased = self.ease_in_out(progress)
        self.brightness = self._brightness_from + (self._brightness_to - self._brightness_from) * eased

        if progress >= 1.0:
            self.brightness = self._brightness_to
            self._brightness_duration = 0.0

    def get_next_frame(self):
        if self.total_frames == 0:
            return None
        self.update_brightness()
        frame = self.frames[self.current_idx]
        self.current_idx = (self.current_idx + 1) % self.total_frames

        if self.brightness >= 1.0:
            return frame

        level = int(round(self.brightness * 255.0))
        return bytes(channel * level // 255 for channel in frame)

    def release(self):
        self.frames.clear()

    def set_animation_path(self, bin_path: str):
        self.__init__(bin_path, self.cols, self.rows)
        return True
