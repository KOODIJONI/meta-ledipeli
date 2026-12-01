# games/tetris/tetris.py
from base_game.base_game import BaseGame, Gesture
from config import get_matrix_size
from .tetromino import Tetromino
from .board import Board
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
        self.tetromino = Tetromino()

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
        self.index = rand.randint(0,6)
        self.nextIndex = self.newIndex()
        self.tetromino.currentPiece = self.tetromino.pieceList[self.index]
        self.tetromino.nextPiece = self.tetromino.pieceList[self.nextIndex]
        self.cursorX = 0
        self.cursorY = 0
        self.playerGesture = Gesture.UNKNOWN
        self.gestCallClosed = True
        self.gestCallThumbsUp = True
        self.rows, self.cols = get_matrix_size(self.config)
        self.dropIntervalMs = int(tetris_config.get("drop_interval_ms", 700))

    def newIndex(self):
        newIndex = rand.randint(0,6)
        while newIndex == self.index:
            newIndex = rand.randint(0,6)
        return newIndex

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state,index=0)
        gest = self.get_hand_gesture(hand_state,index=0)

        if pos is not None:
            normX, normY = pos
            self.cursorX = int(normX * (self.cols - 1))
            self.cursorY = int(normY * (self.rows - 1))

        self.playerGesture = gest
    
    def update(self):
        """Tetris-specific physics/drop logic per frame."""
        if self.gameState == "running":
            self.gameTick += 1
            if self.playerGesture != Gesture.CLOSED:
                self.gestCallClosed = True
            if self.playerGesture != Gesture.THUMBS_UP:
                self.gestCallThumbsUp = True
            if self.playerGesture == Gesture.CLOSED and self.gestCallClosed:
                self.tetromino.currentPiece = self.tetromino.rotate(self.board, self.index)
                self.gestCallClosed = False
            if self.playerGesture == Gesture.THUMBS_UP and self.gestCallThumbsUp:
                self.quickFall(self.tetromino,self.board,1)
                self.gestCallThumbsUp = False
            if self.gameTick % 2 == 0:
                self.tetromino.moveX(self.board, self.cursorX-1,self.scale,self.offsetX)
            if self.gameTick % (10) == 0:
                self.fall(self.tetromino,self.board,1)

    def fall(self, tetromino, board, dY):
        if not tetromino.moveY(board, dY):
            if tetromino.lockToGrid(board):
                board.clearRow()
                self.index = self.nextIndex
                tetromino.currentPiece = tetromino.pieceList[self.index]
                self.nextIndex = self.newIndex()
                tetromino.nextPiece = tetromino.pieceList[self.nextIndex]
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
        self.board.render(self)
        self.tetromino.render(self,self.tetromino.currentPiece,self.tetromino.positionX,self.tetromino.positionY,self.colorIndex[self.index+1])
        self.tetromino.render(self,self.tetromino.nextPiece,12,1,self.colorIndex[self.nextIndex+1])
        self.set_led_pixel(self.cursorX,self.cursorY)

    def renderBorder(self,board):
        self.fill_rect(self.offsetX*self.scale-1,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale,(board.rows+self.offsetY)*self.scale)
        self.fill_rect(self.offsetX*self.scale,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale-1,(board.rows+self.offsetY)*self.scale-1,0,0,0)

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
        

