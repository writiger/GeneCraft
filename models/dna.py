import random
from enum import Enum
import json

import config

class FoundationShape(Enum):
    RECTANGLE = 0
    L_SHAPE = 1

# === Window type enumeration ===
class WindowType(Enum):
    SMALL_GRID = 0  # small grid windows (traditional)
    LARGE_PANE = 1  # large glass pane (modern)

class HouseDNA:
    def __init__(self):
        # === 1. geometric dimensions ===
        self.width = 13   # X axis
        self.depth = 11   # Z axis
        self.wall_height = 5 # Y axis
        
        # === 2. foundation shape ===
        self.shape_type = FoundationShape.L_SHAPE
        self.cut_w = 5
        self.cut_d = 5

        # === 3. material IDs (materials stored in DNA) ===
        self.mat_foundation = config.COBBLESTONE  # 4
        self.mat_pillar = config.STONE_BRICKS     # 98
        self.mat_wall = config.PLANKS             # 5
        self.mat_glass = config.GLASS             # 20 (or config.GLASS_PANE)
        self.mat_roof = config.PLANKS             # 5, main roof
        self.mat_roof_edge = config.STAIRS_WOOD     # 53, roof edge
        self.mat_roof_fill = config.PLANKS        # 5
        self.mat_door_placeholder = config.DOOR_WOOD # 64

        # === 4. door & window parameters ===
        self.door_facing = 'S' # door facing: N, S, W, E (note: simplified logic currently uses N)
        
        # common window parameters
        self.window_type = WindowType.SMALL_GRID # default window type
        self.win_y = 2          # window base height
        self.win_h = 2          # window height
        
        # Type A: Small Grid specific
        self.win_spacing = 3    # spacing between small grid windows
        
        # Type B: Large Pane specific
        self.win_margin = 1     # margin from pillars

        # === 5. roof parameters ===
        self.roof_slope = 1 # 0=flat, >0=gabled
        self.roof_axis = 'X'    # roof ridge axis ('X' or 'Z')

    def validate(self):
        """Ensure DNA attributes are consistent (useful after crossover)."""
        # 1. Validate L-shape cut dimensions
        if self.shape_type == FoundationShape.L_SHAPE:
            # If cut_w or cut_d are invalid (e.g. inherited 0 from a rectangle parent)
            # recompute them to be within valid bounds.
            if not (0 < self.cut_w < self.width):
                self.cut_w = int(self.width * 0.4)
            if not (0 < self.cut_d < self.depth):
                self.cut_d = int(self.depth * 0.4)
        else:
            # rectangle should not have cut corners
            self.cut_w = 0
            self.cut_d = 0

        # 2. Validate window height
        max_h = max(1, self.wall_height - self.win_y - 1)
        if self.win_h > max_h or self.win_h <= 0:
            self.win_h = max(1, max_h)

        # Return self to allow chaining (not used here)
        return self

    def randomize(self):
        """Randomize DNA parameters to generate varied houses."""
        # dimensions
        self.width = random.randint(10, 15)
        self.depth = random.randint(10, 15)
        self.wall_height = random.randint(4, 6)
        
        # shape
        self.shape_type = random.choice(list(FoundationShape))
        if self.shape_type == FoundationShape.L_SHAPE:
            self.cut_w = int(self.width * 0.4)
            self.cut_d = int(self.depth * 0.4)
        else:
            self.cut_w = 0
            self.cut_d = 0
            
        # door
        self.door_facing = random.choice(['N', 'S', 'W', 'E'])
        
        # roof
        self.roof_slope = random.randint(0, 2) # 0=flat, 1=gentle, 2=steep
        self.roof_axis = random.choice(['X', 'Z'])

        # window randomization
        self.window_type = random.choice(list(WindowType))
        self.win_y = random.randint(1, 2)
        # compute window height safely so it does not exceed wall height
        # (wall_height - start_height - 1 top buffer)
        max_h = max(1, self.wall_height - self.win_y - 1)
        self.win_h = random.randint(1, max_h)

        if self.window_type == WindowType.SMALL_GRID:
            self.win_spacing = random.randint(2, 4)
        else:
            self.win_margin = 1 # large panes usually keep 1-block margin

        # --- randomize materials ---
        # pick random entries from the material lists in config.py and use their 'id'
        self.mat_foundation = random.choice(config.FOUNDATION_MATERIALS)['id']
        self.mat_pillar = random.choice(config.PILLAR_MATERIALS)['id']
        self.mat_wall = random.choice(config.WALL_MATERIALS)['id']
        self.mat_roof = random.choice(config.ROOF_MATERIALS)['id']
        self.mat_roof_edge = random.choice(config.ROOF_EDGE_MATERIALS)['id']
        self.mat_glass = random.choice(config.GLASS_MATERIALS)['id']
        self.mat_door_placeholder = random.choice(config.DOOR_PLACEHOLDERS)['id']

        # Note: self.mat_roof_fill is not randomized for now because builder does not use it
        self.mat_roof_fill = self.mat_wall # default to wall material

    @staticmethod
    def crossover(dna1, dna2):
        """
        Perform uniform crossover between two parent DNAs to produce a child.
        For each attribute, randomly inherit the value from one of the parents.
        """
        child_dna = HouseDNA()
        
        # Dynamically get inheritable attributes (non-callable, non-private)
        # For simplicity, iterate directly over __dict__ keys
        for attr in dna1.__dict__.keys():
            # randomly choose a parent
            parent_choice = random.choice([dna1, dna2])
            # inherit the attribute value from the chosen parent
            setattr(child_dna, attr, getattr(parent_choice, attr))
            
        # validate the child before returning to ensure consistent state
        return child_dna.validate()

    def mutate(self):
        """
        Mutate the DNA. Each gene has a small chance to change randomly.
        This maintains exploration ability for the genetic algorithm.
        """
        # define mutatable genes and their randomizers
        mutatable_genes = {
            'width': lambda: random.randint(10, 15),
            'depth': lambda: random.randint(10, 15),
            'wall_height': lambda: random.randint(4, 6),
            'shape_type': lambda: random.choice(list(FoundationShape)),
            'door_facing': lambda: random.choice(['N', 'S', 'W', 'E']),
            'roof_slope': lambda: random.randint(0, 2),
            'roof_axis': lambda: random.choice(['X', 'Z']),
            'window_type': lambda: random.choice(list(WindowType)),
            'win_y': lambda: random.randint(1, 2),
            'win_h': lambda: random.randint(1, max(1, self.wall_height - self.win_y - 1)),
            'win_spacing': lambda: random.randint(2, 4),
            'mat_foundation': lambda: random.choice(config.FOUNDATION_MATERIALS)['id'],
            'mat_pillar': lambda: random.choice(config.PILLAR_MATERIALS)['id'],
            'mat_wall': lambda: random.choice(config.WALL_MATERIALS)['id'],
            'mat_roof': lambda: random.choice(config.ROOF_MATERIALS)['id'],
            'mat_roof_edge': lambda: random.choice(config.ROOF_EDGE_MATERIALS)['id'],
            'mat_glass': lambda: random.choice(config.GLASS_MATERIALS)['id'],
            'mat_door_placeholder': lambda: random.choice(config.DOOR_PLACEHOLDERS)['id'],
        }

        num_genes = len(mutatable_genes)
        if num_genes == 0:
            return

        mutation_probability = 1.0 / num_genes
        genes_mutated = set()

        # Apply mutation probability to each gene
        for gene, randomizer in mutatable_genes.items():
            if random.random() < mutation_probability:
                setattr(self, gene, randomizer())
                genes_mutated.add(gene)

        # --- follow-up consistency adjustments ---
        # 1. if shape, width or depth changed, recompute L-shape cut dimensions
        if any(g in genes_mutated for g in ['shape_type', 'width', 'depth']):
            if self.shape_type == FoundationShape.L_SHAPE:
                self.cut_w = int(self.width * 0.4)
                self.cut_d = int(self.depth * 0.4)
            else:
                self.cut_w = 0
                self.cut_d = 0
        
        # 2. if wall_height, win_y or win_h changed, ensure window height is valid
        if any(g in genes_mutated for g in ['wall_height', 'win_y', 'win_h']):
            max_win_h = max(1, self.wall_height - self.win_y - 1)
            if self.win_h > max_win_h:
                self.win_h = random.randint(1, max_win_h)

        # 3. if window type changed, update related spacing/margin parameters
        if 'window_type' in genes_mutated:
            if self.window_type == WindowType.SMALL_GRID:
                self.win_spacing = random.randint(2, 4)
            else: # LARGE_PANE
                self.win_margin = 1


    def to_dict(self):
        """Serialize DNA to a dictionary."""
        return {
            'width': self.width,
            'depth': self.depth,
            'wall_height': self.wall_height,
            'shape_type': self.shape_type.name,
            'cut_w': self.cut_w,
            'cut_d': self.cut_d,
            'mat_foundation': self.mat_foundation,
            'mat_pillar': self.mat_pillar,
            'mat_wall': self.mat_wall,
            'mat_glass': self.mat_glass,
            'mat_roof': self.mat_roof,
            'mat_roof_edge': self.mat_roof_edge,
            'mat_roof_fill': self.mat_roof_fill,
            'mat_door_placeholder': self.mat_door_placeholder,
            'door_facing': self.door_facing,
            'window_type': self.window_type.name,
            'win_y': self.win_y,
            'win_h': self.win_h,
            'win_spacing': self.win_spacing,
            'win_margin': self.win_margin,
            'roof_slope': self.roof_slope,
            'roof_axis': self.roof_axis,
        }

    def save(self, file_path):
        """Save the current DNA object to a JSON file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=4, ensure_ascii=False)
        print(f"DNA has been saved to {file_path}")

    @classmethod
    def from_dict(cls, data):
        """Create a new instance from a dictionary of DNA attributes."""
        dna = cls()
        
        # Assign attributes one by one and handle enum types
        dna.width = data.get('width', dna.width)
        dna.depth = data.get('depth', dna.depth)
        dna.wall_height = data.get('wall_height', dna.wall_height)
        dna.shape_type = FoundationShape[data.get('shape_type', dna.shape_type.name)]
        dna.cut_w = data.get('cut_w', dna.cut_w)
        dna.cut_d = data.get('cut_d', dna.cut_d)
        
        dna.mat_foundation = data.get('mat_foundation', dna.mat_foundation)
        dna.mat_pillar = data.get('mat_pillar', dna.mat_pillar)
        dna.mat_wall = data.get('mat_wall', dna.mat_wall)
        dna.mat_glass = data.get('mat_glass', dna.mat_glass)
        dna.mat_roof = data.get('mat_roof', dna.mat_roof)
        dna.mat_roof_edge = data.get('mat_roof_edge', dna.mat_roof_fill)
        dna.mat_roof_fill = data.get('mat_roof_fill', dna.mat_roof_fill)
        dna.mat_door_placeholder = data.get('mat_door_placeholder', dna.mat_door_placeholder)
        
        dna.door_facing = data.get('door_facing', dna.door_facing)
        dna.window_type = WindowType[data.get('window_type', dna.window_type.name)]
        dna.win_y = data.get('win_y', dna.win_y)
        dna.win_h = data.get('win_h', dna.win_h)
        dna.win_spacing = data.get('win_spacing', dna.win_spacing)
        dna.win_margin = data.get('win_margin', dna.win_margin)
        
        dna.roof_slope = data.get('roof_slope', dna.roof_slope)
        dna.roof_axis = data.get('roof_axis', dna.roof_axis)
        
        return dna

    @classmethod
    def load(cls, file_path):
        """Load DNA from a JSON file and return a new HouseDNA instance."""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"DNA has been loaded from {file_path}")
        return cls.from_dict(data)