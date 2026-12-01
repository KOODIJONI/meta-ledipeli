from base_game.base_game import BaseGame, Gesture
from config import get_matrix_size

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
        self.player = Player(startpos=((self.cols // 2) - 4 , self.rows - 5))
        self.ball = Ball(startpos=((self.cols // 2), self.rows - 6))
        self.player_x = None
        self.player_y = None
        self.player_gesture = Gesture.UNKNOWN

    def handle_input(self, hand_state):
        pos = self.get_hand_position(hand_state, index=0) #pos = 0-1
        gest = self.get_hand_gesture(hand_state, index=0)

        if pos is not None:
            norm_x, norm_y = pos
            player_x = min(int(norm_x * (self.cols - 1)), self.cols - self.player.length - 1)
            self.player.move_x(player_x)

        self.gesture = gest
    
    def update(self,dt: float):
        pass
    
    def render(self):
        self.player.draw(self)
        self.ball.draw(self)

class Player():
    def __init__(self, startpos):
        self.x = startpos[0]
        self.y = startpos[1]
        self.length = 7
        self.r = 0
        self.g = 255
        self.b = 177

    def move_x(self, pos_x):
        self.x = pos_x

    def get_bounds(self):
        return self.x, self.y, self.x + self.length, self.y
    
    def draw(self, game):
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1, y1, x2, y2, self.r, self.g, self.b)

class Ball():
    def __init__(self, startpos):
        self.x = startpos[0]
        self.y = startpos[1]
        self.radius = 0
        self.r = 0
        self.g = 255
        self.b = 0

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def get_bounds(self):
        return self.x - self.radius, self.y - self.radius, self.x + self.radius, self.y + self.radius
    
    def draw(self, game):
        x1, y1, x2, y2 = self.get_bounds()
        game.fill_rect(x1, y1, x2, y2, self.r, self.g, self.b)