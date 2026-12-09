
class Block:
    def __init__(self, x, y, width=4, height=2, g=100, r=255, b=0):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = (g,r,b)
        self.alive = True

    def get_bounds(self):
        return self.x, self.y, self.x + self.width - 1, self.y + self.height - 1

    def draw(self, game):
        if self.alive:
            x1, y1, x2, y2 = self.get_bounds()
            game.fill_rect(x1, y1, x2, y2, self.color[0], self.color[1], self.color[2])