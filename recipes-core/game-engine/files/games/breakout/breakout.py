from base_game.base_game import BaseGame, Gesture
from base_game.text_renderer import draw_text_centered, draw_text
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
        self.rows, self.cols = get_matrix_size(self.config)
        self.player = Player(startpos=((self.cols // 2) - 4 , self.rows - 10))
        self.ball = Ball(startpos=((self.cols // 2), self.rows - 6))
        self.player_x = None
        self.player_y = None
        self.score = 1000
        self.game_name = "Breakout"
        self.player_gesture = Gesture.UNKNOWN
        self.create_blocks()

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state, index=0) #pos = 0-1
        gest = self.get_hand_gesture(hand_state, index=0)

        if pos is not None:
            norm_x, norm_y = pos
            player_x = min(int(norm_x * (self.cols - 1)), self.cols - self.player.length)
            self.player.move_x(player_x)

        self.gesture = gest

        if not self.ball.is_launched and self.gesture == Gesture.POINTING:
            self.ball.launch()

    def get_score(self):
        pass
    
    def update(self, dt):
        if not self.ball.is_launched:
            self.ball.follow_player(self.player)
            return

        self.ball.move()
        bx, by, _, _ = self.ball.get_bounds()

        # Left and right wall bounce
        if bx <= 0:
            self.ball.x = 0.0
            self.ball.dx = abs(self.ball.dx)
        elif bx >= self.cols - 1:
            self.ball.x = float(self.cols - 1)
            self.ball.dx = -abs(self.ball.dx)

        # Top wall bounce
        if by <= 0:
            self.ball.y = 0.0
            self.ball.dy = abs(self.ball.dy)

        # Paddle bounce (only when ball is moving downward)
        px1, py1, px2, py2 = self.player.get_bounds()
        if self.ball.dy > 0 and by == py1 - 1 and px1 <= bx <= px2:
            self.ball.dy = -abs(self.ball.dy)

            # Calculate where the ball hit on the paddle (-1.0 = far left, 0.0 = center, +1.0 = far right)
            paddle_center = px1 + (self.player.length - 1) / 2.0
            hit_offset = (bx - paddle_center) / (self.player.length / 2.0)

            # Set horizontal speed based on hit position (clamped so it never goes purely horizontal)
            self.ball.dx = max(-1.2, min(1.2, hit_offset * 1.1))

        # Missed ball (fell off bottom) -> reset onto paddle
        if by >= self.rows:
            self.ball.is_launched = False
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
        for block in self.blocks:
            block.draw(self)

    def create_blocks(self):
        self.blocks = []
        block_width = 4
        block_height = 1
        gap = 1
        start_y = 2  # Leave a couple of rows at the very top
        num_rows = 6

        # Different RGB colors per row
        row_colors = [
            (255, 50, 50),   # Red
            (255, 165, 0),   # Orange
            (255, 255, 0),   # Yellow
            (0, 240, 0),     # Green
            (0, 0, 255),     # Blue
            (75, 0, 130)     # bright indigo
        ]

        for row in range(num_rows):
            y = start_y + row * (block_height + gap)
            r, g, b = row_colors[row % len(row_colors)]
            x = 1
            while x + block_width <= self.cols - 1:
                self.blocks.append(Block(x, y, width=block_width, height=block_height, r=r, g=g, b=b))
                x += block_width + gap