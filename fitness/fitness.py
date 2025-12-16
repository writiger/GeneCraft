import sys
import os
import inspect

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from renderer.builder import VoxelHouse
from models.dna import FoundationShape
import config
import numpy as np

class Fitness:
    """
    Evaluate fitness for a VoxelHouse instance.
    Higher score indicates a preferable design.
    """
    def __init__(self, weights=None, expected_rarity=10000):
        """
        Initialize the fitness evaluator.
        :param weights: dict of metric weights. Keys should match metric names
                derived from scoring methods by removing the
                '_evaluate_' prefix (e.g. '_evaluate_usability' -> 'usability').
        :param expected_rarity: expected total material rarity value.
        """
        self.weights = weights if weights is not None else {}
        self.expected_rarity = expected_rarity
        self.scores = {}

        self._build_rarity_map()

        # Dynamically discover all scoring functions starting with "_evaluate_"
        self._scoring_functions = []
        for name, method in inspect.getmembers(self, predicate=inspect.ismethod):
            if name.startswith('_evaluate_'):
            # Derive the metric name from the function name
            # e.g.: '_evaluate_usability' -> 'usability'
                metric_name = name.replace('_evaluate_', '')
                self._scoring_functions.append((metric_name, method))

    def _build_rarity_map(self):
        """
        Build a map from block_id to rarity using lists from config.py.
        """
        self.rarity_map = {}
        # Get all material lists from config
        material_lists = [
            config.FOUNDATION_MATERIALS,
            config.PILLAR_MATERIALS,
            config.WALL_MATERIALS,
            config.ROOF_MATERIALS,
            config.ROOF_EDGE_MATERIALS,
            config.GLASS_MATERIALS,
            config.DOOR_PLACEHOLDERS,
        ]
        
        for mat_list in material_lists:
            for material in mat_list:
                self.rarity_map[material['id']] = material['rarity']

    def evaluate(self, house: VoxelHouse) -> float:
        """
        Evaluate the total fitness score for the given VoxelHouse.
        This automatically calls all discovered scoring functions.

        :param house: VoxelHouse instance
        :return: total fitness as a float
        """
        self.scores.clear() # clear previous scores before each evaluation

        # 1. dynamically invoke all discovered scoring functions
        for metric_name, func in self._scoring_functions:
            self.scores[metric_name] = func(house)

        # 2. compute weighted total (rarity is handled separately)
        total_score = 0
        for key, score in self.scores.items():
            # Use .get(key, 1.0) so missing weights default safely
            total_score += score * self.weights.get(key, 1.0)
        
        return total_score

    # =================================================================
    #           Add custom scoring functions below
    #
    # Any method starting with '_evaluate_' will be discovered and used.
    # Example:
    # def _evaluate_my_metric(self, house: VoxelHouse) -> float:
    #     # ... compute score ...
    #     return score
    # =================================================================

    def _evaluate_space_volume(self, house: VoxelHouse) -> float:
        """
        Compute a normalized space-efficiency score.
        Logic: (interior floor area * wall_height) / total used blocks.
        The score is clamped to [0, 1].
        """
        # 1. extract structure map and wall height
        structure_map = house.structure
        wall_height = house.dna.wall_height

        if wall_height == 0:
            return 0.0

        # 2. compute interior floor area (cells with value 3)
        floor_area = 0
        if structure_map is not None:
            # Use numpy for fast computation
            import numpy as np
            floor_area = np.count_nonzero(np.array(structure_map) == 3)
        
        # 3. compute raw space volume
        volume = floor_area * wall_height
        
        # 4. compute total number of used blocks
        total_blocks = np.count_nonzero(house.grid)

        # 5. calculate normalized score
        if total_blocks == 0:
            return 0.0

        space_efficiency_score = min(1.0, volume / total_blocks)

        return space_efficiency_score

    def _evaluate_shape_bonus(self, house: VoxelHouse) -> float:
        """Award a small bonus if the foundation is L-shaped."""
        if house.dna.shape_type == FoundationShape.L_SHAPE:
            return 0.4
        return 0.0

    def _evaluate_roof_bonus(self, house: VoxelHouse) -> float:
        """Give a bonus proportional to roof slope if roof is gabled."""
        if house.dna.roof_slope > 0:
            return house.dna.roof_slope / 5.0
        return 0.0

    def _calculate_raw_rarity(self, house: VoxelHouse) -> float:
        """
        Compute the raw total rarity sum for materials used in the house.
        """
        total_rarity = 0
        
        # iterate over the 3D grid and sum rarity values
        for block in house.grid.flat:
            if block: # ensure block is not None (air)
                rarity = self.rarity_map.get(block.id, 0)
                total_rarity += rarity

        return float(total_rarity)

    def _evaluate_material_rarity(self, house: VoxelHouse) -> float:
            """
            Evaluate material rarity score using a piecewise function based on raw rarity.

            This score is not included in the total fitness by default but may be
            useful for selection or analysis.

            - Phase 1 (raw_rarity <= TARGET_RARITY): use (x/T)^0.5 to reward increases
                up to the target with diminishing returns.
            - Phase 2 (raw_rarity > TARGET_RARITY): use a linear penalty 1 - 2*(x/T - 1)
                to discourage excessive rarity.
            """
            raw_rarity = self._calculate_raw_rarity(house)
            target_rarity = float(config.TARGET_RARITY)

            if target_rarity <= 0:
                return 1.0 if raw_rarity == 0 else 0.0

            normalized_rarity = raw_rarity / target_rarity

            if normalized_rarity <= 1.0:
                # Phase 1: increasing with diminishing returns
                score = normalized_rarity ** 0.5
            else:
                # Phase 2: beyond target rarity, apply linear penalty (slope -2)
                score = 1.0 - 2.0 * (normalized_rarity - 1.0)

            # Ensure non-negative score since fitness is typically non-negative
            return max(0.0, score)