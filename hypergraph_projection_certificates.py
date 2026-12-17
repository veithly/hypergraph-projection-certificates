"""Sufficient exact certificates for binary projection rigidity.

Vertices are 0..order-1. Families contain unordered distinct triples.
The first proof component finds a covering shadow or a single admissible
missing pair. The second canonically refines codegree signatures.
"""

from collections import Counter
from itertools import combinations


def _families(order, colors):
    if type(order) is not int or order < 3:
        raise ValueError("order must be an integer at least three")
    out = []
    for edges in colors:
        family = set()
        for edge in edges:
            e = tuple(edge)
            if (len(e) != 3 or any(type(x) is not int or not 0 <= x < order for x in e)
                    or len(set(e)) != 3):
                raise ValueError("each edge must contain three distinct vertices")
            family.add(tuple(sorted(e)))
        out.append(family)
    return out


def _partition(signatures):
    rank = {key: i for i, key in enumerate(sorted(set(signatures)))}
    return tuple(rank[key] for key in signatures)


def projection_certificate(order, colors):
    """Return (supporting family, missing pair or None, canonical classes).

    None means the sufficient test abstained, not that rigidity failed.
    The argument requires preservation of every supplied color family.
    """
    families = _families(order, colors)
    pairs = set(combinations(range(order), 2))
    codegrees, degrees, support = [], [], None
    for b, family in enumerate(families):
        co = Counter(ab for e in family for ab in combinations(e, 2))
        de = Counter(i for e in family for i in e)
        codegrees.append(co)
        degrees.append(de)
        missing = pairs - co.keys()
        if support is None:
            if not missing:
                support = (b, None)
            elif len(missing) == 1 and order >= 4:
                a, c = next(iter(missing))
                ca = {tuple(i for i in e if i != a) for e in family if a in e}
                cc = {tuple(i for i in e if i != c) for e in family if c in e}
                if ca - cc and cc - ca:
                    support = (b, (a, c))
    if support is None:
        return None
    classes = _partition([tuple(d[i] for d in degrees) for i in range(order)])
    while len(set(classes)) < order:
        signatures = []
        for i in range(order):
            pairsig = [(classes[j], tuple(co[tuple(sorted((i, j)))] for co in codegrees))
                       for j in range(order) if i != j]
            signatures.append((classes[i], tuple(sorted(pairsig))))
        new_classes = _partition(signatures)
        if len(set(new_classes)) == len(set(classes)):
            return None
        classes = new_classes
    return (*support, classes)
