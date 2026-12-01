class Blocks():
    def __init__(self, startpos, rows, cols):
        self.blocks = []
        self.start_x = startpos[0]
        self.start_y = startpos[1]
        self.rows = rows
        self.cols = cols
        self.block_width = 4
        self.block_height = 2
        self.r = 255
        self.g = 0
        self.b = 0
        self.create_blocks()