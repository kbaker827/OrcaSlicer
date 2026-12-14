import sys
s = 20.0
v = [(x, y, z) for x in (0, s) for y in (0, s) for z in (0, s)]
f = [(0,2,3),(0,3,1),(4,5,7),(4,7,6),(0,1,5),(0,5,4),(2,6,7),(2,7,3),(0,4,6),(0,6,2),(1,3,7),(1,7,5)]
with open(sys.argv[1], "w") as o:
    o.write("solid cube\n")
    for a, b, c in f:
        o.write(" facet normal 0 0 0\n  outer loop\n")
        for i in (a, b, c):
            o.write("   vertex %g %g %g\n" % v[i])
        o.write("  endloop\n endfacet\n")
    o.write("endsolid cube\n")
