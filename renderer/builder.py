import numpy as np
import config
from models.dna import FoundationShape, WindowType

# ================= 1. Define Block class (basic unit) =================

class Block:
    """
    Represents a single Minecraft block entity.
    Stores coordinates, block ID and optional metadata.
    """
    def __init__(self, x, y, z, block_id, data=0):
        self.x = x
        self.y = y
        self.z = z
        self.id = block_id
        self.data = data # metadata: controls orientation, state, color, etc.

    def __repr__(self):
        return f"Block(ID={self.id}:{self.data} @ {self.x},{self.y},{self.z})"


# ================= 2. VoxelHouse (container) implementation =================

def calculate_roof_height(dna):
    """
    Calculate theoretical roof height (delta on Y axis) from DNA attributes.
    """
    # 1. Flat roof: fixed height 1
    if dna.roof_slope == 0:
        return 1

    # 2. Gable roof: height depends on span and slope
    span = 0
    
    # If ridge runs along X (east-west), slope is applied along Z (north-south).
    # Therefore span is Depth.
    if dna.roof_axis == 'X':
        span = dna.depth
        
    # If ridge runs along Z (north-south), slope is applied along X (east-west).
    # Therefore span is Width.
    else: # axis == 'Z'
        span = dna.width

    # Formula: (span / 2) * slope
    # int() rounds down; use math.ceil() to round up if desired
    height = int((span / 2) * dna.roof_slope)
    
    return height

class VoxelHouse:
    def __init__(self, dna):
        roof_h = calculate_roof_height(dna)
        self.dna = dna
            
        # total_height = wall_height + roof_height + padding(1)
        total_height = dna.wall_height + roof_h + 1
        self.width = dna.width + config.PADDING * 2
        self.height = total_height
        self.depth = dna.depth + config.PADDING * 2

        # initialize grid: use object dtype to store Block instances
        # default is None (represents AIR)
        self.grid = np.empty((self.width, self.height, self.depth), dtype=object)

        self.load_dna()


    def set_block(self, x, y, z, block_id, data=0):
        """Place a block; supports metadata."""
        if 0 <= x < self.width and 0 <= y < self.height and 0 <= z < self.depth:
            # create a Block object and store it
            self.grid[x, y, z] = Block(x, y, z, block_id, data)
            
    def get_block(self, x, y, z):
        """
        Return block ID at the given coordinates (keeps compatibility with
        the previous builder logic). If the cell is None, return AIR (0).
        """
        if 0 <= x < self.width and 0 <= y < self.height and 0 <= z < self.depth:
            blk = self.grid[x, y, z]
            return blk.id if blk is not None else config.AIR
        return config.AIR

    def get_block_data(self, x, y, z):
        """Return block metadata at the given coordinates."""
        if 0 <= x < self.width and 0 <= y < self.height and 0 <= z < self.depth:
            blk = self.grid[x, y, z]
            return blk.data if blk is not None else 0
        return 0

    def _create_structure_2d(self):
        """
        Compute a top-down footprint from DNA geometry and store it in
        `self.structure`.
        """
        padding = config.PADDING
        dna = self.dna
        w = dna.width
        d = dna.depth
        
        # 1. build shape mask (static for given DNA)
        mask = [[False for _ in range(d)] for _ in range(w)]
        for x in range(w):
            for z in range(d):
                is_building = True
                if dna.shape_type.name == 'L_SHAPE':
                    # L-shape cut logic (remove top-right corner)
                    if x >= (w - dna.cut_w) and z < dna.cut_d:
                        is_building = False
                mask[x][z] = is_building

        # 2. generate structure map (initialize with 0)
        structure_map = [[0 for _ in range(self.depth)] for _ in range(self.width)]

        # --- compute pillar coordinates (works for rectangle and L-shape) ---
        pillar_coords = set()
        
        # --- default four corners (both shapes start from these points) ---
        
        # default corner pillars
        if mask[0][0]: pillar_coords.add((0, 0))
        # top-right (if not cut)
        if mask[w - 1][0]: pillar_coords.add((w - 1, 0))
        # bottom-left
        if mask[0][d - 1]: pillar_coords.add((0, d - 1))
        # bottom-right
        if mask[w - 1][d - 1]: pillar_coords.add((w - 1, d - 1))
        
        # --- L-shape specific corner points (outer and inner corners) ---
        if dna.shape_type.name == 'L_SHAPE':
            cut_x_start = w - dna.cut_w
            cut_z_end = dna.cut_d
            
            # 5. top outer corner (X = cut_x_start - 1, Z = 0)
            if mask[cut_x_start - 1][0]:
                pillar_coords.add((cut_x_start - 1, 0))
            
            # 6. right outer corner (X = w - 1, Z = cut_z_end)
            if mask[w - 1][cut_z_end]:
                pillar_coords.add((w - 1, cut_z_end))
                
            # 7 & 8. inner concave corners (both treated as pillars)
            # 7. (X = cut_x_start - 1, Z = cut_z_end)
            if mask[cut_x_start - 1][cut_z_end]:
                pillar_coords.add((cut_x_start - 1, cut_z_end)) 
            
            # 8. (X = cut_x_start, Z = cut_z_end - 1)
            if mask[cut_x_start][cut_z_end - 1]:
                pillar_coords.add((cut_x_start, cut_z_end - 1))


        # 3. iterate and fill structure map
        for x in range(w):
            for z in range(d):
                if not mask[x][z]: continue

                vx, vz = x + padding, z + padding
                
                # --- Core check: pillar (highest priority) ---
                
                # Check whether the current point is in the predefined pillar set
                if (x, z) in pillar_coords:
                    structure_map[vx][vz] = 2 # pillar
                    continue # pillar handled, move to next cell

                # --- Wall vs floor ---
                
                # check four neighbors (True/False)
                has_east = (x + 1 < w) and mask[x + 1][z]
                has_west = (x - 1 >= 0) and mask[x - 1][z]
                has_south = (z + 1 < d) and mask[x][z + 1]
                has_north = (z - 1 >= 0) and mask[x][z - 1]
                
                neighbor_count = has_east + has_west + has_south + has_north

                if neighbor_count == 4:
                    structure_map[vx][vz] = 3  # interior floor
                else:
                    structure_map[vx][vz] = 1  # wall (all remaining edges)

        self.structure = structure_map

    def _create_roof_outline(self):
        """
        Create a roof outline by expanding the footprint by one block.
        The result is stored in `self.roof`.
        """
        roof_map = [[0 for _ in range(self.depth)] for _ in range(self.width)]
        
        for x in range(self.width):
            for z in range(self.depth):
                # If the current position is part of the building
                if self.structure[x][z] > 0:
                    # Its surrounding 3x3 area should be covered by the roof
                    for i in range(-1, 2):
                        for j in range(-1, 2):
                            nx, nz = x + i, z + j
                            # Ensure coordinates are within bounds
                            if 0 <= nx < self.width and 0 <= nz < self.depth:
                                roof_map[nx][nz] = 1 # mark as roof area
                                
        self.roof = roof_map

    # ==================================================================
    #                      Main build orchestration
    # ==================================================================

    def load_dna(self):
        """
        Orchestrate building the house from DNA by invoking individual
        construction modules in sequence.
        """
        # print("[DEBUG] starting DNA load...")
        # 1. Generate the 2D blueprint needed for building
        self._create_structure_2d()
        self._create_roof_outline()
        
        # Retrieve core information from self
        structure_map = self.structure
        
        # 2. execute build steps in order
        self._build_foundation(structure_map)
        self._build_pillars(structure_map)
        self._build_walls(structure_map)
        self._create_door(structure_map)
        self._create_windows(structure_map)
        self._build_roof() # Roof uses self.roof; structure_map not required
        
        # print("[DEBUG] DNA load complete.")
        return self

    # ==================================================================
    #                      Building modules
    # ==================================================================

    def _build_foundation(self, structure_map):
        """Step 1: lay foundation (Y = 0)"""
        foundation_count = 0
        for x in range(self.width):
            for z in range(self.depth):
                cell_type = structure_map[x][z]
                if cell_type in [1, 3]: # wall or interior floor
                    self.set_block(x, 0, z, self.dna.mat_foundation)
                    foundation_count += 1
        # print(f"[DEBUG] Step 1: foundation placed, {foundation_count} blocks.")

    def _build_pillars(self, structure_map):
        """Step 2: build pillars (from Y=0 to wall_height)"""
        pillar_count = 0
        for y in range(0, self.dna.wall_height + 1):
            for x in range(self.width):
                for z in range(self.depth):
                    if structure_map[x][z] == 2: # pillar
                        self.set_block(x, y, z, self.dna.mat_pillar)
                        pillar_count += 1
        # print(f"[DEBUG] Step 2: pillars built, {pillar_count} blocks.")

    def _build_walls(self, structure_map):
        """Step 3: build walls (from Y=1 to wall_height)"""
        wall_count = 0
        for y in range(1, self.dna.wall_height + 1):
            for x in range(self.width):
                for z in range(self.depth):
                    if structure_map[x][z] == 1: # wall
                        self.set_block(x, y, z, self.dna.mat_wall)
                        wall_count += 1
        # print(f"[DEBUG] Step 3: walls built, {wall_count} blocks.")

    def _create_door(self, structure_map):
        """Step 4: door opening (simplified: centered on north wall)"""
        padding = config.PADDING
        door_coords = None
        
        # 1. find wall cells on the north side
        north_wall_segment = []
        for x in range(padding, self.width - padding):
            if structure_map[x][padding] == 1:
                north_wall_segment.append(x)
        
        # 2. choose center point
        if north_wall_segment:
            center_x = north_wall_segment[len(north_wall_segment) // 2]
            center_z = padding
            if structure_map[center_x][center_z] == 1:
                door_coords = (center_x, center_z)
        
        # 3. clear the door opening and place a placeholder
        door_count = 0
        if door_coords:
            x, z = door_coords
            self.set_block(x, 1, z, config.AIR) 
            self.set_block(x, 2, z, config.AIR) 
            self.set_block(x, 1, z, self.dna.mat_door_placeholder)
            door_count = 1
        
        # print(f"[DEBUG] Step 4: door openings created, {door_count} total.")

    def _is_next_to_pillar(self, cx, cz, structure_map):
        """Helper: check whether (cx, cz) is adjacent to a pillar"""
        neighbors = [(cx+1, cz), (cx-1, cz), (cx, cz+1), (cx, cz-1)]
        for nx, nz in neighbors:
            if 0 <= nx < self.width and 0 <= nz < self.depth:
                if structure_map[nx][nz] == 2: # 2 is pillar
                    return True
        return False

    def _create_windows(self, structure_map):
        """Step 5: windows (two modes)"""
        # print(f"[DEBUG] building windows, type: {self.dna.window_type.name}")
        dna = self.dna
        win_y_start, win_y_end = dna.win_y, dna.win_y + dna.win_h
        window_count = 0

        for x in range(self.width):
            for z in range(self.depth):
                if structure_map[x][z] != 1: continue

                place_window = False
                # Decide whether to place a window based on window type
                if dna.window_type == WindowType.SMALL_GRID:
                    if (x + z) % dna.win_spacing == 0 and not self._is_next_to_pillar(x, z, structure_map):
                        place_window = True
                elif dna.window_type == WindowType.LARGE_PANE:
                    if not self._is_next_to_pillar(x, z, structure_map):
                        place_window = True
                
                # Execute window placement
                if place_window:
                    for y in range(win_y_start, win_y_end):
                        # Do not overwrite door placeholder
                        if self.get_block(x, y, z) == dna.mat_wall:
                            self.set_block(x, y, z, dna.mat_glass)
                            window_count += 1
                                    
        # print(f"[DEBUG] Step 5: windows placed, {window_count} glass blocks.")

    def _get_edge_direction(self, x, z):
        """
        Determine the edge direction for a roof outline point (x, z).
        Minecraft stair facing: 0:East, 1:West, 2:South, 3:North
        Returns one of 'E', 'W', 'S', 'N', or None.
        """
        is_roof = self.roof[x][z] == 1
        if not is_roof:
            return None

        # Check whether neighbors in four directions are within the roof outline
        has_n = z > 0 and self.roof[x][z - 1] == 1
        has_s = z < self.depth - 1 and self.roof[x][z + 1] == 1
        has_w = x > 0 and self.roof[x - 1][z] == 1
        has_e = x < self.width - 1 and self.roof[x + 1][z] == 1

        # --- Straight edges (with concave corner checks) ---
        if has_n and has_s and has_w and not has_e: # Looks like an East edge
            # Check if it's actually an inner corner edge
            if (z > 0 and x < self.width - 1 and self.roof[x + 1][z - 1] == 1) or \
               (z < self.depth - 1 and x < self.width - 1 and self.roof[x + 1][z + 1] == 1):
                return None # This is an inner corner, treat as interior
            return 'E'
        if has_n and has_s and not has_w and has_e: # Looks like a West edge
            if (z > 0 and x > 0 and self.roof[x - 1][z - 1] == 1) or \
               (z < self.depth - 1 and x > 0 and self.roof[x - 1][z + 1] == 1):
                return None # This is an inner corner
            return 'W'
        if not has_n and has_s and has_w and has_e: # Looks like a North edge
            if (x > 0 and z > 0 and self.roof[x - 1][z - 1] == 1) or \
               (x < self.width - 1 and z > 0 and self.roof[x + 1][z - 1] == 1):
                return None # This is an inner corner
            return 'N'
        if has_n and not has_s and has_w and has_e: # Looks like a South edge
            if (x > 0 and z < self.depth - 1 and self.roof[x - 1][z + 1] == 1) or \
               (x < self.width - 1 and z < self.depth - 1 and self.roof[x + 1][z + 1] == 1):
                return None # This is an inner corner
            return 'S'

        # --- Corners ---
        # Prefer stairs aligned with north-south walls
        if not has_n and not has_w and has_s and has_e: # northwest corner
            return 'N'
        if not has_n and not has_e and has_s and has_w: # northeast corner
            return 'N'
        if not has_s and not has_w and has_n and has_e: # southwest corner
            return 'S'
        if not has_s and not has_e and has_n and has_w: # southeast corner
            return 'S'

        return None # interior block or other complex case

    def _build_roof(self):
        """Step 6: roof placement (main dispatcher)"""
        if self.dna.roof_slope == 0:
            # print("[DEBUG] building roof: flat...")
            self._build_flat_roof_with_stairs()
        else: # gabled roof
            if self.dna.shape_type == FoundationShape.L_SHAPE:
                # print("[DEBUG] building roof: L-shaped gable...")
                self._build_gable_roof_L_shape()
            else:
                # print("[DEBUG] building roof: rectangular gable...")
                self._build_gable_roof_simple()

    def _build_flat_roof_with_stairs(self):
        """Build a flat roof with stair edging."""
        roof_y = self.dna.wall_height + 1
        roof_count = 0
        
        stair_material = self.dna.mat_roof_edge
        # --- Fix: based on user feedback, swap E/W and S/N values ---
        stair_directions = {'E': 1, 'W': 0, 'S': 3, 'N': 2}

        for x in range(self.width):
            for z in range(self.depth):
                if self.roof[x][z] == 1:
                    direction = self._get_edge_direction(x, z)
                    
                    # If it's an edge, place a stair
                    if direction and direction in stair_directions:
                        stair_data = stair_directions[direction]
                        self.set_block(x, roof_y, z, stair_material, stair_data)
                    # Otherwise, place a regular roof block
                    else:
                        self.set_block(x, roof_y, z, self.dna.mat_roof)
                    
                    roof_count += 1
                    
        # print(f"[DEBUG] Step 6: flat roof placed, {roof_count} blocks.")

    def _build_gable_roof_simple(self):
        """Build a gable roof for rectangular foundations."""
        dna = self.dna
        roof_coords = [(x, z) for x in range(self.width) for z in range(self.depth) if self.roof[x][z] == 1]
        if not roof_coords:
            # print("[WARNING] Roof outline is empty, skipping gable roof construction.")
            return

        self._build_one_gable_wing(roof_coords, dna.roof_axis)
        # print(f"[DEBUG] Step 6: rectangular gable roof placed.")

    def _build_one_gable_wing(self, wing_coords, axis):
        """Builds a gable roof volume for a set of coordinates using a two-pass method."""
        dna = self.dna
        roof_base_y = dna.wall_height + 1
        slope = dna.roof_slope
        if slope == 0: return

        roof_material = dna.mat_roof
        stair_material = dna.mat_roof_edge
        use_stairs = slope >= 1

        if not wing_coords: return

        min_x = min((c[0] for c in wing_coords), default=0)
        max_x = max((c[0] for c in wing_coords), default=0)
        min_z = min((c[1] for c in wing_coords), default=0)
        max_z = max((c[1] for c in wing_coords), default=0)

        span = (max_z - min_z) if axis == 'X' else (max_x - min_x)
        roof_height = int((span / 2) * slope) if span > 0 else 0

        # Pass 1: Build the solid roof mass.
        for y_offset in range(roof_height + 1):
            current_y = roof_base_y + y_offset
            inward_shift = int(y_offset / slope)
            for x, z in wing_coords:
                is_part = False
                if axis == 'X':
                    if (z - min_z) >= inward_shift and (max_z - z) >= inward_shift:
                        is_part = True
                else: # 'Z'
                    if (x - min_x) >= inward_shift and (max_x - x) >= inward_shift:
                        is_part = True
                if is_part:
                    self.set_block(x, current_y, z, roof_material)

        # Pass 2: Replace surface blocks with stairs.
        if use_stairs:
            for y in range(roof_base_y, roof_base_y + roof_height + 1):
                y_offset = y - roof_base_y
                next_layer_inward_shift = int((y_offset + 1) / slope)
                
                for x, z in wing_coords:
                    if self.get_block(x, y, z) != roof_material:
                        continue

                    is_surface = False
                    is_ridge = False
                    side = None
                    
                    if axis == 'X': # Sloping Z
                        dist_n, dist_s = z - min_z, max_z - z
                        if abs(dist_n - dist_s) <= 1: is_ridge = True
                        
                        if min(dist_n, dist_s) < next_layer_inward_shift:
                            is_surface = True
                            side = 'S' if dist_n > dist_s else 'N'
                    else: # Sloping X
                        dist_w, dist_e = x - min_x, max_x - x
                        if abs(dist_w - dist_e) <= 1: is_ridge = True

                        if min(dist_w, dist_e) < next_layer_inward_shift:
                            is_surface = True
                            side = 'E' if dist_w > dist_e else 'W'
                    
                    if is_surface:
                        stair_data = 0
                        if side == 'N': stair_data = 2 # Ascend South
                        elif side == 'S': stair_data = 3 # Ascend North
                        elif side == 'W': stair_data = 0 # Ascend East
                        elif side == 'E': stair_data = 1 # Ascend West
                        self.set_block(x, y, z, stair_material, stair_data)

    def _build_gable_roof_L_shape(self):
        """Builds an L-shaped roof by intersecting two gable roofs."""
        padding = config.PADDING
        dna = self.dna
        if dna.roof_slope == 0:
            self._build_flat_roof_with_stairs()
            return
        
        # Decompose the L-shape into two non-overlapping rectangles
        rect1_min_x, rect1_max_x = padding, padding + dna.width - 1
        rect1_min_z, rect1_max_z = padding + dna.cut_d, padding + dna.depth - 1
        
        rect2_min_x, rect2_max_x = padding, padding + dna.width - dna.cut_w - 1
        rect2_min_z, rect2_max_z = padding, padding + dna.cut_d - 1

        # Get the full roof outline to define the wings, including eaves
        wing1_coords = [(x, z) for x in range(self.width) for z in range(self.depth) 
                        if self.roof[x][z] == 1 and rect1_min_x-1 <= x <= rect1_max_x+1 and rect1_min_z-1 <= z <= rect1_max_z+1]
        
        wing2_coords = [(x, z) for x in range(self.width) for z in range(self.depth) 
                        if self.roof[x][z] == 1 and rect2_min_x-1 <= x <= rect2_max_x+1 and rect2_min_z-1 <= z <= rect2_max_z+1]

        # Determine which wing is 'major' based on longest dimension of bounding box
        is_w_longer = dna.width > dna.depth
        
        # Build the two wings, allowing the second to intersect the first
        if is_w_longer:
            # Build the wing whose ridge is parallel to the longest dimension first
            self._build_one_gable_wing(wing1_coords, 'X')
            self._build_one_gable_wing(wing2_coords, 'Z')
        else:
            self._build_one_gable_wing(wing2_coords, 'Z')
            self._build_one_gable_wing(wing1_coords, 'X')

        # print(f"[DEBUG] Step 6: L-shaped gable roof placed.")