"""
Clear a predefined area around the world origin to prepare a build site.
"""
from mcpi.minecraft import Minecraft
import mcpi.block as block
import time

def clear_site(mc=None):
    if mc is None:
        mc = Minecraft.create()
    
    # 1. set center point and radius
    center_x = 0
    center_z = 3  # chosen center Z coordinate
    radius = 30   # radius 30 -> diameter 60
    
    # clear height range (superflat ground is often at Y=4; we clear Y=4..Y=64)
    y_bottom = 4
    y_top = 64

    print(f"Clearing area: center({center_x}, {center_z}), range 60x60...")

    # 2. perform clearing (fill with air)
    # Range: [x-30, y_bottom, z-30] to [x+30, y_top, z+30]
    mc.setBlocks(
        center_x - radius, y_bottom, center_z - radius,
        center_x + radius, y_top, center_z + radius,
        block.AIR.id
    )
    
    # 3. optionally lay a surface at Y=3 (grass or stone)
    mc.setBlocks(
        center_x - radius, 3, center_z - radius,
        center_x + radius, 3, center_z + radius,
        block.GRASS.id
    )

    # 4. teleport player to above the center
    # teleport to (0, 4, 0)
    print("Teleporting player to (0, 4, 0)...")
    mc.player.setTilePos(0, 4, 0)
    
    # adjust view orientation (optional; requires specific API, skipped)
    time.sleep(0.5) # give the world a moment to load

if __name__ == "__main__":
    clear_site()