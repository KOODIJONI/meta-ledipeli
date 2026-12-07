class Ball():
    def __init__(self, startpos):
        self.x = startpos[0]
        self.y = startpos[1]
        self.r = 255
        self.g = 0
        self.b = 0
        self.dx = 0
        self.dy = 0
        self.speed = 25  # 15 = slow, 25 = medium, 35 = fast
        self.is_launched = False

    def follow_player(self, player):
        self.x = float(player.x + (player.length // 2))
        self.y = float(player.y - 1)

    def launch(self):
        if not self.is_launched:
            self.dx = 0.0
            self.dy = -1.0
            self.is_launched = True

    def move(self, dt):
        self.x += self.dx * self.speed * dt
        self.y += self.dy * self.speed * dt

    def get_bounds(self):
        ix, iy = round(self.x), round(self.y)
        return ix, iy, ix, iy
    
    def draw(self, game):
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1//1, y1//1, x2//1, y2//1, self.r, self.g, self.b)