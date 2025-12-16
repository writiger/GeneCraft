import time
import json
from config import ELITE_PERCENT, FITNESS_WEIGHTS, MUTATION_RATE, NUM_GENERATIONS, POPULATION_SIZE
from models.dna import HouseDNA
from fitness.fitness import Fitness
from evolution import run_one_generation

def run_ga():
    """
    Run the full genetic algorithm workflow.
    """
    print("="*40)
    print("======= GA House Generator - Evolution Start =======")
    print("="*40)
    print(f"Population size: {POPULATION_SIZE}, generations: {NUM_GENERATIONS}")
    print(f"Elite percent: {ELITE_PERCENT*100}%, mutation rate: {MUTATION_RATE*100}%")
    print(f"Fitness weights: {FITNESS_WEIGHTS}")
    print("-"*40)

    # 1. initialization
    # create fitness evaluator
    fitness_evaluator = Fitness(weights=FITNESS_WEIGHTS)
    
    # create initial population
    population = [HouseDNA() for _ in range(POPULATION_SIZE)]
    for dna in population:
        dna.randomize()
    
    print("Initial population generated.")

    # track best individual across the entire run
    overall_best_dna = None
    overall_best_score = -float('inf')

    # 2. evolution loop
    start_time = time.time()
    
    # print table header
    print("\n" + "="*50)
    print(f"| {'Gen':^4} | {'Best Score':^15} | {'Avg Score':^15} | {'Time (s)':^8} |")
    print(f"|{'-'*6}|{'-'*17}|{'-'*17}|{'-'*10}|")

    for gen in range(1, NUM_GENERATIONS + 1):
        gen_start_time = time.time()
        
        # run one generation
        population, stats = run_one_generation(
            fitness_evaluator,
            population,
            elite_percent=ELITE_PERCENT,
            mutation_rate=MUTATION_RATE
        )
        
        gen_time = time.time() - gen_start_time

        # update overall best
        if stats['best_score'] > overall_best_score:
            overall_best_score = stats['best_score']
            overall_best_dna = stats['best_dna']

        # print current generation stats
        print(
            f"| {gen:^4} | "
            f"{stats['best_score']:^15.4f} | "
            f"{stats['avg_score']:^15.4f} | "
            f"{gen_time:^8.2f} |"
        )

    total_time = time.time() - start_time
    print(f"|{'-'*6}|{'-'*17}|{'-'*17}|{'-'*10}|")
    print(f"Evolution complete! Total time: {total_time:.2f} seconds")
    print("="*50 + "\n")


    # 3. save results
    # save the best DNA found
    if overall_best_dna:
        overall_best_dna.save('best_house_dna.json')
    
    # save the final generation population
    final_population_dicts = [dna.to_dict() for dna in population]
    with open('final_population.json', 'w', encoding='utf-8') as f:
        json.dump(final_population_dicts, f, indent=4, ensure_ascii=False)
    print(f"Saved {len(population)} final-generation DNAs to final_population.json")


if __name__ == "__main__":
    run_ga()
