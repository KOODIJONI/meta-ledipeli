# games/tetris/tetris.py
from base_game.base_game import BaseGame, Gesture
from base_game.text_renderer import draw_text_centered
from base_game.text_renderer import draw_text
from base_game.score_handler import save_high_score, get_high_score

from config import get_matrix_size 
from .tetromino import Tetromino
from .board import Board
import random as rand
import time

TETRIS_ANIM_PATH = "/bin/game-engine/assets/tetris/tetris.bin"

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
        self.game_name = "tetris"
        self.score = 0
        self.highscore = get_high_score(self.game_name)
        self.linesCleared = 0
        self.lineGoal = 10
        self.levelCap = 15
        self.moveTime = 0
        self.dropTime = 0
        self.clearTime = 0
        self.rotateTime = 0
        self.lockWait = 1
        self.gameOverWaitTime = 0
        self._game_over_delay = 3.0
        self._countdown_remaining = 0.0
        self._countdown_number = 3
        self.startClear = False
        self.softDrop = False
        self.gameState = "start"

        config = config or {}
        engine_config = config.get("engine", {})
        tetris_config = config.get("tetris", {})

        self.scale = 2
        self.offsetX=7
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
        self.colors.WHITE,
        self.colors.GRAY]
            

        rand.seed()
        self.index = rand.randint(0,6)
        self.nextIndex = self.newIndex()
        self.tetromino.currentPiece = self.tetromino.pieceList[self.index]
        self.tetromino.nextPiece = self.tetromino.pieceList[self.nextIndex]
        self.cursorX = 0
        self.cursorY = 0
        self.playerGesture = Gesture.UNKNOWN
        self.gestCallPointing = True
        self.gestCallThumbsUp = True
        self.rows, self.cols = get_matrix_size(self.config)
        self.dropInterval = float(tetris_config.get("drop_interval", 1))
        self.level = int(tetris_config.get("start_level", 1))
        self.dt = 0
        
        self._start_duration = 5.0
        self._start_anim_fps = 15.0
        self._start_anim_started = 0.0
        self._last_start_anim_frame = 0.0
        self._current_start_frame = None
        self._start_easing_out = False
        self._show_start()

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
    
    def update(self,dt: float):
        """Tetris-specific physics/drop logic per frame."""
        self.dt = dt
        if self.gameState == "start":
            elapsed = time.monotonic() - self._start_anim_started

            if elapsed >= self._start_duration - 1.0 and not self._start_easing_out:
                self._start_easing_out = True
                if getattr(self, "anim_player", None) is not None:
                    self.anim_player.toggle_brightness(duration=1.0, low=0.0, high=0.3)

            if elapsed >= self._start_duration:
                self.initGame(self.tetromino, self.board)
                self.gameState = "running"
            return

        if self.gameState == "over":
            save_high_score(self.game_name, self.score)
            self.highscore = get_high_score(self.game_name)
            self.gameOverWait()
            return

        if self.gameState == "countdown":
            self._countdown_remaining -= max(float(dt), 0.0)
            self._countdown_number = max(1, int(self._countdown_remaining + 0.999))
            if self._countdown_remaining <= 0.0:
                self.initGame(self.tetromino, self.board)
                self.gameState = "running"
            return

        if self.gameState == "press_start":
            return

        if self.gameState == "running" and not self.startClear:
            self.publish_game_state()
            self.moveTime += 1*self.dt
            self.dropTime += (self.dropInterval*self.dt)/self.speedCurve(self.level)
            self.fixedGoalLevelHandler()
            self.gestureHandler()
            if self.moveTime > 0.05:
                self.moveTime = 0
                self.tetromino.moveX(self.board, self.cursorX-1,self.scale,self.offsetX)
            if self.dropTime > 1:
                self.dropTime = 0
                if self.drop(self.tetromino,self.board, 1, not self.softDrop) and self.softDrop:
                    self.scoreHandler(1,1)
            self.tetromino.getGhostBounds(self.tetromino.currentPiece,self.board)
        elif self.startClear:
            self.clearHandler(self.board)

    def initGame(self, tetromino, board):
        self.score = 0
        self.linesCleared = 0
        self.level = 1
        board.grid = board.initBoard()
        self.index = self.nextIndex
        tetromino.currentPiece = tetromino.pieceList[self.index]
        self.nextIndex = self.newIndex()
        tetromino.nextPiece = tetromino.pieceList[self.nextIndex]
        self.publish_game_state()

    def gameOverWait(self):
        self.gameOverWaitTime += 1*self.dt
        if self.gameOverWaitTime > self._game_over_delay:
            self.gameOverWaitTime = 0
            self.started = False
            self.start_active = False
            self._show_start()

    def gestureHandler(self):
        if self.playerGesture != Gesture.POINTING:
            self.gestCallPointing = True
            self.rotateTime = 0

        if self.playerGesture == Gesture.POINTING and self.gestCallPointing:
            self.rotateTime = 1
            self.gestCallPointing = False
        elif self.playerGesture == Gesture.POINTING: 
            self.rotateTime += 1 * self.dt

        if self.rotateTime > 0.5: 
            self.tetromino.currentPiece = self.tetromino.rotate(self.board, self.index)
            self.rotateTime = 0
            
        if self.playerGesture == Gesture.THUMBS_UP:
            self.softDrop = True
            self.dropTime += 8 * self.dt
        else:
            self.softDrop = False

    def speedCurve(self,level):
            return (0.80-((level-1)*0.007))**(level-1)
    
    def scoreHandler(self, score, level, mult=1):
        self.score += score*mult*level
        self.publish_game_state()

    def fixedGoalLevelHandler(self):
        if self.linesCleared >= self.lineGoal*self.level and self.level < self.levelCap:
            self.level += 1

    def clearHandler(self, board):
        duration = 0.5
        self.clearTime += max(float(self.dt), 0.0)
        progress = min(self.clearTime / duration, 1.0)
        board.animateRowClear(progress)

        if progress >= 1.0:
            lines = board.clearRow()
            self.scoreHandler(10, self.level, lines)
            self.linesCleared += lines
            self.clearTime = 0
            self.startClear = False    

    def drop(self, tetromino, board, dY, wait = True):
        if not tetromino.moveY(board, dY):
            if wait and self.lockWait > 0:
                self.lockWait -= 1
                return False
            tetromino.lockToGrid(board)
            if not tetromino.spawnPiece(board):
                self.gameState = "over"
            if board.highlightRow():
                self.startClear = True
            self.index = self.nextIndex
            tetromino.currentPiece = tetromino.pieceList[self.index]
            self.nextIndex = self.newIndex()
            tetromino.nextPiece = tetromino.pieceList[self.nextIndex]
            self.publish_game_state()
            self.lockWait = 1
            return False 
        return True
    # Hard drop currently not used
    def hardDrop(self, tetromino, board, dY):
        mult = 0
        for _ in range(self.board.rows):
            mult += 1
            if not self.drop(tetromino, board, dY):
                break
        self.scoreHandler(10, self.level, mult)

    def publish_game_state(self):
        gesture_value = None
        if self.playerGesture is not None:
            gesture_value = getattr(self.playerGesture, "name", str(self.playerGesture))

        publish_game_data_dump = {
            "score": self.score,
            "level": self.level,
            "high_score": get_high_score(self.game_name),
            "nextPiece": self.tetromino.nextPiece,
            "nextPieceColor": self.colorIndex[self.nextIndex+1],
            "player": {
                "gesture": gesture_value,
            },
            "gesture_controls": {
                Gesture.POINTING.name: "rotate piece",
                Gesture.THUMBS_UP.name: "soft drop piece",
            },
            "gpio_controls": {
                "button_1": "previous game",
                "button_2": "next game",
                "button_3": "reset game",
                "button_4": "start game",
            },
        }

        self.publish_game_data_dump(publish_game_data_dump)
    def render(self):
        """Draw Tetris grid (terminal or GUI framework)."""
        if self.gameState == "start":
            self._render_start_animation()
            self.drawGameStart()
        if self.gameState == "countdown":
            self.drawLevel()
            self.renderBorder(self.board)
            self.board.render(self)
            self.tetromino.render(self, self.tetromino.currentPiece, self.tetromino.positionX, self.tetromino.positionY, self.colorIndex[self.index+1])
            self.tetromino.render(self, self.tetromino.nextPiece, 12, 1, self.colorIndex[self.nextIndex+1])
            draw_text_centered(self, str(self._countdown_number), 21, self.colors.WHITE, scale=3)
        if self.gameState == "press_start":
            return
        if self.gameState == "over":
            self.board.render(self)
            self.tetromino.render(self,self.tetromino.currentPiece,self.tetromino.positionX,self.tetromino.positionY,self.colorIndex[self.index+1])
            self.drawGameOver()
        if self.gameState == "running":
            draw_text_centered(self,str(self.score),42)
            self.drawLevel()
            self.renderBorder(self.board)
            self.board.render(self)
            self.tetromino.render(self,self.tetromino.currentPiece,self.tetromino.positionX,self.tetromino.ghostY,self.colorIndex[9])
            self.tetromino.render(self,self.tetromino.currentPiece,self.tetromino.positionX,self.tetromino.positionY,self.colorIndex[self.index+1])
            self.tetromino.render(self,self.tetromino.nextPiece,12,1,self.colorIndex[self.nextIndex+1])
            self.set_led_pixel(self.cursorX,self.cursorY)

    def drawGameStart(self):
        draw_text_centered(self,"TETRIS",8, self.colors.WHITE, scale=2)

    def drawLevel(self):
        draw_text(self,"lvl",36,10)
        draw_text(self,":"+str(self.level),36,16)

    def drawGameOver(self):
        draw_text_centered(self,"GAME OVER", 12, scale=1)
        draw_text_centered(self,str(self.score), 42, scale=1)

    def renderBorder(self,board):
        self.fill_rect(self.offsetX*self.scale-1,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale,(board.rows+self.offsetY)*self.scale)
        self.fill_rect(self.offsetX*self.scale,self.offsetY*self.scale,(board.cols+self.offsetX)*self.scale-1,(board.rows+self.offsetY)*self.scale-1,0,0,0)

    def _show_start(self):
        self.gameState = "start"
        self._start_anim_started = time.monotonic()
        self._last_start_anim_frame = self._start_anim_started
        self._start_easing_out = False

        if getattr(self, "anim_player", None) is not None:
            self.anim_player.set_animation_path(TETRIS_ANIM_PATH)
            self.anim_player.current_idx = 0
            self.anim_player.set_brightness(0.0)
            self.anim_player.toggle_brightness(duration=1.0, low=0.0, high=0.3)
            self._current_start_frame = self.anim_player.get_next_frame()

    def _draw_bin_frame(self, frame_bytes: bytes | None):
        if not frame_bytes or len(frame_bytes) < self.cols * self.rows * 3:
            return

        idx = 0
        for y in range(self.rows):
            for x in range(self.cols):
                g = frame_bytes[idx]
                r = frame_bytes[idx + 1]
                b = frame_bytes[idx + 2]
                idx += 3
                if r or g or b:
                    self.set_led_pixel(x, y, r, g, b)

    def _render_start_animation(self):
        if getattr(self, "anim_player", None) is None:
            return

        now = time.monotonic()
        frame_interval = 1.0 / self._start_anim_fps
        if now - self._last_start_anim_frame >= frame_interval:
            self._current_start_frame = self.anim_player.get_next_frame()
            self._last_start_anim_frame = now

        self._draw_bin_frame(self._current_start_frame)

    def start(self):
        super().start()
        self.initGame(self.tetromino, self.board)
        self._countdown_remaining = 3.0
        self._countdown_number = 3
        self.gameState = "countdown"

class Colors():
    def __init__(self):
        self.NONE = (0,0,0)
        self.RED = (255,0,0)
        self.GREEN = (0,255,0)
        self.BLUE = (0,0,255)
        self.CYAN = (0,255,255)
        self.YELLOW = (255,255,0)
        self.PURPLE = (255,0,255)
        self.ORANGE = (255,200,0)
        self.WHITE = (255,255,255)
        self.GRAY = (100,100,100)

