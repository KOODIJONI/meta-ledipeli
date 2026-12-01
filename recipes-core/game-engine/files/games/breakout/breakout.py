from base_game.base_game import BaseGame, Gesture
from base_game.text_renderer import draw_text_centered, draw_text
from config import get_matrix_size
from .player import Player
from .ball import Ball
from .blocks import Blocks

class BreakoutGame(BaseGame):
    def __init__(self, socket_path=None, config=None, mqtt_client=None, mqtt_broker=None, state_prefix: str = "game", tracker=None):
        super().__init__(
            socket_path=socket_path,
            config=config,
            mqtt_client=mqtt_client,
            mqtt_broker=mqtt_broker,
            state_prefix=state_prefix,
            tracker=tracker
        )
        self.rows, self.cols = get_matrix_size(self.config)
        self.player = Player(startpos=((self.cols // 2) - 4 , self.rows - 10))
        self.ball = Ball(startpos=((self.cols // 2), self.rows - 6))
        self.player_x = None
        self.player_y = None
        self.score = 1000
        self.game_name = "Breakout"
        self.player_gesture = Gesture.UNKNOWN

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state, index=0) #pos = 0-1
        gest = self.get_hand_gesture(hand_state, index=0)

        if pos is not None:
            norm_x, norm_y = pos
            player_x = min(int(norm_x * (self.cols - 1)), self.cols - self.player.length)
            self.player.move_x(player_x)

        self.gesture = gest

    def get_score(self):
        pass
    
    def update(self):
        self.ball.follow_player(self.player)

    def render_score(self):
        score_text = f"{self.score}"
        draw_text(self, score_text, self.cols // 2 + 7, self.rows - 6, color=(155, 155, 155), scale=1, spacing=1)

    def render_border(self):
        x1 = 0
        y1 = self.rows - 8
        x2 = self.cols - 1
        y2 = self.rows - 1
        self.fill_rect(x1, y1, x2, y2, 0,155,10)
        self.fill_rect(x1+1, y1+1, x2-1, y2-1, 0,0,0)

        #debugging: print the border coordinates
        #print(f"Rendering border: ({x1}, {y1}) to ({x2}, {y2})")
    
    def render(self):
        self.ball.draw(self)
        #self.render_border()
        self.render_score()
        self.player.draw(self)