# class ElementsMeta(type):
#     def __iter__(cls):
#         # this makes `for e in Elements:` work!
#         return iter((cls.Sand, cls.Lightning, cls.Water))

class Elements:
    __slots__ = 'sand', 'lightning', 'water'
    Sand = 'sand'
    Lightning = 'lightning'
    Water = 'water'
    Types = (Sand, Lightning, Water)

    def __init__(self, sand=0, lightning=0, water=0):
        self.sand = sand
        self.lightning = lightning
        self.water = water

    def items(self):
        # for element_name in self.Types:
        #     yield element_name, getattr(self, element_name)
        return {
            Elements.Sand: self.sand,
            Elements.Lightning: self.lightning,
            Elements.Water: self.water
        }.items()

    def values(self):
        return (getattr(self, element) for element in __class__.__slots__)

    def __iter__(self):
        return iter([self.sand, self.lightning, self.water])

    def __repr__(self):
        return f"Elements(sand={self.sand}, lightning={self.lightning}, water={self.water})"

    def __setattr__(self, name, value):
        if name in self.__slots__:
            super().__setattr__(name, value)
        else:
            raise AttributeError(f"{name} is not a valid element")

    def __getitem__(self, name):
        if name not in self.__slots__:
            raise KeyError(f"{name} is not a valid element")
        return getattr(self, name)

    def __setitem__(self, name, value):
        if name not in self.__slots__:
            raise KeyError(f"{name} is not a valid element")
        setattr(self, name, value)

    def __eq__(self, other):
        if not isinstance(other, Elements):
            return NotImplemented
        return all(getattr(self, n) == getattr(other, n) for n in self.Types)

    def __or__(self, other): # define "merge" behavior, like when using | with dicts
        if not isinstance(other, Elements):
            return NotImplemented
        return Elements(
            sand=other.sand or self.sand,
            lightning=other.lightning or self.lightning,
            water=other.water or self.water,
        )


if __name__ == '__main__':
    data = Elements(0,1,2)

    for name, amount in data.items():
        data[name] += 1

    assert(data == Elements(1,2,3))
    assert(Elements(1,2,3) | Elements(3,2,1) == Elements(3,2,1))