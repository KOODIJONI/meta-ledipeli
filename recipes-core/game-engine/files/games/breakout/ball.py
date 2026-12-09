from collections import deque

class Ball():
    def __init__(self, startpos):
<<<<<<< Updated upstream
        self.x = startpos[0]
        self.y = startpos[1]
        self.r = 255
        self.g = 0
        self.b = 0
=======
        self.x = float(startpos[0])
        self.y = float(startpos[1])
        self.color = (0,255,0)
        self.trail_color = (255, 255, 255)
>>>>>>> Stashed changes
        self.dx = 0
        self.dy = 0
        self.speed = 25  # 15 = slow, 25 = medium, 35 = fast
        self.is_launched = False
        self.trail = deque(maxlen=10)

    def follow_player(self, player):
        self.x = float(player.x + (player.length // 2))
        self.y = float(player.y - 1)
        self.trail.clear()

    def launch(self):
        if not self.is_launched:
            self.dx = 0.0
            self.dy = -1.0
            self.is_launched = True

    def move(self, dt):
        prev_pos = (round(self.x), round(self.y))
        self.x += self.dx * self.speed * dt
        self.y += self.dy * self.speed * dt
        current_pos = (round(self.x), round(self.y))

        if current_pos != prev_pos:
            self.trail.append(prev_pos)

    def get_bounds(self):
        ix, iy = round(self.x), round(self.y)
        return ix, iy, ix, iy

    def draw(self, game):
<<<<<<< Updated upstream
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1//1, y1//1, x2//1, y2//1, self.r, self.g, self.b)
=======
        # Draw older trail pixels first with fading brightness
        trail_len = len(self.trail)
        for i, (tx, ty) in enumerate(self.trail):
            fade = (i + 1) / (trail_len + 1) * 0.9  # Brightness for trail
            r = int(self.trail_color[0] * fade)
            g = int(self.trail_color[1] * fade)
            b = int(self.trail_color[2] * fade)
            game.set_led_pixel(tx, ty, r, g, b)

        # Draw main ball on top at full brightness
        x1, y1, _, _ = self.get_bounds()
        game.set_led_pixel(x1, y1, self.color[0], self.color[1], self.color[2])
>>>>>>> Stashed changes
