import math
from panda3d.core import (GeomVertexFormat, GeomVertexData, GeomVertexWriter,
                          GeomTriangles, Geom, GeomNode, NodePath)

class Terrain:
    def __init__(self, base, size=600, res=50):
        self.base = base
        self.size = size
        self.res  = res

        self.hmap = [
            [(math.sin(ix / 5.0) * math.cos(iy / 5.0) * 2.0) for ix in range(res + 1)]
            for iy in range(res + 1)
        ]

        self.node = self._build_mesh()
        self.node.reparentTo(base.render)

        # Dark earthy ground - sunset shadow tone
        self.node.setColor(0.10, 0.14, 0.06, 1.0)
        self.node.setTransparency(0)

    def get_height_at(self, x, y):
        grid_x = int((x + self.size / 2) / (self.size / self.res))
        grid_y = int((y + self.size / 2) / (self.size / self.res))
        grid_x = max(0, min(self.res, grid_x))
        grid_y = max(0, min(self.res, grid_y))
        return self.hmap[grid_y][grid_x]

    def _build_mesh(self):
        fmt      = GeomVertexFormat.getV3n3cp()
        vdata    = GeomVertexData("terrain", fmt, Geom.UHStatic)
        v_writer = GeomVertexWriter(vdata, "vertex")
        n_writer = GeomVertexWriter(vdata, "normal")

        step   = self.size / self.res
        offset = self.size / 2
        for iy in range(self.res + 1):
            for ix in range(self.res + 1):
                vz = self.hmap[iy][ix]
                v_writer.addData3(ix * step - offset, iy * step - offset, vz)
                n_writer.addData3(0, 0, 1)

        tris = GeomTriangles(Geom.UHStatic)
        for iy in range(self.res):
            for ix in range(self.res):
                r1, r2 = iy * (self.res + 1), (iy + 1) * (self.res + 1)
                tris.addVertices(r1 + ix,     r2 + ix,     r1 + ix + 1)
                tris.addVertices(r1 + ix + 1, r2 + ix,     r2 + ix + 1)

        geom  = Geom(vdata)
        geom.addPrimitive(tris)
        gnode = GeomNode("terrain_mesh")
        gnode.addGeom(geom)
        return NodePath(gnode)