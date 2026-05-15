import random
import math
from pathlib import Path
from panda3d.core import Filename, Point3

class ForestGenerator:
    def __init__(self, base, asset_dir, terrain):
        self.base = base
        self.terrain = terrain
        self.root = base.render.attachNewNode("forest_root")

        tree_folder = asset_dir / "tree"
        tree_files = list(tree_folder.glob("*.glb"))

        if not tree_files:
            print("Error: Put your .glb files into texture/tree/")
            return

        tree_masters = []
        for path in tree_files:
            model = self.base.loader.loadModel(Filename.fromOsSpecific(str(path)))
            if model:
                mn = Point3()
                mx = Point3()
                model.calcTightBounds(mn, mx)
                tree_masters.append((model, mn.z))

        if not tree_masters:
            return

        placed = []
        target = 1400
        attempts = 0

        while len(placed) < target and attempts < target * 12:
            attempts += 1
            angle = random.uniform(0, math.pi * 2)
            dist  = random.uniform(14, 400)
            x = math.cos(angle) * dist
            y = math.sin(angle) * dist

            # Minimum spacing - close trees denser, far trees can overlap more
            min_gap = 4.0 if dist < 150 else 6.0
            too_close = any(
                math.sqrt((x - px)**2 + (y - py)**2) < min_gap
                for px, py in placed[-100:]
            )
            if too_close:
                continue

            z = terrain.get_height_at(x, y)

            # Consistent large scale everywhere - far trees same size as near
            # so they have sharp clear silhouettes on the horizon
            scale = random.uniform(0.065, 0.095)

            model, bottom = random.choice(tree_masters)
            node = self.root.attachNewNode(f"tree_{len(placed)}")
            model.instanceTo(node)
            node.setScale(scale)
            node.setH(random.uniform(0, 360))

            z_offset = bottom * scale
            node.setPos(x, y, z - z_offset)
            placed.append((x, y))

        print(f"Forest: {len(placed)} trees planted.")
        self.root.flattenStrong()