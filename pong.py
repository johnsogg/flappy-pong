import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 90
BALL_SIZE = 15
PADDLE_SPEED = 7
BALL_SPEED_X = 5
BALL_SPEED_Y = 5
FPS = 60
# Flappy Bird constants
BIRD_SIZE = 20
BIRD_GRAVITY = 0.5
BIRD_JUMP = -8
PIPE_WIDTH = 60
PIPE_GAP = 180
PIPE_SPEED = 3
PIPE_SPAWN_DISTANCE = 300

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
# Flappy Bird colors (muted for background)
LIGHT_BLUE = (135, 206, 235)
DARK_GREEN = (34, 139, 34)
ORANGE = (255, 140, 0)

# Setup display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pong")
clock = pygame.time.Clock()


class Paddle:
    def __init__(self, x, y, color=WHITE):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.speed = PADDLE_SPEED
        self.color = color

    def move_up(self):
        self.rect.y -= self.speed
        if self.rect.top < 0:
            self.rect.top = 0

    def move_down(self):
        self.rect.y += self.speed
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)


class Ball:
    def __init__(self, color=WHITE):
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - BALL_SIZE // 2,
                                SCREEN_HEIGHT // 2 - BALL_SIZE // 2,
                                BALL_SIZE, BALL_SIZE)
        self.speed_x = BALL_SPEED_X * random.choice([-1, 1])
        self.speed_y = BALL_SPEED_Y * random.choice([-1, 1])
        self.color = color

    def move(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        # Bounce off top and bottom walls
        if self.rect.top <= 0 or self.rect.bottom >= SCREEN_HEIGHT:
            self.speed_y *= -1

    def reset(self):
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.speed_x = BALL_SPEED_X * random.choice([-1, 1])
        self.speed_y = BALL_SPEED_Y * random.choice([-1, 1])

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)


class ComputerPaddle(Paddle):
    def __init__(self, x, y, color=WHITE):
        super().__init__(x, y, color)
        self.ai_speed = PADDLE_SPEED * 0.6  # Slower than player so player can score

    def ai_move(self, ball):
        # Simple AI: follow the ball's y position
        if self.rect.centery < ball.rect.centery:
            self.rect.y += self.ai_speed
        elif self.rect.centery > ball.rect.centery:
            self.rect.y -= self.ai_speed

        # Keep paddle within screen bounds
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT


# Flappy Bird Classes
class Bird:
    def __init__(self):
        self.x = 150
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.size = BIRD_SIZE

    def flap(self):
        self.velocity = BIRD_JUMP

    def update(self):
        self.velocity += BIRD_GRAVITY
        self.y += self.velocity

    def check_collision(self):
        # Check collision with ceiling or floor
        if self.y <= 0 or self.y + self.size >= SCREEN_HEIGHT:
            return True
        return False

    def draw(self, surface, alpha=128):
        # Create a surface with alpha for transparency
        bird_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(bird_surface, (*ORANGE, alpha), (self.size // 2, self.size // 2), self.size // 2)
        surface.blit(bird_surface, (int(self.x), int(self.y)))

    def reset(self):
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0


class Pipe:
    def __init__(self, x):
        self.x = x
        self.gap_y = random.randint(150, SCREEN_HEIGHT - 150)
        self.width = PIPE_WIDTH
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surface, alpha=128):
        # Create surfaces with alpha for transparency
        # Top pipe
        top_pipe_surface = pygame.Surface((self.width, self.gap_y - PIPE_GAP // 2), pygame.SRCALPHA)
        top_pipe_surface.fill((*DARK_GREEN, alpha))
        surface.blit(top_pipe_surface, (int(self.x), 0))

        # Bottom pipe
        bottom_y = self.gap_y + PIPE_GAP // 2
        bottom_height = SCREEN_HEIGHT - bottom_y
        bottom_pipe_surface = pygame.Surface((self.width, bottom_height), pygame.SRCALPHA)
        bottom_pipe_surface.fill((*DARK_GREEN, alpha))
        surface.blit(bottom_pipe_surface, (int(self.x), int(bottom_y)))

    def check_collision(self, bird):
        # Check if bird is within pipe's x range
        if bird.x + bird.size > self.x and bird.x < self.x + self.width:
            # Check if bird is outside the gap
            if bird.y < self.gap_y - PIPE_GAP // 2 or bird.y + bird.size > self.gap_y + PIPE_GAP // 2:
                return True
        return False

    def is_offscreen(self):
        return self.x + self.width < 0


class FlappyBirdGame:
    def __init__(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.distance_since_last_pipe = 0
        self.spawn_initial_pipes()

    def spawn_initial_pipes(self):
        # Spawn a few pipes at the start
        for i in range(3):
            self.pipes.append(Pipe(SCREEN_WIDTH + i * PIPE_SPAWN_DISTANCE))

    def update(self):
        # Update bird
        self.bird.update()

        # Update pipes
        for pipe in self.pipes:
            pipe.update()

            # Check if bird passed the pipe
            if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                pipe.passed = True
                self.score += 1

            # Check collision
            if pipe.check_collision(self.bird):
                self.reset()
                return

        # Remove offscreen pipes
        self.pipes = [pipe for pipe in self.pipes if not pipe.is_offscreen()]

        # Spawn new pipes
        if len(self.pipes) == 0 or self.pipes[-1].x < SCREEN_WIDTH - PIPE_SPAWN_DISTANCE:
            self.pipes.append(Pipe(SCREEN_WIDTH))

        # Check bird collision with ceiling/floor
        if self.bird.check_collision():
            self.reset()

    def flap(self):
        self.bird.flap()

    def reset(self):
        self.bird.reset()
        self.pipes.clear()
        self.spawn_initial_pipes()
        self.score = 0

    def draw(self, surface):
        # Draw pipes first
        for pipe in self.pipes:
            pipe.draw(surface, alpha=100)

        # Draw bird
        self.bird.draw(surface, alpha=150)

        # Draw score in top-right corner
        score_font = pygame.font.Font(None, 24)
        score_surface = pygame.Surface((80, 30), pygame.SRCALPHA)
        score_surface.fill((0, 0, 0, 100))
        score_text = score_font.render(f"FB: {self.score}", True, WHITE)
        score_surface.blit(score_text, (5, 5))
        surface.blit(score_surface, (SCREEN_WIDTH - 90, 10))


def main():
    # Create game objects
    player_paddle = Paddle(30, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2, GREEN)
    computer_paddle = ComputerPaddle(SCREEN_WIDTH - 30 - PADDLE_WIDTH,
                                      SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2, RED)
    ball = Ball(YELLOW)

    # Create Flappy Bird game
    flappy_bird = FlappyBirdGame()

    # Score
    player_score = 0
    computer_score = 0
    WIN_SCORE = 5
    font = pygame.font.Font(None, 74)
    small_font = pygame.font.Font(None, 36)

    # Game state
    game_over = False
    winner = None

    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Flap bird
                    flappy_bird.flap()
                    # Also restart Pong if game is over
                    if game_over:
                        player_score = 0
                        computer_score = 0
                        game_over = False
                        winner = None
                        ball.reset()

        # Always update Flappy Bird
        flappy_bird.update()

        if not game_over:
            # Player input
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                player_paddle.move_up()
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                player_paddle.move_down()

            # Computer AI
            computer_paddle.ai_move(ball)

            # Ball movement
            ball.move()

            # Ball collision with paddles
            if ball.rect.colliderect(player_paddle.rect):
                ball.speed_x = abs(ball.speed_x)  # Ensure ball moves right
                # Add some variation based on where the ball hits the paddle
                hit_pos = (ball.rect.centery - player_paddle.rect.centery) / PADDLE_HEIGHT
                ball.speed_y += hit_pos * 2

            if ball.rect.colliderect(computer_paddle.rect):
                ball.speed_x = -abs(ball.speed_x)  # Ensure ball moves left
                # Add some variation based on where the ball hits the paddle
                hit_pos = (ball.rect.centery - computer_paddle.rect.centery) / PADDLE_HEIGHT
                ball.speed_y += hit_pos * 2

            # Check for scoring
            if ball.rect.left <= 0:
                computer_score += 1
                ball.reset()
                # Check for win
                if computer_score >= WIN_SCORE:
                    game_over = True
                    winner = "Computer"
            elif ball.rect.right >= SCREEN_WIDTH:
                player_score += 1
                ball.reset()
                # Check for win
                if player_score >= WIN_SCORE:
                    game_over = True
                    winner = "Player"

        # Drawing
        screen.fill(BLACK)

        # Draw Flappy Bird first (background layer)
        flappy_bird.draw(screen)

        # Draw center line
        for y in range(0, SCREEN_HEIGHT, 20):
            pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH // 2 - 2, y, 4, 10))

        # Draw game objects
        player_paddle.draw()
        computer_paddle.draw()
        ball.draw()

        # Draw scores
        player_text = font.render(str(player_score), True, WHITE)
        computer_text = font.render(str(computer_score), True, WHITE)
        screen.blit(player_text, (SCREEN_WIDTH // 4, 20))
        screen.blit(computer_text, (SCREEN_WIDTH * 3 // 4 - computer_text.get_width(), 20))

        # Draw game over screen
        if game_over:
            win_text = font.render(f"{winner} Wins!", True, WHITE)
            restart_text = small_font.render("Press SPACE to restart", True, WHITE)
            screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
