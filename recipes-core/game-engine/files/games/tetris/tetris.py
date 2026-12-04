# games/tetris/tetris.py
from base_game.base_game import BaseGame, Gesture
from config import get_matrix_size
import random as rand

class Tetris(BaseGame):
    def __init__(self, socket_path=None, config=None, mqtt_client=None, mqtt_broker=None, state_prefix: str = "game", tracker=None):
        super().__init__(
            socket_path=socket_path,
            config=config,
            mqtt_client=mqtt_client,
            mqtt_broker=mqtt_broker,
            state_prefix=state_prefix,
            tracker=tracker
        )
        super().__init__(config=config, mqtt_client=mqtt_client)
        self.score = 0
        self.gameTick = 0
        self.gameState = "running"
        config = config or {}
        engine_config = config.get("engine", {})
        tetris_config = config.get("tetris", {})
        self.scale = 2
        self.offsetX=5
        self.offsetY=0
        self.board = Board(10,20)
        self.tetromino = Tetromino(self.scale)
        self.colors = Colors()
        self.colorIndex = [
        self.colors.NONE,
        self.colors.CYAN,
        self.colors.YELLOW,
        self.colors.PURPLE,
        self.colors.BLUE,
        self.colors.ORANGE,
        self.colors.GREEN,
        self.colors.RED,
        self.colors.WHITE]

        rand.seed()
        self.tetromino.updatePiece(rand.randint(0,6))
        self.nextIndex = self.newIndex(self.tetromino)
        self.cursorX = 0
        self.cursorY = 0
        self.player_gesture = Gesture.UNKNOWN
        self.gestCallClosed = True
        self.gestCallThumbsUp = True
        self.rows, self.cols = get_matrix_size(self.config)
        self.drop_interval_ms = int(tetris_config.get("drop_interval_ms", 700))

    def newIndex(self, tetromino):
        nextIndex = rand.randint(0,6)
        while nextIndex == tetromino.index:
            nextIndex = rand.randint(0,6)
        return nextIndex

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state,index=0)
        gest = self.get_hand_gesture(hand_state,index=0)

        if pos is not None:
            normX, normY = pos
            self.cursorX = int(normX * (self.cols - 1))
            self.cursorY = int(normY * (self.rows - 1))

        self.player_gesture = gest
    
    def update(self,dt: float):
        """Tetris-specific physics/drop logic per frame."""
        if self.gameState == "running":
            self.gameTick += 1
            if self.player_gesture != Gesture.CLOSED:
                self.gestCallClosed = True
            if self.player_gesture != Gesture.THUMBS_UP:
                self.gestCallThumbsUp = True
            if self.player_gesture == Gesture.CLOSED and self.gestCallClosed:
                self.tetromino.currentPiece = self.tetromino.rotate(self.board)
                self.gestCallClosed = False
            if self.player_gesture == Gesture.THUMBS_UP and self.gestCallThumbsUp:
                self.quickFall(self.tetromino,self.board,1)
                self.gestCallThumbsUp = False
            if self.gameTick % 2 == 0:
                self.tetromino.moveX(self.board, self.cursorX-1,self.offsetX)
            if self.gameTick % (10) == 0:
                self.fall(self.tetromino,self.board,1)

    def fall(self, tetromino, board, dY):
        if not tetromino.moveY(board, dY):
            if tetromino.lockToGrid(board):
                board.clearRow()
                tetromino.updatePiece(self.nextIndex)
                self.nextIndex = self.newIndex(tetromino)
                return False
            else:
                self.gameState == "game_over"
        return True

    def quickFall(self, tetromino, board, dY):
        for y in range(self.board.rows):
            if not self.fall(tetromino,board,dY):
                break

    def render(self):
        """Draw Tetris grid (terminal or GUI framework)."""
        self.renderBorder(self.board)
        self.renderBoard(self.board)
        self.renderTetromino(self.tetromino.positionX, self.tetromino.positionY, self.colorIndex[self.tetromino.index+1])
        self.set_led_pixel(self.cursorX,self.cursorY)

    def renderBoard(self, board):
        if self.scale != 1:
            grid = [[val for val in row for _ in range(self.scale)] for row in board.grid for _ in range(self.scale)]
        else:
            grid = board.grid
        for x in range(board.cols*self.scale):
            for y in range(board.rows*self.scale):
                if grid[y][x] != 0:
                    rgb = self.colorIndex[grid[y][x]]
                    self.set_led_pixel(x+self.offsetX*self.scale,y+self.offsetY*self.scale,rgb[0],rgb[1],rgb[2])

    def renderBorder(self,board):
        self.fill_rect(self.offsetX*self.scale-1,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale,(board.rows+self.offsetY)*self.scale)
        self.fill_rect(self.offsetX*self.scale,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale-1,(board.rows+self.offsetY)*self.scale-1,0,0,0)

    def renderTetromino(self,cx,cy,color):
        if self.scale != 1:
            currentPiece = [[val for val in row for _ in range(self.scale)] for row in self.tetromino.currentPiece for _ in range(self.scale)]
        else:
            currentPiece = self.tetromino.currentPiece
        xl, yl = self.tetromino.getLength()
        for px in range(xl*self.scale):
            for py in range(yl*self.scale):
                if currentPiece[py][px] != 0:
                    self.set_led_pixel(cx*self.scale+px+self.offsetX*self.scale,cy*self.scale+py+self.offsetY*self.scale,color[0], color[1], color[2])

class Board():
    def __init__(self,cols,rows):
        self.cols = cols
        self.rows = rows
        self.grid = self.initBoard()

    def initBoard(self):
        grid = [[0 for x in range(self.cols)] for y in range(self.rows)]
        return grid

    def clearRow(self):
        for y in range(self.rows):
            full = True
            for x in range(self.cols):
                if self.grid[y][x] == 0:
                    full = False
            if full:
                for rY in range(y, 0, -1):
                    for rX in range(self.cols):
                        self.grid[rY][rX] = self.grid[rY-1][rX]
                    
            
        
class Tetromino():
    def __init__(self, scale):
        self.index = 0
        self.positionX = 5
        self.positionY = 0
        self.scale = scale
        self.pieceList = self.initList()
        self.currentPiece = self.pieceList[self.index]    
        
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

    def getLength(self):
        return len(self.currentPiece[0]), len(self.currentPiece)

    def inBounds(self,piece,x,y,board):
        xl,yl = self.getLength()
        for px in range(xl):
            for py in range(yl):
                if piece[py][px] != 0:
                    pixelX = x + px
                    pixelY = y + py
                    if (pixelX < 0 or pixelX > board.cols-1) or pixelY > board.rows-1: 
                        return False
                       
        return True

    def canFit(self, piece, board, x, y):
        xl,yl = self.getLength()
        for px in range(xl):
            for py in range(yl):
                if piece[py][px] != 0:
                    pixelX = x + px
                    pixelY = y + py
                    if board.grid[pixelY][pixelX] != 0:
                        return False
        return True

    def lockToGrid(self, board):
            xl,yl = self.getLength()
            for px in range(xl):
                for py in range(yl):
                    if self.positionY + py >= 0:
                        if self.positionX+px < board.cols and self.positionY+py < board.rows:
                            if self.currentPiece[py][px] != 0:
                                board.grid[self.positionY+py][self.positionX+px] = self.currentPiece[py][px]
                    else:
                        return False
            self.positionX = 4
            self.positionY = -1
            return True

    def moveX(self, board, cX, offsetX):
        dX = 0
        if cX // (self.scale)-offsetX > self.positionX:
            dX = 1
        elif cX // (self.scale)-offsetX < self.positionX:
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

    def rotate(self, board):
        if self.index == 1:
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

    def updatePiece(self, index):
        self.index = index % 7
        self.currentPiece = self.pieceList[self.index]

class Colors():
    def __init__(self):
        self.NONE = (0,0,0)
        self.RED = (255,0,0)
        self.GREEN = (0,255,0)
        self.BLUE = (0,0,255)
        self.CYAN = (0,255,255)
        self.YELLOW = (255,255,0)
        self.PURPLE = (255,0,255)
        self.ORANGE = (255,150,0)
        self.WHITE = (255,255,255)
        

