from collections.abc import Sequence
import unittest
from numbers import Number

class Vector:

    def __init__(self, *args):
        pos = args[0]
        self.container = []

        if isinstance(pos, Vector):
            self.container = pos.container.copy()
        elif isinstance(pos, Sequence):
            self.container = list(pos)
        elif isinstance(pos, Number):
            for x_n in args:
                self.container.append(x_n)
        else :
            raise NotImplementedError

    def __str__(self):
        return str(tuple(self.container))
    def __repr__(self):
        return "Vector{}".format(str(self))

    def size(self):
        result = 0
        for i in self.container:
            result += i**2
        return result**0.5

    def __len__(self):
        return len(self.container)

    def get(self, index):
        return self.container[index]

    def set(self, index, value):
        self.container[index] = value

    def __iter__(self):
        for i in self.container:
            yield i

    def __add__(self, other):
        # print("ADDITION")
        if isinstance(other, Vector) and len(self) == len(other):
            return Vector( [self.container[i]+other.container[i] for i in range(len(self))] )
        else:
            raise NotImplementedError

    def __mul__(self, other):
        # print("MULTIPLICATION", isinstance(-1, Number))
        if isinstance(other, Vector) and len(self) == len(other):
            return Vector([self.container[i] * other.container[i] for i in range(len(self))])
        elif isinstance(other, Number):
            return Vector([self.container[i] * other for i in range(len(self))])
        else:
            raise NotImplementedError
            # return self*Vector(other)

    def __rmul__(self, other):
        return self*other

    def __sub__(self, other):
        if isinstance(other, Vector) and len(self) == len(other):
            return Vector([self.container[i] - other.container[i] for i in range(len(self))])
        else:
            raise NotImplementedError
            # return self - Vector(other)

    def __rsub__(self, other):
        return self-other

    def __eq__(self, other):
        # print("EQUALS", type(self), type(other))
        if isinstance(other, Vector):
            return self.container == other.container
        elif isinstance(other, Sequence):
            if isinstance(other, tuple): return tuple(self.container) == other
            if isinstance(other, list): return self.container == other
            else: return self.container == other
        else:
            raise NotImplementedError




class Vector2D(Vector):
    directionDictionary = {
        "left": (0, -1),
        "up": (-1, 0),
        "right": (0, 1),
        "down": (1, 0),
    }

    def __init__(self, *args):
        pos = args[0]

        if isinstance(pos, str) and pos in self.directionDictionary.keys():
            # print(pos, list(self.directionDictionary[pos]))
            self.container = list(self.directionDictionary[pos])

        elif isinstance(pos, Vector2D):
            self.container = [pos.y, pos.x]
        elif isinstance(pos, Vector) and len(pos) == 2:
            self.container = [pos.get(0), pos.get(1)]
        else:
            super().__init__(*args)

        assert( len(self) == 2 )
        # self.y = self.container[0]
        # self.x = self.container[1]

    @property
    def y(self):
        return self.get(0)

    @y.setter
    def y(self, value):
        self.set(0, value)

    @property
    def x(self):
        return self.get(1)

    @x.setter
    def x(self, value):
        self.set(1, value)
    def __str__(self):
        return f"(x={self.x}, y={self.y})"
    def __repr__(self):
        return f"Vector2D(x={self.x}, y={self.y})"


    def __add__(self, other):
        if isinstance(other, Vector2D): return Vector2D(self.y + other.y, self.x + other.x)
        else: return Vector(self) + other
    def __mul__(self, other):
        if isinstance(other, Vector2D): return self.x * other.x + self.y * other.y
        if isinstance(other, Number): return Vector2D(self.y * other, self.x * other)
        else: return Vector(self) * other

    def flip(self):
        return Vector2D( list(reversed(self.container)) )

    def __reversed__(self):
        return Vector2D( list(reversed(self.container)) )



class Point2D(Vector2D):
    def __init__(self, *args):
        assert( not isinstance(args[0], str))
        super().__init__(*args)

    def __add__(self, other):
        # print("miaow")
        assert not isinstance(other, Point2D)
        return Point2D(Vector2D(self) + other)

    def __sub__(self, other):
        # print("miaow")
        assert not isinstance(other, Point2D)
        return Point2D(Vector2D(self) - other)




# print( Point2D(0,0) + Point2D(1,1) )


def vectorArea2D(v1, v2):
    assert isinstance(v1, Vector2D) and isinstance(v2, Vector2D)
    originPoint = Vector2D(min(v1.y, v2.y), min(v1.x, v2.x))

    return [originPoint + Vector2D(y, x) for y in range(max(v1.y, v2.y)) for x in range(max(v1.x, v2.x))]

    # # fixes the broken test in eq vector here, for some reason massacres the mazegen algorithm
    # def __eq__(self, other):
    #     if isinstance(other, Vector2D):
    #         return self.x == other.x and self.y == other.y
    #     elif isinstance(other, tuple):
    #         # assert(0)
    #         # print(repr(self), repr(other))
    #         return self.y == other[0] and self.x == other[1]

    # def __add__(self, other):
    #     if isinstance(other, Vector2D):
    #         # print("v+v",self, other)
    #         # print( Vector( (self.y + other.y, self.x + other.x) ) )
    #         return Vector2D((self.y + other.y, self.x + other.x))
    #     elif isinstance(other, tuple):
    #         return Vector2D((self.x + other[0], self.y + other[1]))
    #     elif isinstance(other, str) and other in self.directionDictionary.keys():
    #         return self + self.directionDictionary[other]
    #     else:
    #         raise NotImplementedError

    # def __mul__(self, other):
    #     if isinstance(other, int):
    #         return Vector2D((self.y * other, self.x * other))
    #     elif isinstance(other, Vector2D):
    #         return Vector2D((self.y * other.y, self.x * other.x))
    #     else:
    #         raise NotImplementedError

    # def swapAxis(self):
    #     # print(repr(self))
    #     self.y, self.x = self.x, self.y
    #     # print(repr(self))

# quit()

class TestSum(unittest.TestCase):

    def setUp(self):
        self.v1 = Vector2D((1, 1))
        self.v2 = Vector2D((4, 3))
        self.v3 = Vector2D((3, 4))
        self.v4 = Vector2D(self.v2)
        self.v5 = Vector2D(1, 7)

    def test_vector_initialisation(self):
        # print(repr(Vector2D("down")))
        # print(repr( Vector2D("down")+Vector2D(0,0) ))
        pass
        # print( repr( Vector(0) ) )
        # print( repr( Vector(3,2,1) ) )
        # print( repr( Vector([0,9]) ) )
        # print( repr( Vector( Vector(6,7) ) ) )
        # print( repr( Vector( Vector2D(4.5,2.1) ) ) )

    def test_vector2d_add(self):
        self.assertEqual(self.v1 + self.v2, self.v2 + self.v1)
        self.assertEqual(Vector2D("left") + Vector2D("right"), Vector2D(0,0))
        self.assertEqual(Vector2D("up") + Vector2D("down"), Vector2D(0, 0))
        self.assertEqual(self.v5 + Vector2D("down"), Vector2D(2, 7))
        # self.assertTrue(issubclass(type(Vector2D(3, 2)), Vector))
        # self.assertTrue( isinstance( Vector2D(3,2), Vector ) )


    # def test_eq_vector2d_self(self):
    #     self.assertEqual(self.v2, self.v2)
    #     self.assertTrue( self.v2 == self.v2 ) # equal to self
    #
    #     self.assertTrue( self.v2 == Vector2D((4, 3)) ) # equal to new Vector object with same arguments (from Tuple)
    #     self.assertTrue( self.v2 == Vector2D(4, 3) )  # equal to new Vector object with same arguments (from two integers)
    #     self.assertTrue( self.v2 == Vector2D([4, 3]) )  # equal to new Vector object with same arguments (from two sequence)
    #     self.assertTrue( self.v2 == Vector2D(self.v2) )  # equal to new Vector object with same arguments (from Vector2D)
    #     self.assertEqual( Vector2D("left"), Vector2D(0,-1) )
    #
    #
    # def test_eq_vector2d_other(self):
    #     self.assertEqual( self.v2, (4,3) )
    #     self.assertEqual(self.v2, [4, 3])
    #     self.assertEqual(Vector2D("up"), (-1, 0))
    #     self.assertEqual(Vector2D("down"), Vector(1, 0))
    #     # self.assertTrue(self.v2 == {4, 3})
    #
    # def test_add_vector2d(self):
    #     self.assertEqual( self.v1 + self.v2, self.v2 + self.v1 )
    #     self.assertEqual(Vector2D("left") + Vector2D("right"), Vector2D(0,0))
    #     self.assertEqual(Vector2D("up") + Vector2D("down"), Vector2D(0, 0))
    #
    # def test_subtract_vector2d(self):
    #     self.assertEqual( self.v2 - self.v1, Vector(3,2) )
    #     self.assertEqual( self.v1 - Vector(0,0), self.v1)
    #     self.assertEqual( Vector(0, 0) - self.v1, -1*self.v1)



if __name__ == "__main_":
    unittest.main()