class Player:
    def __init__(self, startpos):
        self.x = startpos[0]
        self.y = startpos[1]
        self.length = 5
        self.r = 0
        self.g = 255
        self.b = 177
        self.health = 3

    def move_x(self, pos_x):
        self.x = pos_x

    def render_player_health(self, game):
        start_x = 2
        y1 = 42
        spacing = 6  # 5px heart width + 1px gap

        for i in range(self.health):
            x1 = start_x + (i * spacing)
            self.draw_heart(x1, y1, game)

    def draw_heart(self, x, y, game):

        # Base heart shape
        game.fill_rect(x, y, x + 4, y + 4, 247, 133, 177)

        # Left side cutouts
        game.set_led_pixel(x, y, 0, 0, 0)
        game.set_led_pixel(x + 2, y, 0, 0, 0)
        game.set_led_pixel(x, y + 3, 0, 0, 0)
        game.set_led_pixel(x, y + 4, 0, 0, 0)
        game.set_led_pixel(x + 1, y + 4, 0, 0, 0)

        # Right side cutouts
        game.set_led_pixel(x + 4, y, 0, 0, 0)
        game.set_led_pixel(x + 4, y + 3, 0, 0, 0)
        game.set_led_pixel(x + 3, y + 4, 0, 0, 0)
        game.set_led_pixel(x + 4, y + 4, 0, 0, 0)

    def get_bounds(self):
        return self.x, self.y, self.x + self.length - 1, self.y

    def draw(self, game):
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1, y1, x2, y2, self.r, self.g, self.b)
        self.render_player_health(game)