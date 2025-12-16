import random
import math
from models.dna import HouseDNA
from renderer.builder import VoxelHouse

def run_one_generation(fitness_evaluator, population: list[HouseDNA], elite_percent=0.02, mutation_rate=0.05):
    """
    Run one generation of the genetic algorithm for a given population.

    This performs evaluation, selection, crossover and mutation.

    :param fitness_evaluator: instance of the Fitness class used to evaluate DNA.
    :param population: list of HouseDNA objects representing the current generation.
    :param elite_percent: fraction of top individuals preserved by elitism.
    :param mutation_rate: fraction of newly generated individuals to mutate.
    :return: tuple (next_generation, stats) where next_generation is a list of DNA
             for the next generation and stats is a dict with generation metrics.
    """
    population_size = len(population)

    # 1. Evaluate fitness for every DNA in the population
    evaluated_population = []
    for i, dna in enumerate(population):
        # Use \r for single-line progress updates
        print(f"\rEvaluating: {i+1}/{population_size}", end="")
        house = VoxelHouse(dna)
        score = fitness_evaluator.evaluate(house)
        evaluated_population.append({'dna': dna, 'score': score})
    print("\r" + " " * 30 + "\r", end="") # clear progress line

    # 2. Sort by fitness score (descending)
    evaluated_population.sort(key=lambda x: x['score'], reverse=True)

    # 3. Elitism: preserve top individuals
    elite_count = math.ceil(population_size * elite_percent)
    next_generation = [item['dna'] for item in evaluated_population[:elite_count]]
    
    # 4. Roulette wheel selection and crossover
    min_score = evaluated_population[-1]['score']
    score_offset = -min_score if min_score < 0 else 0
    total_fitness = sum(item['score'] + score_offset for item in evaluated_population)
    
    def select_one_parent():
        if total_fitness <= 0:
            return random.choice(evaluated_population)['dna']
        
        pick = random.uniform(0, total_fitness)
        current = 0
        for item in evaluated_population:
            current += item['score'] + score_offset
            if current > pick:
                return item['dna']
        return evaluated_population[-1]['dna']

    # --- Generate offspring ---
    num_to_generate = population_size - elite_count
    children = []
    if num_to_generate > 0:
        for _ in range(num_to_generate):
            parent1 = select_one_parent()
            parent2 = select_one_parent()
            child_dna = HouseDNA.crossover(parent1, parent2)
            children.append(child_dna)

    # 5. Mutation
    num_to_mutate = math.ceil(population_size * mutation_rate)
    num_to_mutate = min(num_to_mutate, len(children))

    if num_to_mutate > 0:
        mutation_candidates = random.sample(children, num_to_mutate)
        for dna_to_mutate in mutation_candidates:
            dna_to_mutate.mutate()
            
    next_generation.extend(children)

    # 6. Prepare statistics to return
    scores = [item['score'] for item in evaluated_population]
    stats = {
        'best_dna': evaluated_population[0]['dna'],
        'best_score': scores[0],
        'avg_score': sum(scores) / population_size,
        'min_score': scores[-1],
    }
    
    return next_generation, stats
