# GeneCraft 

This project is an experimental implementation of Procedural Content Generation (PCG) using a Genetic Algorithm (GA) to generate houses for Minecraft Java Edition.

The algorithm evolves house blueprints (DNA) using simulated natural selection to optimize designs according to configurable fitness criteria such as space utilization, structural complexity, and material composition.

## Key Features

- **Flexible house DNA**:
  - **Geometric dimensions**: width, depth and height are all variable.
  - **Foundation shapes**: supports `RECTANGLE` and `L_SHAPE` bases.
  - **Roof styles**: supports `flat` and various-pitch `gable` roofs.
  - **Door/window layout**: door orientation, window types (arrays of small windows or large glass panes), heights and spacing are evolvable genes.
  - **Material combinations**: foundation, walls, columns, roof and other parts can be drawn from a preset material library and mutated.

- **Complete genetic algorithm flow**:
  - **Evaluation**: a flexible fitness function (`fitness/fitness.py`) scores each design.
  - **Selection**: roulette-wheel selection with elitism ensures top individuals carry over.
  - **Crossover**: uniform crossover lets offspring inherit gene segments from both parents.
  - **Mutation**: random mutations introduce diversity to avoid premature convergence.

## Environment Requirements

1. Minecraft Java Edition running client-side.
2. A Spigot or Paper server (recommended) to host the world and enable plugin support.
3. RaspberryJuice plugin installed on the Minecraft server to allow Python-game communication: https://dev.bukkit.org/projects/raspberryjuice
4. Development used Minecraft 1.16.5 + raspberryjuice-1.11.jar.

## Installation

1. Clone the repository:

```bash
git clone <https://github.com/writiger/GeneCraft>
cd GeneCraft
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

3. Install dependencies (`numpy` and `mcpi`):

```bash
pip install -r requirements.txt
```

## Usage

### 1. Run the evolutionary algorithm

Start the evolution with:

```bash
python run_evolution.py
```

- The console shows a live table with each generation's best and average fitness.
- After the run (default 50 generations), two files are produced:
  - `best_house_dna.json`: DNA of the single best-scoring house found.
  - `final_population.json`: DNA list of all individuals in the final generation.

### 2. Build a house in Minecraft

Use the `tools/show.py` script to construct a house defined by a `.json` file in the running Minecraft world.

- **Build the best house** (default):

```bash
python tools/show.py best_house_dna.json
```

- **Build a house from the final population**:
  Use `-i` or `--index` to pick an individual from `final_population.json`.

```bash
python tools/show.py --index 5
# or
python tools/show.py -i 5
```

- Precondition: Enter your Minecraft world before running the script; the tool will clear and build near the player.

## Customization & Extension

### Adjust evolution parameters

Edit `config.py` to change:

- `POPULATION_SIZE`: population size
- `NUM_GENERATIONS`: number of generations
- `ELITE_PERCENT`: proportion of elites preserved
- `MUTATION_RATE`: mutation probability
- `FITNESS_WEIGHTS`: crucial dictionary controlling fitness components and evolution direction

Increasing the weight for `space_volume`, for example, favors designs with higher usable volume.

### Add new fitness metrics

To add a new evaluation metric (e.g., symmetry or backyard presence):

1. Open `fitness/fitness.py`.
2. Add a method in the `Fitness` class whose name starts with `_evaluate_`, for example `_evaluate_symmetry`.
3. Implement the scoring logic and return a float score.
4. Add the metric key (without the `_evaluate_` prefix, e.g., `symmetry`) to the `FITNESS_WEIGHTS` dictionary in `run_evolution.py`.

## Project Structure

```
.
├── config.py             # configuration (block IDs, material libraries, rarities)
├── evolution.py          # GA core logic (run a single generation)
├── run_evolution.py      # Main script: runs the full GA process
├── requirements.txt      # Python dependencies
├── README_CN.md          # Chinese README (source)
│
├── fitness/
│   └── fitness.py        # fitness function definitions
│
├── models/
│   └── dna.py            # House DNA definition
│
├── renderer/
│   ├── builder.py        # Convert DNA into voxel model (VoxelHouse)
│   └── mc_builder.py     # Build voxel model into Minecraft
│
└── tools/
    ├── show.py           # Tool: display/build a DNA design in MC
    └── clear.py          # Tool: clear building area in MC
```

Enjoy experimenting — feel free to tweak fitness weights and materials to guide the evolution toward the types of houses you want to see in Minecraft.
## Result
### Inital Population

<img src="./readme.assets/LF.png" width="300">
<img src="./readme.assets/LG.png" width="300">
<img src="./readme.assets/RF.png" width="300">
<img src="./readme.assets/RG.png" width="300">

### Best House
<img src="./readme.assets/best.png" width="300">

