class Ball():
    def __init__(self, startpos):
        self.x = startpos[0]
        self.y = startpos[1]
        self.r = 0
        self.g = 255
        self.b = 0

    def follow_player(self, player):
        self.x = player.x + (player.length // 2)
        self.y = player.y - 1

    def launch(self):
        pass

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def get_bounds(self):
        return self.x , self.y , self.x, self.y
    
    def draw(self, game):
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1, y1, x2, y2, self.r, self.g, self.b)