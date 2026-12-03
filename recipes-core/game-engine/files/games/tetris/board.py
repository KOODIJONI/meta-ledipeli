class Board():
    def __init__(self,cols,rows):
        self.cols = cols
        self.rows = rows
        self.grid = self.initBoard()
        self.fullRows = []

    def initBoard(self):
        grid = [[0 for x in range(self.cols)] for y in range(self.rows)]
        return grid

    def highlightRow(self):
        for y in range(self.rows):
            fullRow = True
            for x in range(self.cols):
                if self.grid[y][x] == 0:
                    fullRow = False
            if fullRow:
                self.fullRows.append(y)
        if self.fullRows:
            for y in self.fullRows:
                for x in range(self.cols):
                    self.grid[y][x] = 8
            return True
        else:
            return False

    def clearRow(self):
        lines = len(self.fullRows)
        for y in self.fullRows:
            for rY in range(y, 0, -1):
                for x in range(self.cols):
                    self.grid[rY][x] = self.grid[rY-1][x]
        self.fullRows.clear()
        return lines
    def render(self, game):
            if game.scale != 1:
                grid = [[val for val in row for _ in range(game.scale)] for row in self.grid for _ in range(game.scale)]
            else:
                grid = self.grid
            for x in range(self.cols*game.scale):
                for y in range(self.rows*game.scale):
                    if grid[y][x] != 0:
                        rgb = game.colorIndex[grid[y][x]]
                        game.set_led_pixel(x+game.offsetX*game.scale,y+game.offsetY*game.scale,rgb[0],rgb[1],rgb[2])