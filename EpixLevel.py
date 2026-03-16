import random
from pathlib import Path
from typing import Any

from EpixUtil import debugPrint
from EpixConfig import config
from EpixMap import MazeMap

class Level:
    def __init__(self, level_name: str) -> None:
        self.maps_list: list[MazeMap] = []
        self.level_name: str = level_name

    def addMap(self, maze_map: MazeMap) -> None:
        #temp
        self.maps_list.clear()
        self.maps_list.append(maze_map)

    #TODO refactor this function, move some stuff to the map class and some as just plain separate functions for better readability
    def toFile(self, debug=False):
        Path(f"{config["LEVELS_DIRECTORY"]}/{self.level_name}").mkdir(parents=True, exist_ok=True)

        with open(f"{config['LEVELS_DIRECTORY']}/{self.level_name}/level_{self.level_name}_init.mcfunction", "w") as level_init_file:
            level_init_file.write("# Initialization file for level \""+self.level_name+"\"\n")

            builder_mob = f"MAP_BUILDER_{self.level_name}"

            # Summon builder armor stand
            level_init_file.write(
                f"summon minecraft:armor_stand ~{0} ~ ~ {{CustomName:\"{builder_mob}\"}}\n")

            # Generate block templates
            level_init_file.write("\n# Space template\n")
            level_init_file.write("setblock ~1 ~ ~1 minecraft:white_concrete\n")
            level_init_file.write("\n# Horizontal wall template\n")
            level_init_file.write(f"fill ~4 ~ ~1 ~4 ~{5} ~{1} minecraft:blue_concrete\n")
            level_init_file.write(f"fill ~4 ~ ~2 ~4 ~{5} ~{2} minecraft:cyan_concrete\n")
            level_init_file.write("\n# Vertical wall template\n")
            level_init_file.write(f"fill ~7 ~ ~1 ~7 ~{5} ~{1} minecraft:red_concrete\n")
            level_init_file.write(f"fill ~7 ~ ~2 ~7 ~{5} ~{2} minecraft:pink_concrete\n")
            level_init_file.write("\n# Intersection wall template\n")
            level_init_file.write(f"fill ~10 ~ ~1 ~10 ~{5} ~{1} minecraft:green_concrete\n")
            level_init_file.write(f"fill ~10 ~ ~2 ~10 ~{5} ~{2} minecraft:lime_concrete\n")



            #TODO add support for more floors
            #for now each level can only contain one map, but with this code I'm making sure that it could be changed in the future
            assert len(self.maps_list) == 1

            for grid_map in self.maps_list:
                map_index = self.maps_list.index(grid_map)

                # Create erasing function file
                with open(f"{config['LEVELS_DIRECTORY']}/{self.level_name}/erase_{map_index}.mcfunction", "w") as erase_file:
                    for line in grid_map.eraseFunctionFile(f"@e[name={builder_mob}]", map_index, debug=debug):
                        erase_file.write(line)

                # Create generating function file
                with open(f"{config['LEVELS_DIRECTORY']}/{self.level_name}/gen_{map_index}.mcfunction", "w") as gen_file:
                    for line in grid_map.genFunctionFile(f"@e[name={builder_mob}]", map_index, debug=debug):
                        gen_file.write(line)




