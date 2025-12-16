import config
from mcpi.minecraft import Minecraft

class MinecraftBuilder:
    def __init__(self, start_x, start_y, start_z):
        """
        Initialize Minecraft connection and build start coordinates.
        `start_y` should be the foundation Y coordinate (usually player Y).
        """
        self.mc = Minecraft.create()
        self.start_x = start_x
        self.start_y = start_y
        self.start_z = start_z
        
        print(f"Minecraft Builder connected. start: ({start_x}, {start_y}, {start_z})")

    def build_house(self, house):
        """
        Place all blocks from the VoxelHouse in the Minecraft world.
        """
        
        # Get the dimensions of the VoxelHouse.
        w = house.width
        h = house.height
        d = house.depth
        
        placed_count = 0

        # Traverse the three-dimensional grid of the VoxelHouse
        for x in range(w):
            for y in range(h):
                for z in range(d):
                    
                    blk = house.grid[x, y, z] # Block object

                    if blk is None:
                        continue # air, skip

                    block_id = blk.id
                    block_data = blk.data
                    
                    world_x = self.start_x + x
                    world_y = self.start_y + y
                    world_z = self.start_z + z
                    
                    # --- door placeholder filter ---
                    # avoid placing door blocks that would drop; leave AIR for openings
                    if block_id == config.DOOR_WOOD:
                        self.mc.setBlock(world_x, world_y, world_z, config.AIR)
                    
                    # --- place block ---
                    elif block_id != config.AIR:
                        self.mc.setBlock(world_x, world_y, world_z, block_id, block_data)
                        placed_count += 1
                        
        self.mc.postToChat("Build complete!")