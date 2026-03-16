import pickle
import random
from abc import ABC, abstractmethod
import jsonpickle

from EpixCells import Space, Wall
from EpixFeatures import DecorationPool
from EpixVector import Vector2D, vectorArea2D
from EpixUtil import deprecated, debugPrint
from EpixConfig import config


class BlockMap(ABC):
    @abstractmethod
    def initMap(self, width: int, height: int):
        pass

    def displayMap(self):
        print( self )

class GridMap(BlockMap):
    # is this actually needed?
    directionDictionary = {
        "left": (0, -1),
        "up": (-1, 0),
        "right": (0, 1),
        "down": (1, 0),
    }

    def __init__(self, mapWidth, mapHeight, cellSize, wallSize):
        self.mapWidth = mapWidth
        self.mapHeight = mapHeight
        self.mapContainer = []

        self.cellSize = cellSize
        self.wallSize = wallSize

        self.initMap(self.mapWidth, self.mapHeight)

    def __str__(self):
        result = ""
        for row in reversed(self.mapContainer):
            for cell in row:
                result += "{} ".format(cell)
            result += "\n"

        return result
    def __repr__(self):
        return f"Map(size={self.mapHeight}x{self.mapWidth}, cell={self.cellSize}, wall={self.wallSize})"

    def initMap(self, width: int, height: int):
        for y in range(0, 2 * height + 1):
            row = []
            for x in range(0, 2 * width + 1):

                if y%2==0 or x%2==0:

                    if y==0 or x==0 or y==2*height or x==2*width:
                        wall_element =  Wall(y, x, "wall", borderWall=True)
                    else:
                        wall_element =  Wall(y, x, "wall")

                    wall_element.tile_type = int(not y % 2) + 2 * int(not x % 2)

                    row.append( wall_element )
                else:
                    spaceBlock = Space(y, x, "empty")
                    if y==1:
                        spaceBlock.neighbours.append("up")
                    elif y==2*height-1:
                        spaceBlock.neighbours.append("down")
                    if x==1:
                        spaceBlock.neighbours.append("left")
                    elif x==2*width-1:
                        spaceBlock.neighbours.append("right")

                    row.append( spaceBlock )

            self.mapContainer.append(row)

    @abstractmethod
    def generateMap(self):
        pass




class MazeMap(GridMap):
    format_version = (0, 1, 0)

    oppositeDirection = {
        "right": "left",
        "left": "right",
        "up": "down",
        "down": "up",
    }

    @staticmethod
    def rotateDirection(self, origin: str, direction: int):
        dir_keys = list(self.directionDictionary.keys())
        dir_idx = dir_keys.index(origin)
        return dir_keys[(dir_idx + direction) % len(dir_keys)]





    def __init__(self, mapWidth, mapHeight):
        super().__init__(mapWidth, mapHeight, 0, 0)
        self.decorationPool = None
        self.wallHeight = None

    def setWallHeight(self, h: int):
        self.wallHeight = h
    def setDecorationPool(self, pool: DecorationPool):
        self.decorationPool = pool
    def setCellsWidth(self, cell_size: int, wall_size: int):
        self.cellSize = cell_size
        self.wallSize = wall_size


    def validPos(self, pos):
        row, col = pos
        return 1 <= row <= 2 * self.mapHeight - 1 and 1 <= col <= 2 * self.mapWidth - 1

    @deprecated
    def valid(self, pos):
        assert self.validPos(pos)
        return pos

    @deprecated
    def mapPos(self, row=0, col=0, *, pos=None):
        if hasattr(pos, "__iter__"): col,row = pos
        #print(row, col)
        assert(self.validPos((row, col)))
        return row + 1, col + 1

    def getCell(self, *args):
        c = args[0]
        if isinstance(c, Vector2D): return self.mapContainer[c.y][c.x]
        elif isinstance(c, tuple):
            return self.mapContainer[c[0]][c[1]]
        elif isinstance(c, int):
            return self.mapContainer[args[0]][args[1]]
        else: raise NotImplementedError


    def generateMap(self, debug = False):
        debugPrint(repr(self), debug)

        cellCounter = self.mapWidth * self.mapHeight
        iterCounter = 0
        # max_breaker = 0

        # Create a spawn point
        y = random.randint(1, self.mapHeight) * 2 - 1
        x = random.randint(1, self.mapWidth) * 2 - 1
        mapSpawnPoint = Vector2D(y,x)
        debugPrint("Spawn point at {}".format(mapSpawnPoint), debug)
        mazeRunner = Vector2D(y, x)

        # Check preconditions
        assert mazeRunner == mapSpawnPoint
        assert(isinstance(self.getCell(*mazeRunner), Space))

        cellCounter -= 1 #count the spawn cell
        self.getCell(mazeRunner).visited = True
        visitedCells = [mazeRunner]


        while cellCounter:
            self.getCell(mazeRunner).type = "player"

            # print( self )
            # PRECONDITIONS: cursor is inside the ma
            assert (self.validPos(mazeRunner))

            debugPrint("=== ITERATION {} ===".format(iterCounter), debug)
            debugPrint(str(self)+"\n", debug)
            debugPrint("Current map state:\n{}".format(self), debug)
            # breaker = 0


            while True:
                iterCounter += 1
                assert isinstance(self.getCell(mazeRunner), Space)

                available_directions = list(self.directionDictionary.keys() - self.getCell(mazeRunner).neighbours)

                debugPrint("Current pos: {}".format(mazeRunner), debug)
                debugPrint("Available directions: {}/{}".format(set(available_directions), set(self.getCell(mazeRunner).neighbours)), debug)


                try: #TODO fix this
                    random_direction = random.choice(available_directions)
                except IndexError:
                    random_direction = "right"
                debugPrint("Picked direction: {}".format(random_direction), debug)


                if self.punchWall( mazeRunner, random_direction ):
                    break
                    #wall punch successful
                    #go left and right
                    for neighbor_dir in [self.rotate(random_direction, -1), self.rotate(random_direction, 1)]:

                        # print(neighbor_dir)
                        print(">", mazeRunner, Vector2D(neighbor_dir))
                        neighbor_pos = mazeRunner + 2 * Vector2D(neighbor_dir)

                        # print("neighbor_pos", neighbor_pos, type(neighbor_pos))
                        # print("is valid?", self.validPos(neighbor_pos))

                        if self.validPos(neighbor_pos):
                            if (not neighbor_pos in visitedCells) and not self.getCell(neighbor_pos).visited:
                                # visitedCells.append(neighbor_pos)
                                pass

                    break

                else:
                    #cell behind the wall was already visited
                    self.getCell(mazeRunner).neighbours.append(random_direction)
                    debugPrint("Unable to punch a wall, updating available directions...", debug)


                    available_directions = set(
                        self.directionDictionary.keys() - self.getCell(*mazeRunner).neighbours)


                    if not len(available_directions):
                        debugPrint("No directions left to try, backtracking", debug)
                        debugPrint("Current map state:\n{}".format(self), debug)

                        # breaker += 1
                        # debugPrint("{}/{} tries left".format(breaker, 1000), debug)

                        # change space from player to empty
                        self.getCell(*mazeRunner).type = "empty"

                        backtrackingDirection = -random.randint(0, 1)


                        if len(visitedCells)>1:
                            mazeRunner = Vector2D(visitedCells[backtrackingDirection])
                            debugPrint("Backtracked to {}".format(mazeRunner), debug)
                            visitedCells.pop(backtrackingDirection)


                        self.getCell(mazeRunner).type = "player"
                        # print( self )
                        # print()
                        # max_breaker = max(max_breaker, breaker)
                        # assert breaker <= 1000
                        #breaker+=1
                        #y = random.randint(0, self.mapHeight-1)*2
                        #x = random.randint(0, self.mapWidth-1)*2 #sposob na zawsze trafianie w Space

            if not mazeRunner in visitedCells and self.getCell(mazeRunner).neighbours: visitedCells.append(mazeRunner)


            debugPrint("Visited cells history (first 5): {}".format(visitedCells[:5]), debug)
            debugPrint("Visited cells history (last 5): {}".format(visitedCells[-5:]), debug)
            self.getCell(mazeRunner).neighbours.append(random_direction)
            self.getCell(mazeRunner).type = "empty"
            #y += 2*self.directionDictionary[random_direction][0]
            #x += 2*self.directionDictionary[random_direction][1]

            # print(mazeRunner, random_direction, repr(self.directionDictionary[random_direction]))
            mazeRunner += Vector2D(self.directionDictionary[random_direction]) * 2
            # print(repr(mazeRunner))
            #y,x = mazeRunner



            #tu jest coś nie tak
            self.getCell(mazeRunner).neighbours.append(self.oppositeDirection[random_direction])

            cellCounter -= 1
            iterCounter += 1
            #print( self )
            #print(cellCounter)

        debugPrint("\n", debug)
        # debugPrint("Max breaker: {}, last breaker: {}".format(max_breaker, breaker), debug)
        return iterCounter, self.mapWidth * self.mapHeight, "{:.0%}".format((self.mapWidth * self.mapHeight) / iterCounter)

    def addBox(self, startVector, endVector):
        # height = Vector2D(endVector.y, 0)
        # width = Vector2D(0, endVector.x)
        # boxArea = vectorArea2D(height, width)
        #
        # for iterVector in boxArea:
        #     print("itervector", startVector + iterVector)
        #     if self.validPos(startVector + iterVector):
        #         cell = Space(*(iterVector + startVector), "")
        #         cell.visited = True
        #         if isinstance(self.cell(iterVector), Wall): self.mapContainer[iterVector.y][iterVector.x] = cell
        iterVector = Vector2D(startVector)

        while iterVector.y <= endVector.y and self.validPos(iterVector):
            while iterVector.x <= endVector.x and self.validPos(iterVector):
                # print("itervector", iterVector)

                cell = Space(*iterVector, "")
                cell.visited = True
                if isinstance(self.getCell(iterVector), Wall): self.mapContainer[iterVector.y][iterVector.x] = cell
                iterVector.x += 1



            iterVector.x = startVector.x
            iterVector.y += 1

    def addRandomBoxes(self):

        box_times = random.randint(2, self.mapWidth*self.mapHeight // 9)

        for i in range(box_times):
            box_w = random.randint(*sorted([2, self.mapWidth//2]))
            box_h = random.randint(*sorted([2, self.mapHeight//2]))

            box_x = random.randint(*sorted([2, 2*self.mapWidth-2]))
            box_y = random.randint(*sorted([2, 2*self.mapHeight-2]))

            startVector = Vector2D(box_y - box_h//2, box_x - box_w//2)
            endVector = startVector + Vector2D(box_h, box_w)
            # endVector = Vector2D(box_h, box_w)

            # print(startVector, endVector)
            self.addBox(startVector, endVector)



    def punchWall(self, pos, direction):
        row, col = pos#self.mapPos(*pos)
        #if(direction == "all"): directions = self.directionDictionary.keys()

        if isinstance(self.getCell(row, col), Space):
        #if self.mapContainer[row][col].type == "empty":
            #for directory in directions:
            delta_row, delta_col = self.directionDictionary[direction]

            if isinstance(self.getCell(row + delta_row, col + delta_col), Wall):
                #print("Neighbour is wall", self.cell(row + delta_row, col + delta_col).borderWall)
                if self.getCell(row + delta_row, col + delta_col).borderWall:
                    return 0

            #print("visited?", not self.cell(row + 2 * delta_row, col + 2 * delta_col).visited)

            if not self.getCell(row + 2 * delta_row, col + 2 * delta_col).visited:
                self.getCell(row, col).neighbours.append(direction)
                #print((row,col), (row + delta_row, col + delta_col), (row + 2*delta_row, col + 2*delta_col))
                #print(self.cell(row, col), self.cell(row + delta_row, col + delta_col), self.cell(row + 2 * delta_row, col + 2 * delta_col))


                self.mapContainer[row + delta_row][col + delta_col] = Space(row + delta_row,col + delta_col, "empty", visited=True)

                self.mapContainer[row + 2*delta_row][col + 2*delta_col].visited = True
                #print(row+delta_row, col+delta_col)
                #print(self.mapContainer[row + delta_row][col + delta_col])
            else:
                self.getCell(row, col).neighbours.append(direction)
                return 0
            return 1
        else:
            self.getCell(row, col).neighbours.append(direction)
            return -1

    def eraseFunctionFile(self, target_selector = "@s", map_index = 0, *, debug=False):
        levelHeight = (self.mapHeight * self.cellSize) + ((self.mapHeight + 1) * self.wallSize)
        levelWidth = (self.mapWidth * self.cellSize) + ((self.mapWidth + 1) * self.wallSize)

        execute = "execute at {} run".format(target_selector)

        h_offset = self.wallHeight + 4
        
        # maze_eraser = open(f"{config['LEVELS_DIRECTORY']}/erase_{map_index}.mcfunction", "w")
        yield f"# Erasing maze #{map_index}\n"
        #why y is width? compare to gen file
        yield "{} fill ~1 ~{h0} ~1 ~{x} ~{h} ~{y} air".format(execute,
                                                                          x=levelHeight,
                                                                          h0=h_offset - 1,
                                                                          y=levelWidth,
                                                                          h=self.wallHeight + h_offset + 2)

    def genFunctionFile(self, target_selector="@s", map_index=0, *, debug=False):
        debugPrint("Creating map " + str(map_index), debug)
        execute = "execute at {} run".format(target_selector)

        levelHeight = (self.mapHeight * self.cellSize) + ((self.mapHeight + 1) * self.wallSize)
        levelWidth = (self.mapWidth * self.cellSize) + ((self.mapWidth + 1) * self.wallSize)

        wall_height = self.wallHeight
        h_offset = wall_height + 4

        # Generate maze function
        # maze_gen = open(f"{config['LEVELS_DIRECTORY']}/gen_{map_index}.mcfunction", "w")
        yield f"{execute} say Generating maze #{map_index} {levelHeight}x{levelWidth}\n"
        yield "{execute} setblock ~ ~{h0} ~ blue_wool\n\n".format(execute=execute, h0=h_offset - 1)

        builder = Vector2D(1, 1)

        for row in self.mapContainer:
            y = self.mapContainer.index(row)
            builder.x = 1

            for cell in row:
                x = row.index(cell)

                if isinstance(cell, Space):
                    yield "# cell\n"

                    # Build floor
                    for v in vectorArea2D(Vector2D(self.cellSize, 0), Vector2D(0, self.cellSize)):
                        yield "{} {}\n".format(execute, cell.buildCommand(builder + v, h_offset))

                    if random.random() < 0.25:

                        # Pick decoration size based on cell coordinates
                        if y % 2 and x % 2:
                            good_size_decos = self.decorationPool.filterForCell(cell, Vector2D(self.cellSize,
                                                                                               self.cellSize))
                            swapAxis = False
                        else:
                            if x % 2:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.wallSize,
                                                                                             self.cellSize))
                                swapAxis = True

                            elif y % 2:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.cellSize,
                                                                                             self.wallSize))
                                swapAxis = False
                            else:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.wallSize,
                                                                                             self.wallSize))
                                swapAxis = False

                        if len(good_size_decos) > 0:
                            decoration = random.choice(good_size_decos)
                            bc = decoration.buildCommand(builder, h_offset, doRandomRotation=True, swap=swapAxis)
                            yield "{} {}\n".format(execute, bc)

                elif isinstance(cell, Wall):

                    if y % 2:
                        yield f"# Vertical wall at y={y} x={x}\n"
                        wall_fill_area = vectorArea2D(Vector2D(self.cellSize, 0), Vector2D(0, self.wallSize))
                    elif x % 2:
                        yield f"# Horizontal wall at y={y} x={x}\n"
                        wall_fill_area = vectorArea2D(Vector2D(self.wallSize, 0), Vector2D(0, self.cellSize))
                    else:
                        yield f"# Intersection wall at y={y} x={x}\n"
                        wall_fill_area = vectorArea2D(Vector2D(self.wallSize, 0), Vector2D(0, self.wallSize))

                    for v in wall_fill_area:
                        for wall_element_command in cell.buildCommand(builder + v, h_offset, wall_height, 1):
                            yield "{} {}\n".format(execute, wall_element_command, cell.tile_type)

                else:
                    raise NotImplementedError

                if x % 2:
                    builder.x += self.cellSize
                else:
                    builder.x += self.wallSize

            if y % 2:
                builder += self.cellSize * Vector2D("down")
            else:
                builder += self.wallSize * Vector2D("down")

            yield "\n"




    @deprecated
    def toFileMaze(self, map_index: int, builder_mob: str, debug: bool):

        debugPrint("Creating map " + str(map_index), debug)

        targetSelector = f"@e[name=\"{builder_mob}\"]"
        execute = "execute at {} run".format(targetSelector)

        levelHeight = (self.mapHeight * self.cellSize) + ((self.mapHeight + 1) * self.wallSize)
        levelWidth = (self.mapWidth * self.cellSize) + ((self.mapWidth + 1) * self.wallSize)

        wall_height = self.wallHeight
        h_offset = wall_height + 4

        # builder_x += (levelWidth + 5)

        # Erase maze function


        # Generate maze function
        maze_gen = open(f"{config['LEVELS_DIRECTORY']}/gen_{map_index}.mcfunction", "w")
        maze_gen.write(f"{execute} say Generating maze #{map_index} {levelHeight}x{levelWidth}\n")
        maze_gen.write("{} setblock ~ ~{h0} ~ blue_wool\n\n".format(execute, h0=h_offset - 1))

        # floor_block = "brown_concrete"
        # wall_block_y = "cyan_concrete"
        # wall_block_y = "pink_concrete"
        # wall_block_cross = "yellow_concrete"
        # # wall_template_pos = "~ ~-1 ~"
        # # ground_template_pos = "~ ~-1 ~"
        # block_variations = [0, 1, 1, 1]
        # world_y = 56

        builder = Vector2D(1, 1)

        for row in self.mapContainer:
            y = self.mapContainer.index(row)
            # builder.setX(1)
            builder.x = 1

            for cell in row:

                x = row.index(cell)

                if isinstance(cell, Space):
                    maze_gen.write("# cell\n")

                    # Build floor
                    for v in vectorArea2D(Vector2D(self.cellSize, 0), Vector2D(0, self.cellSize)):
                        maze_gen.write("{} {}\n".format(execute, cell.buildCommand(builder + v, h_offset)))

                    if random.random() < 0.25:

                        # Pick decoration size based on cell coordinates
                        if y % 2 and x % 2:
                            good_size_decos = self.decorationPool.filterForCell(cell, Vector2D(self.cellSize,
                                                                                               self.cellSize))
                            swapAxis = False
                        else:
                            if x % 2:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.wallSize,
                                                                                             self.cellSize))
                                swapAxis = True

                            elif y % 2:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.cellSize,
                                                                                             self.wallSize))
                                swapAxis = False
                            else:
                                good_size_decos = self.decorationPool.filterForCell(cell,
                                                                                    Vector2D(self.wallSize,
                                                                                             self.wallSize))
                                swapAxis = False

                        if len(good_size_decos) > 0:
                            decoration = random.choice(good_size_decos)
                            bc = decoration.buildCommand(builder, h_offset, doRandomRotation=True, swap=swapAxis)
                            maze_gen.write("{} {}\n".format(execute, bc))

                elif isinstance(cell, Wall):

                    if y % 2:
                        maze_gen.write(f"# Vertical wall at y={y} x={x}\n")
                        wall_fill_area = vectorArea2D(Vector2D(self.cellSize, 0), Vector2D(0, self.wallSize))
                    elif x % 2:
                        maze_gen.write(f"# Horizontal wall at y={y} x={x}\n")
                        wall_fill_area = vectorArea2D(Vector2D(self.wallSize, 0), Vector2D(0, self.cellSize))
                    else:
                        maze_gen.write(f"# Intersection wall at y={y} x={x}\n")
                        wall_fill_area = vectorArea2D(Vector2D(self.wallSize, 0), Vector2D(0, self.wallSize))

                    for v in wall_fill_area:
                        for wall_element_command in cell.buildCommand(builder + v, h_offset, wall_height, 1):
                            maze_gen.write("{} {}\n".format(execute, wall_element_command, cell.tile_type))

                else:
                    raise NotImplementedError

                if x % 2:
                    builder.x += self.cellSize
                else:
                    builder.x += self.wallSize

            if y % 2:
                builder += self.cellSize * Vector2D("down")
            else:
                builder += self.wallSize * Vector2D("down")

            maze_gen.write("\n")

        maze_gen.close()

    def saveMap(self, output_name):
        if not output_name.endswith(".emap"): output_name += ".emap"
        output_file = open(output_name, "wb")
        pickle.dump((self.mapContainer, type(self).__name__, self.format_version), output_file)
        output_file.close()


    @staticmethod
    def loadMap(input_name):
        new_maze = MazeMap(0,0)
        with open(input_name, "rb") as input_file:
            file_maze = pickle.load(input_file)

            new_maze.mapContainer = file_maze[0]
            new_maze.mapHeight = len(new_maze.mapContainer)
            new_maze.mapWidth = len(new_maze.mapContainer[0])

            new_maze.format_version = file_maze[2]

        return new_maze


