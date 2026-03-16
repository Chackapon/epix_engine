import random
import sys
import uuid
from pathlib import Path


from EpixMap import MazeMap
from EpixFeatures import Decoration, DecorationPool
from EpixLevel import Level
from EpixConfig import config
from EpixUtil import debugPrint

if __name__ == "__main__":

    # Create necessary directories for program to work
    for directory in config:
        if "DIRECTORY" in directory:
            Path(config[directory]).mkdir(parents = True, exist_ok = True)


    #TODO make automatic and read from decoration NBT files
    debug_deco_pool = DecorationPool()
    debug_deco_pool.add(decoration = Decoration((2, 1), "debug_2x1", 4, "space", 0, namespace="epix"))
    debug_deco_pool.add(decoration = Decoration((2, 2), "debug_2x2", 3, "space", 0, namespace="epix"))
    debug_deco_pool.add(decoration = Decoration((4, 3), "debug_4x3", 3, "space", 0, namespace="epix"))
    debug_deco_pool.add(decoration = Decoration((4, 4), "debug_4x4", 3, "space", 0, namespace="epix"))
    debug_deco_pool.add(decoration = Decoration((3, 3), "debug_3x3", 3, "space", 0, namespace="epix"))
    for deco in debug_deco_pool.container:
        debugPrint(deco, False)


    lvl = Level("first")

    results = []
    for i in range(1):
        maze = MazeMap(random.randint(4,13), random.randint(4,13))
        maze.setCellsWidth(2,1)
        maze.setWallHeight(4)
        maze.setDecorationPool(debug_deco_pool)

        r = maze.generateMap(debug=False)
        results.append(r[1] / r[0])

        maze.addRandomBoxes()

        maze.saveMap(f"maps_archive/{uuid.uuid4()}.emap")
        lvl.addMap(maze)

        print(maze)
        print(repr(maze))

    lvl.toFile()

    debugPrint( ["{:.3%}".format(r) for r in results], False )
    debugPrint( "Average = {:.2%}".format(sum(results)/len(results)), False )

