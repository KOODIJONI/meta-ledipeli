import os
import threading
import time
from base_game.base_game import BaseGame


class Animations(BaseGame):
    def __init__(self, socket_path=None, config=None, mqtt_client=None, mqtt_broker=None, state_prefix: str = "game", tracker=None):
        super().__init__(
            socket_path=socket_path,
            config=config,
            mqtt_client=mqtt_client,
            mqtt_broker=mqtt_broker,
            state_prefix=state_prefix,
            tracker=tracker
        )
        self._anim_lock = threading.Lock()
        self._pause_cooldown = 0.25
        self._last_pause_time = 0.0
        print(f"[AnimationsGame] Initialized matrix grid size: {self.rows} rows x {self.cols} cols")

        engine_cfg = self.config.get("engine", {}) if isinstance(self.config, dict) else {}
        path = engine_cfg.get("animation_path", "/usr/bin/game-engine/assets/screensaver_1.bin")
        print(f"[AnimationsGame] Loading background animation: {path}")
        self.anim_player.set_animation_path(path)
        self.init_animations()
        self.started=True

    def handle_input(self, hand_state):
        """No hand tracking needed for a pure animation player."""
        pass

    def update(self,dt: float):
        """No per-tick game logic needed."""
        pass

    def render(self):
        """Fetch the next video frame and stream it directly to the matrix."""
        if self.led_matrix is None or getattr(self, "anim_player", None) is None:
            return

        with self._anim_lock:
            frame_bytes = self.anim_player.get_next_frame()

        expected_len = self.rows * self.cols * 3
        if not frame_bytes or len(frame_bytes) < expected_len:
            return

        idx = 0
        for y in range(self.rows):
            for x in range(self.cols):
                r_val = frame_bytes[idx]
                g_val = frame_bytes[idx + 1]
                b_val = frame_bytes[idx + 2]
                self.set_led_pixel(x, y, g_val, r_val, b_val)
                idx += 3

    def _cleanup(self):
        with self._anim_lock:
            if getattr(self, "anim_player", None) is not None:
                self.anim_player.release()
        super()._cleanup()

    def pause(self):
        current_time = time.monotonic()
        if current_time - self._last_pause_time < self._pause_cooldown:
            return
        self._last_pause_time = current_time
        self.cycle_animation(-1)

    def start(self):
        current_time = time.monotonic()
        if current_time - self._last_pause_time < self._pause_cooldown:
            return
        self._last_pause_time = time.monotonic()
        self.cycle_animation(1)

    def init_animations(self):
        """Load `.bin` animation file paths from `self.animations` directory or list."""
        anim_source = getattr(self, "animations", None)
        if anim_source is None:
            engine_cfg = self.config.get("engine", {}) if isinstance(self.config, dict) else {}
            anim_source = engine_cfg.get("animations_dir", "/usr/bin/game-engine/assets")

        if isinstance(anim_source, str):
            if os.path.isdir(anim_source):
                self.animations = sorted(
                    os.path.join(anim_source, f)
                    for f in os.listdir(anim_source)
                    if f.endswith(".bin") and os.path.isfile(os.path.join(anim_source, f))
                )
            else:
                self.animations = []
        elif isinstance(anim_source, (list, tuple)):
            self.animations = [p for p in anim_source if isinstance(p, str) and p.endswith(".bin")]
        else:
            self.animations = []

        self.current_anim_index = 0
        if self.animations and getattr(self, "anim_player", None) is not None:
            with self._anim_lock:
                self.anim_player.set_animation_path(self.animations[self.current_anim_index])

    def cycle_animation(self, direction: int = 1):
        """Cycle to the next or previous animation in the list."""
        if direction not in (-1, 1):
            raise ValueError("Direction must be 1 (next) or -1 (previous).")
        if not getattr(self, "animations", None):
            self.init_animations()
        if not self.animations or getattr(self, "anim_player", None) is None:
            return

        with self._anim_lock:
            self.current_anim_index = (getattr(self, "current_anim_index", -1) + direction) % len(self.animations)
            next_path = self.animations[self.current_anim_index]
            print(f"[AnimationsGame] Switching animation to: {next_path}")
            self.anim_player.set_animation_path(next_path)
            
    def publish_game_state(self):
        """Publish the current game state to MQTT."""
        publish_game_data_dump = {
            "game": "animations",
            "gpio_controls": {
                "button_1": "previous game",
                "button_2": "next game",
                "button_3": "previous animation",
                "button_4": "next animation",
            },
        }
        self.publish_game_data_dump(publish_game_data_dump)