from __future__ import annotations
import sys
from pathlib import Path
from panda3d.core import loadPrcFileData, AntialiasAttrib, Vec3, WindowProperties, TextNode
from panda3d.core import GeomVertexFormat, GeomVertexData, GeomVertexWriter, GeomTriangles, Geom, GeomNode
import math

loadPrcFileData("", "window-title 3D Forest Sunset")
loadPrcFileData("", "win-size 1920 1080")
loadPrcFileData("", "sync-video #t")
loadPrcFileData("", "shadow-depth-bits 24")
loadPrcFileData("", "multisamples 2")
loadPrcFileData("", "framebuffer-multisample 1")
loadPrcFileData("", "depth-bits 24")

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText
try:
    import gltf
except ImportError:
    pass

from terrain import Terrain
from lighting import LightingSystem
from forest_generator import ForestGenerator
from player_controller import PlayerController

class ForestApp(ShowBase):
    def __init__(self):
        super().__init__()
        self.render.setAntialias(AntialiasAttrib.MAuto)

        # Background/horizon color - brighter orange
        self.setBackgroundColor(0.98, 0.55, 0.15)

        self.terrain = Terrain(self)
        self.lighting = LightingSystem(self)
        self._setup_skydome()

        asset_path = Path(__file__).parent / "texture"
        self.forest = ForestGenerator(self, asset_path, self.terrain)

        spawn_z = self.terrain.get_height_at(0, 0) + 1.75
        self.player = PlayerController(self, self.terrain, Vec3(0, 0, spawn_z))

        props = WindowProperties()
        props.setCursorHidden(True)
        props.setMouseMode(WindowProperties.M_confined)
        self.win.requestProperties(props)
        self.disableMouse()

        self.accept("escape", sys.exit)
        self._setup_ui()

    def _setup_skydome(self):
        """Procedural dome with a sunset gradient - deep purple at top, bright orange-yellow at horizon."""
        format_ = GeomVertexFormat.getV3c4()
        vdata = GeomVertexData("skydome", format_, Geom.UHStatic)
        vertex = GeomVertexWriter(vdata, "vertex")
        color  = GeomVertexWriter(vdata, "color")

        # Top: deep purple-blue  |  Bottom: bright orange-yellow
        top_c = (0.18, 0.06, 0.28, 1.0)
        bot_c = (1.00, 0.52, 0.08, 1.0)

        radius, rings, segments = 500, 12, 24
        for r in range(rings + 1):
            phi    = (math.pi / 2.0) * (r / rings)
            z      = radius * math.cos(phi)
            ring_r = radius * math.sin(phi)
            t      = r / rings
            curr_c = [top_c[i] * (1 - t) + bot_c[i] * t for i in range(4)]
            for s in range(segments + 1):
                theta = (2.0 * math.pi) * (s / segments)
                vertex.addData3(ring_r * math.cos(theta), ring_r * math.sin(theta), z)
                color.addData4(*curr_c)

        tris = GeomTriangles(Geom.UHStatic)
        for r in range(rings):
            for s in range(segments):
                i0, i1 = r * (segments + 1) + s, r * (segments + 1) + s + 1
                i2, i3 = (r + 1) * (segments + 1) + s, (r + 1) * (segments + 1) + s + 1
                tris.addVertices(i0, i2, i1)
                tris.addVertices(i1, i2, i3)

        geom = Geom(vdata)
        geom.addPrimitive(tris)
        node = GeomNode("skydome")
        node.addGeom(geom)
        self.skydome = self.render.attachNewNode(node)
        self.skydome.setLightOff()
        self.skydome.setFogOff()
        self.skydome.setBin("background", 0)
        self.skydome.setDepthWrite(False)

    def _setup_ui(self):
        self.fps_text = OnscreenText(
            text="FPS: 0", pos=(-1.3, 0.9), scale=0.06,
            fg=(1, 1, 1, 1), align=TextNode.ALeft, mayChange=True
        )
        self.taskMgr.add(
            lambda t: [self.fps_text.setText(f"FPS: {round(globalClock.getAverageFrameRate())}"), t.cont][1],
            "ui"
        )

if __name__ == "__main__":
    ForestApp().run()