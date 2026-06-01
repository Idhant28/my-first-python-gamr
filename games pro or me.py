import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
GRAVITY = 0.25
FLAP_STRENGTH = -6.5
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_FREQUENCY = 1500  # Milliseconds between pipes

# Colors
WHITE = (255, 255, 255)
SKY_BLUE = (112, 197, 206)
BIRD_YELLOW = (244, 162, 97)
PIPE_GREEN = (42, 157, 143)
GROUND_BROWN = (212, 163, 115)

# Setup Screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird Clone")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Courier", 30, bold=True)

class Bird:
    def __init__(self):
        self.x = 50
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.radius = 15

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity

    def draw(self):
        # Draw Bird Body
        pygame.draw.circle(screen, BIRD_YELLOW, (int(self.x), int(self.y)), self.radius)
        # Draw Eye
        pygame.draw.circle(screen, WHITE, (int(self.x) + 6, int(self.y) - 4), 4)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


class Pipe:
    def __init__(self):
        self.x = SCREEN_WIDTH
        self.top_height = random.randint(50, SCREEN_HEIGHT - PIPE_GAP - 50)
        self.bottom_height = SCREEN_HEIGHT - self.top_height - PIPE_GAP
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self):
        # Top Pipe
        top_rect = pygame.Rect(self.x, 0, 60, self.top_height)
        pygame.draw.rect(screen, PIPE_GREEN, top_rect)
        pygame.draw.rect(screen, (29, 53, 87), top_rect, 3) # Border

        # Bottom Pipe
        bottom_rect = pygame.Rect(self.x, SCREEN_HEIGHT - self.bottom_height, 60, self.bottom_height)
        pygame.draw.rect(screen, PIPE_GREEN, bottom_rect)
        pygame.draw.rect(screen, (29, 53, 87), bottom_rect, 3) # Border

    def collides_with(self, bird_rect):
        top_rect = pygame.Rect(self.x, 0, 60, self.top_height)
        bottom_rect = pygame.Rect(self.x, SCREEN_HEIGHT - self.bottom_height, 60, self.bottom_height)
        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)


def draw_text(text, font, color, x, y):
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(x, y))
    screen.blit(surface, rect)


def main():
    bird = Bird()
    pipes = []
    score = 0
    high_score = 0
    
    last_pipe_time = pygame.time.get_ticks() - PIPE_FREQUENCY
    game_active = False
    game_over = False

    while True:
        current_time = pygame.time.get_ticks()

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game_active and not game_over:
                        game_active = True
                    elif game_over:
                        # Reset Game
                        bird = Bird()
                        pipes = []
                        score = 0
                        game_over = False
                        game_active = True
                    else:
                        bird.flap()

        # Game Logic
        if game_active and not game_over:
            bird.update()

            # Check floor/ceiling collision
            if bird.y + bird.radius >= SCREEN_HEIGHT or bird.y - bird.radius <= 0:
                game_over = True
                game_active = False

            # Spawn Pipes
            if current_time - last_pipe_time > PIPE_FREQUENCY:
                pipes.append(Pipe())
                last_pipe_time = current_time

            # Update Pipes
            for pipe in pipes[:]:
                pipe.update()

                # Collision detection
                if pipe.collides_with(bird.get_rect()):
                    game_over = True
                    game_active = False

                # Score Tracking
                if not pipe.passed and pipe.x + 60 < bird.x:
                    score += 1
                    pipe.passed = True
                    if score > high_score:
                        high_score = score

                # Remove off-screen pipes
                if pipe.x < -60:
                    pipes.remove(pipe)

        # Drawing Everything
        screen.fill(SKY_BLUE)

        for pipe in pipes:
            pipe.draw()

        bird.draw()

        # Draw Ground
        pygame.draw.rect(screen, GROUND_BROWN, (0, SCREEN_HEIGHT - 15, SCREEN_WIDTH, 15))

        # UI Overlay
        if not game_active and not game_over:
            draw_text("PRESS SPACE TO START", font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        elif game_over:
            draw_text("GAME OVER", font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60)
            draw_text(f"SCORE: {score}", font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            draw_text(f"BEST: {high_score}", font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)
            draw_text("PRESS SPACE TO RESTART", font, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100)
        else:
            draw_text(str(score), font, WHITE, SCREEN_WIDTH // 2, 40)

        pygame.display.update()
        clock.tick(60)  # Frame rate lock to 60 FPS

if __name__ == "__main__":
    main()
