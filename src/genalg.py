import copy
import random as rand
from bird import Bird
from settings import POPULATION_SIZE

def ranked_select(pool, k=2):
    samp = rand.sample(pool,k)
    return max(samp, key=lambda bird: bird.fitness)

def next_gen(birds, adaptive_rate=None):
    birds.sort(key=lambda bird: bird.fitness, reverse=True)

    new_pop = []

    for i in range(3):
        best_brain = copy.deepcopy(birds[i].brain)
        new_pop.append(Bird(brain=best_brain))

    cutoff = max(4, int(len(birds) * 0.4))
    top_parents = birds[:cutoff]

    while len(new_pop) < POPULATION_SIZE:
        parent = ranked_select(top_parents, k=2)
        child_brain = copy.deepcopy(parent.brain)
        if adaptive_rate is not None:
            child_brain.mutate(rate=adaptive_rate)
        else:
            child_brain.mutate()
            
        new_pop.append(Bird(brain=child_brain))
    return new_pop