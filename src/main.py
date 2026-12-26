import asyncio
import pygame
from settings import WIDTH,HEIGHT,UI_WIDTH,PIPE_SPAWN,POPULATION_SIZE,MAX_SPEEDUP,START_X as BIRD_X, BIRD_SIZE
from bird import Bird
from pipe import Pipe
from genalg import next_gen

pygame.display.init()
pygame.font.init()
screen = pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("Flappy Bird")
font = pygame.Font(None, 40)
clock = pygame.time.Clock()

loops = 1
best_score = 0
generation = 1
birds = [Bird() for _ in range(POPULATION_SIZE)]
saved_birds = []
prev_avg_fitness = 0.0
pipes = [Pipe()]

def get_next_pipe():
    for pipe in pipes:
        if (pipe.x > (BIRD_X-BIRD_SIZE)):
            return pipe
    return pipes[0] if len(pipes) > 0 else None


def add_pipe():
    if (len(pipes) > 0):
        p = pipes[-1]
        if (p.x <= PIPE_SPAWN):
            prev_y = pipes[-1].y
            pipes.append(Pipe(prev_y))

def export_data():
    print("not implemented yet")

def show_ui(screen, info_surf):
    
    surf = pygame.surface.Surface((UI_WIDTH,HEIGHT), pygame.SRCALPHA)
    rect = pygame.Rect(0,0,UI_WIDTH,HEIGHT)
    pygame.draw.rect(surf, pygame.Color(36,36,36,120),rect)
    controls = font.render(
"""Controls:
Left: Speed down
Right: Speed up
""", True, (255,255,255))
    surf.blit(info_surf,(20,20))
    surf.blit(controls, (20,195))
    screen.blit(surf,(WIDTH-UI_WIDTH,0))

async def main():
    global loops, best_score, generation, birds, saved_birds, pipes, running, prev_avg_fitness

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                # pygame.quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    loops *= 2
                    loops = min(MAX_SPEEDUP,loops)
                elif event.key == pygame.K_LEFT:
                    loops = int(loops/2)
                    loops = max(1,loops)
                elif event.key == pygame.K_RETURN:
                    export_data()
        
        #loops = 5 if superspeed else 1
        for i in range(loops):
            target_pipe = get_next_pipe()
            idx = pipes.index(target_pipe)
            second_pipe = None
            if (idx+1 < len(pipes)):
                second_pipe = pipes[idx+1]

            for bird in birds[:]:
                bird.think(target_pipe, second_pipe)
                bird.update(target_pipe)
                if (bird.check_lose(pipes)):
                    saved_birds.append(bird)
                    birds.remove(bird)

            for pipe in pipes[:]:
                pipe.update()

                if not pipe.scored and pipe.x < BIRD_X:
                    pipe.scored = True
                    for bird in birds:
                        bird.score += 1
                        bird.fitness += 500
                if (pipe.top.right < 0):
                    pipes.remove(pipe)

            add_pipe()

            if (len(birds) == 0):
                pipes = [Pipe()]

                current_avg_fitness = sum(b.fitness for b in saved_birds) / len(saved_birds)

                mutation_rate = 0.1
                if (prev_avg_fitness > 0 and current_avg_fitness < prev_avg_fitness * 0.75):
                    mutation_rate = 0.25
                prev_avg_fitness = current_avg_fitness

                birds = next_gen(saved_birds, adaptive_rate=mutation_rate)
                saved_birds = []
                generation += 1

        screen.fill((167, 200, 255))
        for pipe in pipes:
            pipe.show(screen)
        for bird in birds:
            bird.show(screen)
        info_surf = font.render(f"Info: \nGen: {generation} \nAlive: {len(birds)} \nScore: {birds[0].score} \nBest Score: {best_score}", True, (255,255,255))
        show_ui(screen, info_surf)
        
        best_score = max(best_score,birds[0].score)
        speed_surf = font.render(f"{loops}x speed", True, (255,255,255))
        screen.blit(speed_surf, (WIDTH/2-speed_surf.width/2,20))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())
