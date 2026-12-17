import itertools
import random
import unittest

from hypergraph_projection_certificates import projection_certificate


def brute_automorphisms(n, colors):
    return [p for p in itertools.permutations(range(n))
            if all(all(tuple(sorted(p[i] for i in e)) in edges for e in edges)
                   for edges in colors)]


def exact_small_operations(n, colors):
    # Independent finite CSP: all ordered triples in each coordinate input.
    relations = [set(q for e in E for q in itertools.permutations(e)) for E in colors]
    cells = [(i, j) for i in range(n) for j in range(n)]
    clauses = {q: [] for q in cells}
    unary = [p for p in itertools.product(range(n), repeat=n)
             if all(tuple(p[i] for i in e) in E for E in relations for e in E)]
    for E in relations:
        for e, f in itertools.product(E, repeat=2):
            box = tuple(zip(e, f))
            for q in box:
                clauses[q].append((box, E))
    output = []
    for d in unary:
        assignment = {(i,i): d[i] for i in range(n)}
        def search(rest):
            if not rest:
                output.append(tuple(assignment[q] for q in cells))
                return
            scored = []
            for q in rest:
                domain = []
                for x in range(n):
                    ok = True
                    for box, E in clauses[q]:
                        a = tuple(x if p == q else assignment.get(p) for p in box)
                        if all(v is not None for v in a) and a not in E:
                            ok = False
                            break
                    if ok:
                        domain.append(x)
                scored.append((len(domain),-len(clauses[q]),q,domain))
            _, _, q, domain = min(scored)
            for x in domain:
                assignment[q] = x
                search(rest-{q})
                del assignment[q]
        search(set(cells)-assignment.keys())
    return output


class TestProjectionCertificates(unittest.TestCase):
    def test_complete(self):
        all_edges = list(itertools.combinations(range(4),3))
        colors = [all_edges, [(0,1,2)], [(0,1,3)], [(0,2,3)]]
        cert = projection_certificate(4, colors)
        self.assertEqual(cert[:2], (0,None))
        self.assertEqual(len(set(cert[2])), 4)

    def test_one_missing(self):
        h = [(0,2,3),(0,2,4),(0,2,5),(0,3,5),(0,4,5),(1,2,3),(1,2,4),
             (1,2,5),(1,3,4),(1,3,5),(2,3,4),(2,3,5),(3,4,5)]
        o = [(0,2,3),(0,2,4),(0,4,5),(1,3,4),(1,3,5),(2,3,4),(3,4,5)]
        self.assertEqual(projection_certificate(6,[h,o])[:2],(0,(0,1)))
        self.assertEqual(brute_automorphisms(6,[set(h),set(o)]),[tuple(range(6))])
        self.assertCountEqual(exact_small_operations(6,[h,o]), [
            tuple(i for i in range(6) for _ in range(6)),
            tuple(j for _ in range(6) for j in range(6)),
        ])

    def test_abstains(self):
        self.assertIsNone(projection_certificate(5, [itertools.combinations(range(5),3)]))
        self.assertIsNone(projection_certificate(4, [[(0,2,3),(1,2,3)],[(0,2,3)]]))
        self.assertIsNone(projection_certificate(5, [[(0,1,2)]]))

    def test_input_validation(self):
        for edges in [[(0,0,1)],[(0,1,4)],[(0,1)],[(0,1,True)]]:
            with self.assertRaises(ValueError):
                projection_certificate(4,[edges])
        with self.assertRaises(ValueError):
            projection_certificate(2,[])

    def test_permutation_differential(self):
        r = random.Random(615)
        cert_count = 0
        U = list(itertools.combinations(range(6),3))
        for _ in range(160):
            h = {e for e in U if r.random() < .75}
            o = {e for e in U if r.random() < .43}
            cert = projection_certificate(6,[h,o])
            if cert:
                cert_count += 1
                self.assertEqual(brute_automorphisms(6,[h,o]),[tuple(range(6))])
        self.assertGreater(cert_count, 80)

    def test_exact_operation_differential(self):
        all_edges = list(itertools.combinations(range(4),3))
        colors = [all_edges, [(0,1,2)], [(0,1,3)], [(0,2,3)]]
        self.assertCountEqual(exact_small_operations(4,colors),[
            tuple(i for i in range(4) for j in range(4)),
            tuple(j for i in range(4) for j in range(4)),
        ])


if __name__ == '__main__':
    unittest.main()
