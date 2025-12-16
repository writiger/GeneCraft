"""
Loads a house DNA from a file and builds it in Minecraft.
Handles both single DNA files and population list files.
"""
import json
import sys
import os
import argparse

# Add project root to path for robust imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


from models.dna import HouseDNA
from renderer.builder import VoxelHouse
from renderer.mc_builder import MinecraftBuilder
from tools.clear import clear_site
from mcpi.minecraft import Minecraft

def main(dna_file, index_to_load):
    if not os.path.exists(dna_file):
        print(f"ERROR: DNA file '{dna_file}' does not exist.")
        print("Run run_evolution.py first to generate a .json DNA file.")
        return

    try:
        # 1. load DNA file
        print(f"Loading DNA from '{dna_file}'...")
        with open(dna_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        dna_dict = None
        # check whether the loaded data is a list (population) or a single dict
        if isinstance(data, list):
            # handling population list file
            if not data:
                print(f"ERROR: DNA file '{dna_file}' contains an empty list.")
                return

            if index_to_load >= len(data) or index_to_load < 0:
                print(f"ERROR: index {index_to_load} out of range. File contains {len(data)} DNAs (valid indices 0 to {len(data)-1}).")
                return

            print(f"File contains {len(data)} DNAs. Loading index {index_to_load}...")
            dna_dict = data[index_to_load]

        elif isinstance(data, dict):
            # handling single DNA file
            print("File contains a single DNA entry. Loading...")
            dna_dict = data
        else:
            print(f"ERROR: format of '{dna_file}' not recognized. Expected a JSON object or a list of objects.")
            return
        
        # create a DNA instance from the selected dict
        loaded_dna = HouseDNA.from_dict(dna_dict)
        print("- DNA loaded successfully")

        # 2. build voxel model
        print("Building voxel model...")
        house_to_build = VoxelHouse(loaded_dna)

        # 3. Build into Minecraft
        print("Connecting to Minecraft server...")
        mc = Minecraft.create()

        # a. clear the build site
        clear_site(mc)

        # b. instantiate builder and execute build
        builder = MinecraftBuilder(start_x=5, start_y=4, start_z=5)
        builder.build_house(house_to_build)
        
        print(f"Successfully built house from '{dna_file}' (index: {index_to_load}).")

    except ConnectionRefusedError:
        print("\nERROR: could not connect to Minecraft server. Make sure the game is running and a world is open.")
    except FileNotFoundError:
        print(f"\nERROR: DNA file '{dna_file}' was not found.")
    except json.JSONDecodeError:
        print(f"\nERROR: failed to parse JSON. Check the format of '{dna_file}'.")
    except Exception as e:
        print(f"\nAn unexpected error occurred during build: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load a House DNA from a JSON file and build it in Minecraft.")
    parser.add_argument(
        "dna_file", 
        nargs='?', 
        default="best_house_dna.json",
        help="Path to the DNA JSON file to load. Defaults to 'best_house_dna.json'."
    )
    parser.add_argument(
        "-i", "--index",
        type=int,
        default=0,
        help="Index of the DNA to load from a population file. Defaults to 0."
    )
    args = parser.parse_args()
    
    main(args.dna_file, args.index)
