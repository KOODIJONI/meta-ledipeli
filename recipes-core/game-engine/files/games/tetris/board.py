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

    def animateRowClear(self, progress):
        """Clear highlighted rows from the center toward both borders."""
        progress = max(0.0, min(progress, 1.0))
        progress = progress * progress * (3.0 - 2.0 * progress)

        center = (self.cols - 1) / 2.0
        max_distance = center + 0.5
        clear_distance = max_distance * progress

        for y in self.fullRows:
            for x in range(self.cols):
                if abs(x - center) <= clear_distance:
                    self.grid[y][x] = 0

    def clearRow(self):
        lines = len(self.fullRows)
        full_rows = set(self.fullRows)

        remaining = [
            row.copy()
            for y, row in enumerate(self.grid)
            if y not in full_rows
        ]

        while len(remaining) < self.rows:
            remaining.insert(0, [0 for _ in range(self.cols)])

        self.grid = remaining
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