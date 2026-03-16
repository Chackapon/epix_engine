from abc import ABC, abstractmethod
import termcolor
import random

from EpixVector import Vector2D


class Cell(ABC):
    color = 0

    def __init__(self, columnPos, rowPos, type="empty", *, tile_type=-1):
        self.pos = Vector2D(columnPos, rowPos)
        self.y = columnPos
        self.x = rowPos
        self.type = type
        self.tile_type = tile_type


        #self.borderWall = borderWall

        #self.color
        self.colorSymbols = {"empty": "yellow", "player": "red", "visited": "black", 1: "yellow", 2: "red", 3: "yellow"}
        self.displaySymbols = {"wall": "◼", "empty": "0", "visited": "."}

    def __str__(self):
        return "@"

    # @abstractmethod




class Space(Cell):
    def __init__(self, columnPos, rowPos, type, *, visited=False, tile_type=0):
        super().__init__(columnPos, rowPos, "empty")
        self.visited=visited
        self.neighbours = []
        self.tile_type = tile_type


    def __str__(self):
        if self.type=="player":
            #print("meow")
            return termcolor.colored(self.displaySymbols["empty"], "red",
                                                  force_color=True)
        if self.visited: return termcolor.colored(self.displaySymbols[self.type], self.colorSymbols["visited"], force_color=True)
        return termcolor.colored(self.displaySymbols[self.type], self.colorSymbols[self.type], force_color=True)

    def __repr__(self):
        return "Space({}, {}, {}, {}, {})".format(self.y, self.x, self.type, self.visited, self.neighbours)


    def buildCommand(self, move_vector, h_offset):

        #TODO change it so ceiling command is also generater
        src_pos = "~1 ~{type} ~1".format(type=self.tile_type)
        return "clone {src_pos} {src_pos} ~{y} ~{h} ~{x}".format(
            src_pos=src_pos,
            y=move_vector.y,
            x=move_vector.x,
            h=h_offset
        )


class Wall(Cell):
    def __init__(self, columnPos, rowPos, type, *, borderWall=False, tile_type=1):
        super().__init__(columnPos, rowPos, "wall")
        self.borderWall=borderWall
        self.tile_type = tile_type


    def __str__(self):
        return "◼"

    def buildCommand(self, move_vector, h_offset, wall_height, random_variations=0):

        for i in range( wall_height + 1 ):
            variant = random.randint(0, random_variations)
            src_pos = "~{type} ~{h} ~{variant}".format( type = 3*self.tile_type + 1, h = i, variant = variant + 1 )

            yield "clone {src_pos} {src_pos} ~{y} ~{h} ~{x}".format(
                src_pos=src_pos,
                y=move_vector.y,
                x=move_vector.x,
                h=h_offset + i
            )




