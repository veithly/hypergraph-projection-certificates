# Hypergraph Projection Certificates

An exact, sufficient rigidity test for binary operations on a finite set
preserving several undirected, loopless, 3-uniform relations. No dependency
other than Python 3.10+.

Each color is a collection of triples on `0, …, order-1`. A binary operation
preserves a color when applying it to any two ordered versions of that color's
edges gives another ordered edge of the same color. A returned certificate
means that the two coordinate projections are the only such operations.
A return of `None` means that the test abstained.

```python
>>> from itertools import combinations
>>> from hypergraph_projection_certificates import projection_certificate
>>> all_edges = list(combinations(range(4), 3))
>>> projection_certificate(4, [all_edges]) is None
True
>>> projection_certificate(4, [all_edges, [(0,1,2)], [(0,1,3)], [(0,2,3)]])[:2]
(0, None)

```

The return fields are the supporting color index, its single missing shadow
pair (or `None` for a complete shadow), and canonically refined vertex
classes. The algorithm allows one missing shadow pair only if both endpoints
have a distinct incident context. The shadow forces every binary operation's
diagonal to be a unary automorphism: a hypothetical fold of the two
exceptional endpoints would lose fewer triples than the image must omit.
Simultaneous degree/codegree refinement fixes that diagonal when all classes
are singletons. On fully adjacent vertices, cross-coordinate separation forces
one projection orientation; the separating contexts force the same orientation
at exceptional endpoints.

Run `python -m unittest -v` and `python -m doctest README.md`.
