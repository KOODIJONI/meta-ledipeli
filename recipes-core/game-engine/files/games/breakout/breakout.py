from base_game.base_game import BaseGame, Gesture
from base_game.text_renderer import draw_text_centered, draw_text
from base_game.score_handler import save_high_score, get_high_score

from config import get_matrix_size
from .player import Player
from .ball import Ball
from .blocks import Block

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
        self.game_name = "Breakout"
        self.rows, self.cols = get_matrix_size(self.config)
        self.player = Player(startpos=((self.cols // 2) - 4, self.rows - 10))
        self.ball = Ball(startpos=((self.cols // 2), self.rows - 6))
        self.player_x = None
        self.player_y = None
        self.score = 0
        self.highscore = get_high_score(self.game_name)
        self.combo = 0
        self.combo_mult = 5
        self.game_state = 1  # 1: starting, 2: standby (ball on paddle), 3: playing, 4: game over
        self.gesture = Gesture.UNKNOWN
        self.create_blocks()

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state, index=0)
        gest = self.get_hand_gesture(hand_state, index=0)

        if pos is not None:
            norm_x, norm_y = pos
            player_x = min(int(norm_x * (self.cols - 1)), self.cols - self.player.length)
            self.player.move_x(player_x)

        self.gesture = gest

    def get_score(self):
        return self.score

    def update(self, dt):
        self.check_game_state()

        if self.game_state != 3:
            return

        dt = min(dt, 0.05)
        self.ball.move(dt)
        
        # Left and right wall bounce
        if self.ball.x < 0:
            self.ball.x = -self.ball.x
            self.ball.dx = abs(self.ball.dx)
        elif self.ball.x > self.cols - 1:
            self.ball.x = 2 * (self.cols - 1) - self.ball.x
            self.ball.dx = -abs(self.ball.dx)

        # Top wall bounce
        if self.ball.y < 0:
            self.ball.y = -self.ball.y
            self.ball.dy = abs(self.ball.dy)

        bx, by, _, _ = self.ball.get_bounds()

        # Paddle bounce (only when ball is moving downward)
        px1, py1, px2, py2 = self.player.get_bounds()
        if self.ball.dy > 0 and px1 <= bx <= px2 and py1-1 <= by <= py2:
            self.ball.dy = -abs(self.ball.dy)
            self.ball.y = float(py1 - 1)

            paddle_center = px1 + (self.player.length - 1) / 2.0
            hit_offset = (bx - paddle_center) / (self.player.length / 2.0)
            self.ball.dx = max(-1.2, min(1.2, hit_offset * 1.1)) 

        # Block bounce
        for block in self.blocks:
            if block.alive:
                rx1, ry1, rx2, ry2 = block.get_bounds()
                # Ball moving up
                if self.ball.dy < 0 and rx1 <= bx <= rx2 and ry1 <= by <= ry2+1:
                    self.ball.dy = abs(self.ball.dy)
                    self.ball.y = float(ry2+1)
                    block.alive = False
                # Ball moving down
                elif self.ball.dy > 0 and rx1 <= bx <= rx2 and ry1-1 <= by <= ry2:
                    self.ball.dy = -abs(self.ball.dy)
                    self.ball.y = float(ry1-1)
                    block.alive = False
                # Ball moving left
                elif self.ball.dx < 0 and rx1 <= bx <= rx2+1 and ry1 <= by <= ry2:
                    self.ball.dx = abs(self.ball.dx)
                    self.ball.x = float(rx2+1)
                    block.alive = False 
                # Ball moving right
                elif self.ball.dx > 0 and rx1-1 <= bx <= rx2 and ry1 <= by <= ry2:
                    self.ball.dx = -abs(self.ball.dx)
                    self.ball.x = float(rx1-1)
                    block.alive = False
                #Block broke
                if not block.alive:
                    self.score += 10 + self.combo * self.combo_mult
                    self.combo += 1
                    self.publish_game_state()

        if not self.check_block_state():
            self.game_state = 4
                
        # Missed ball (fell off bottom)
        if by >= self.rows:
            self.ball.is_launched = False
            self.ball.follow_player(self.player)
            self.player.health -= 1
            self.combo = 0
            if self.player.health <= 0:
                self.game_state = 4
            else:
                self.game_state = 2  # Back to standby until player points again
            self.publish_game_state()

    def check_game_state(self):
        # State 1 (start screen) or State 2 (ball waiting on paddle)
        if self.game_state in (1, 2):
            self.ball.follow_player(self.player)
            if self.gesture == Gesture.POINTING:
                self.ball.launch()
                self.game_state = 3

        # State 4 (game over) -> wait for pointing gesture to restart
        elif self.game_state == 4:
            save_high_score(self.game_name,self.score)
            self.highscore = get_high_score(self.game_name)
            self.ball.follow_player(self.player)
            if self.gesture == Gesture.OPEN:
                self.reset_game()
            self.publish_game_state()

    def check_block_state(self):
        # check all block if they are still alive or broken
        for block in self.blocks:
            if block.alive:
                return True
        return False
            
    def publish_game_state(self):
        publish_game_data_dump = {
            "score": self.score,
            "high_score": get_high_score(self.game_name),
            "combo": self.combo,
            "lives": self.player.health,
            "state": self.game_state
        }
        self.publish_game_data_dump(publish_game_data_dump)

    def reset_game(self):
        self.player.health = 3
        self.score = 0
        self.ball.is_launched = False
        self.ball.follow_player(self.player)
        self.create_blocks()
        self.game_state = 1  # Wait on paddle before launching

    def render_score(self):
        score_text = f"{self.score}"
        draw_text(self, score_text, self.cols // 2 + 7, self.rows - 6, color=(155, 155, 155), scale=1, spacing=1)

    def render_border(self):
        x1 = 0
        y1 = self.rows - 8
        x2 = self.cols - 1
        y2 = self.rows - 1
        self.fill_rect(x1, y1, x2, y2, 0, 155, 10)
        self.fill_rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, 0, 0, 0)

    def render(self):
        if self.game_state == 1:
            draw_text_centered(self, "breakout", self.rows // 2 - 12, color=(255, 255, 255), scale=1, spacing=1)
            draw_text_centered(self, "highscore", self.rows // 2 - 4, color=(255, 0, 0), scale=1, spacing=1)
            draw_text_centered(self,str(self.highscore), self.rows // 2+4, color=(255, 0, 0), scale=1,spacing=1)

            self.player.draw(self)
            self.ball.draw(self)
            return

        if self.game_state == 4:
            draw_text_centered(self, "game over", self.rows // 2 - 4, color=(255, 50, 50), scale=1, spacing=1)
            draw_text_centered(self, f"{self.score}", self.rows // 2 + 4, color=(255, 255, 255), scale=1, spacing=1)
            return

        for block in self.blocks:
            if block.alive:
                block.draw(self)
        self.ball.draw(self)
        self.render_score()
        self.player.draw(self)

    def create_blocks(self):
        self.blocks = []
        block_width = 4
        block_height = 1
        gap = 1
        start_y = 2
        num_rows = 6

        row_colors = [
            (50, 255, 50),   # Red
            (165, 255, 0),   # Orange
            (255, 255, 0),   # Yellow
            (240, 0, 0),     # Green
            (0, 0, 255),     # Blue
            (255, 0, 255)    # Cyan
        ]

        for row in range(num_rows):
            y = start_y + row * (block_height + gap)
            color = row_colors[row % len(row_colors)]
            x = 1
            while x + block_width <= self.cols - 1:
                self.blocks.append(Block(x, y, width=block_width, height=block_height, g=color[0], r=color[1],b=color[2]))
                x += block_width + gap