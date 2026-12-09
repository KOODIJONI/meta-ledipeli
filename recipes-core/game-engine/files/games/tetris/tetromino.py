class Tetromino():
    def __init__(self):
        self.startX = 3
        self.startY = -1
        self.positionX = self.startX
        self.positionY = self.startY
        self.ghostY = self.startY
        self.pieceList = self.initList()
        self.nextPiece = None
        self.currentPiece = None
        
    def initList(self):
        return [
               [[0,0,0,0],
                [1,1,1,1],
                [0,0,0,0],
                [0,0,0,0]],
               [[0,2,2,0],
                [0,2,2,0],
                [0,0,0,0]],
               [[0,3,0],
                [3,3,3],
                [0,0,0]],
               [[4,0,0],
                [4,4,4],
                [0,0,0]],
               [[0,0,5],
                [5,5,5],
                [0,0,0]],
               [[0,6,6],
                [6,6,0],
                [0,0,0]],
               [[7,7,0],
                [0,7,7],
                [0,0,0]]]

    def getLength(self, piece):
        return len(piece[0]), len(piece)

    def inBounds(self,piece,x,y,board):
        lx,ly = self.getLength(self.currentPiece)
        for px in range(lx):
            for py in range(ly):
                if piece[py][px] != 0:
                    pixelX = x + px
                    pixelY = y + py
                    if (pixelX < 0 or pixelX > board.cols-1) or pixelY > board.rows-1: 
                        return False              
        return True

    def canFit(self, piece, board, x, y):
        lx,ly = self.getLength(piece)
        for px in range(lx):
            for py in range(ly):
                if piece[py][px] != 0:
                    pixelX = x + px
                    pixelY = y + py
                    if pixelY >= 0 and board.grid[pixelY][pixelX] != 0:
                        return False
        return True

    def spawnPiece(self, board):
        if self.canFit(self.currentPiece, board, self.startX, self.startY):
            self.positionX = self.startX
            self.positionY = self.startY
            return True
        else:
            return False

    def lockToGrid(self, board):
            lx,ly = self.getLength(self.currentPiece)
            for px in range(lx):
                for py in range(ly):
                    if self.positionX+px < board.cols and self.positionY+py < board.rows:
                        if self.currentPiece[py][px] != 0:
                            board.grid[self.positionY+py][self.positionX+px] = self.currentPiece[py][px]
        

    def moveX(self, board, cX, scale = 1, offsetX = 0):
        dX = 0
        if cX // (scale)-offsetX > self.positionX:
            dX = 1
        elif cX // (scale)-offsetX < self.positionX:
            dX = -1
        
        newPosX = self.positionX + dX
        if self.inBounds(self.currentPiece, newPosX,self.positionY, board):
            if self.canFit(self.currentPiece, board, newPosX,self.positionY):
                self.positionX = newPosX
        
    def moveY(self, board, dY):
        newPosY = self.positionY + dY
        if self.inBounds(self.currentPiece, self.positionX, newPosY, board):
            if self.canFit(self.currentPiece, board, self.positionX,newPosY):
                self.positionY = newPosY
                return True
        else:
            return False

    def getGhostBounds(self, piece, board):
        for y in range(self.positionY,board.rows):
            if self.inBounds(piece,self.positionX,y,board):
                if not self.canFit(piece,board,self.positionX,y):
                    return
                self.ghostY = y

    def rotate(self, board, index):
        if index == 1:
            return self.currentPiece
        rotated = list(zip(*self.currentPiece[::-1]))
        for px in range(0,3):
            for py in range(0,3):
                checkX = self.positionX + px
                checkY = self.positionY + py
                if self.inBounds(rotated, checkX, checkY, board):
                    if self.canFit(rotated, board, checkX, checkY):
                        self.positionX = checkX
                        self.positionY = checkY
                        return rotated
        for px in range(-2,0):
            for py in range(-2,0):
                checkX = self.positionX + px
                checkY = self.positionY + py
                if self.inBounds(rotated, checkX, checkY, board):
                    if self.canFit(rotated, board, checkX, checkY):
                        self.positionX = checkX
                        self.positionY = checkY
                        return rotated
        return self.currentPiece

    def render(self,game,piece,x,y,color,brightness=0):
        if game.scale != 1:
            currentPiece = [[val for val in row for _ in range(game.scale)] for row in piece for _ in range(game.scale)]
        else:
            currentPiece = piece
        lx, ly = self.getLength(piece)
        for px in range(lx*game.scale):
            for py in range(ly*game.scale):
                if currentPiece[py][px] != 0:
                    game.set_led_pixel(x*game.scale+px+game.offsetX*game.scale,y*game.scale+py+game.offsetY*game.scale,color[0], color[1], color[2])
        