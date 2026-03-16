import random

from EpixVector import Vector2D

# class DecorationRotation:
#     rotations = [("none", 0, 0),
#                  ("clockwise_90", 1, 0),
#                  ("180", 1, 1),
#                  ("counterclockwise_90", 0, 1)]
#
#     def __init__(self, rot0 = 0):
#         #self.rotation = self.rotations[rot0]
#         pass
#
#     def __iter__(self):
#         for rotation in self.rotations:
#             yield rotation
#         #yield self.rotations[(self.rotations.index(self.rotation) + 1) % len(self.rotations)]
#
#
#


class Decoration:
    rotations = {"none": (0, 0),
    "clockwise_90": (1, 0),
    "180": (1, 1),
    "counterclockwise_90": (0, 1)}

    def __init__(self, size, name, weight=1, type="empty", variations=0, *, namespace="minecraft"):
        self.size = Vector2D(size)
        self.rotation = 0
        self.swappedAxis = False


        self.namespace = namespace
        self.name = name
        self.type = type

        self.weight = weight

        self.variations = variations

    def __repr__(self):
        # if self.swappedAxis: return "Decoration({}, {}, {}, {}, {}, {}, {})".format(reversed(self.size), self.getRotation(), self.name, self.weight, self.type, self.variations, self.namespace)
        # else: return "Decoration({}, {}, {}, {}, {}, {}, {})".format(self.size, self.getRotation(), self.name, self.weight, self.type, self.variations, self.namespace)
        return "Decoration({}, {}, {}, {}, {}, {}, {})".format(self.size, self.getRotation(), self.name, self.weight, self.type, self.variations, self.namespace)

    def isSize(self, target_size):
        return set(self.size) == set(target_size)

    def isExactSize(self, target_size):
        # print(">", self.size, target_size)
        return self.size == target_size

    def isReversedSize(self, target_size):
        return reversed(self.size) == target_size
        #     if self.size != target_size: self.rotation_offset = 1
        #     else: self.rotation_offset = 0
        #     return True
        # else: return False
    def swapAxisDeco(self):
        #rotatedDecoration = Decoration( self )
        self.swappedAxis = True
        return self




    def getRotation(self):
        return list(self.rotations.keys())[self.rotation]

    def rotateInPlace(self, steps_right=1):
        self.rotation = (self.rotation + steps_right) % len(self.rotations)
        return self.getRotation()

    def rotateFlip(self):
        self.rotateInPlace(2)
        return self.getRotation()






    def buildCommand(self, move_vector=Vector2D(0, 0), h_offset=0, doRandomRotation=True, rotation_offset=0, swap=False):
        self.rotation = int(swap)
        if doRandomRotation:
            if self.size.y == self.size.x:
                for i in range( random.randint(0, 3) ): self.rotateInPlace()
            else:
                for i in range( random.randint(0, 1) ): self.rotateFlip()

        # print(self.getRotation())
        #decoration_name = "epix:maze_decorator_{type}_{variant}".format(variant=random.randint(1, 3),
                                                                            # type=decoration_type)
        decoration_name = "{namespace}:{name}_{variation}".format( namespace=self.namespace, name=self.name, variation=random.randint(0, self.variations) )
        # print(decoration_name)

        #print(Vector(2,3) * Vector(4,5) )
        # print( "rotate_dict-v:", Vector2D(self.rotations[ self.getRotation()]), "size-1:", self.size - Vector2D(1, 1))
        if swap:
            size_vector = reversed(self.size)
        else:
            size_vector = self.size
        rotation_vector = Vector2D(self.rotations[ self.getRotation()]) * (size_vector - Vector2D(1, 1))

        # print(rotation_vector)
        # move_vector = Vector2D(0,0)
        command = "place template {name} ~{y} ~{h} ~{x} {rotation}".format(
                name=decoration_name,
            #fix the vector 2d addition
                y = Vector2D(move_vector + rotation_vector).y,
                x = Vector2D(move_vector + rotation_vector).x,
                h = h_offset+1,
                rotation = self.getRotation()
        )
        # print(move_vector, swap, "*", command)


        return command


            # f.write("{} place template {name} ~{y} ~{h} ~{x} {rotation}\n".format(execute,
            #                                                                       name=decoration_name,
            #                                                                       y=builder.y + directory[1],
            #                                                                       x=builder.x + directory[2],
            #                                                                       h=h_offset + 1,
            #                                                                       rotation=directory[0]))


    # if random.random() < 0.35:
    #     # place random structure
    #
    #
    #
    #     # directory = ["180", 1, 1]
    #     # print(y, x, builder.y, levelWidth - builder.x, decoration_type, directory[0])
    #
    #     decoration_name = "epix:maze_decorator_{type}_{variant}".format(variant=random.randint(1, 3),
    #                                                                     type=decoration_type)
    #
    #     f.write("{} place template {name} ~{y} ~{h} ~{x} {rotation}\n".format(execute,
    #                                                                           name=decoration_name,
    #                                                                           y=builder.y + directory[1],
    #                                                                           x=builder.x + directory[2],
    #                                                                           h=h_offset + 1,
    #                                                                           rotation=directory[0]))

class DecorationPool:
    container = []
    total_weight = 0

    def add(self, decoration):
        if isinstance(decoration, Decoration):
            self.container.append(decoration)
            self.total_weight += decoration.weight

    def filterBySize(self, target_size):
        return filter(lambda decoration: decoration.isSize(target_size), self.container)

    def filterForCell(self, target_cell, target_size):
        exact_picks = set(filter(lambda decoration: decoration.isExactSize(target_size), self.container))
        # flipped_v = Vector2D(target_size.x, target_size.y)
        # print("*", target_size, target_size.flip(), reversed(target_size))
        reversed_picks = set(filter(lambda decoration: decoration.isReversedSize(target_size), self.container))

        # print()
        # print("Exact size {}: {}".format(target_size, exact_picks ))
        #
        # print("Reversed size {}: {}".format(target_size, reversed_picks))



        # quit()
        return list(filter(lambda decoration: decoration.isSize(target_size), self.container))

