import math
from panda3d.core import Vec3
from direct.showbase.DirectObject import DirectObject

class PlayerController(DirectObject):
    def __init__(self, base, terrain, start_pos):
        super().__init__()
        self.base = base
        self.terrain = terrain
        self.base.camera.setPos(start_pos)
        
        self.heading = 0.0
        self.pitch = 0.0
        self.velocity_z = 0.0
        self.is_on_ground = True
        
        self.keys = {"f": False, "b": False, "l": False, "r": False, "jump": False, "run": False}
        
        # Key bindings
        self.accept("w", self._set_key, ["f", True])
        self.accept("w-up", self._set_key, ["f", False])
        self.accept("s", self._set_key, ["b", True])
        self.accept("s-up", self._set_key, ["b", False])
        self.accept("a", self._set_key, ["l", True])
        self.accept("a-up", self._set_key, ["l", False])
        self.accept("d", self._set_key, ["r", True])
        self.accept("d-up", self._set_key, ["r", False])
        self.accept("space", self._set_key, ["jump", True])
        self.accept("space-up", self._set_key, ["jump", False])
        self.accept("shift", self._set_key, ["run", True])
        self.accept("shift-up", self._set_key, ["run", False])

        self.base.taskMgr.add(self._update, "player-update")

    def _set_key(self, key, val): self.keys[key] = val

    def _update(self, task):
        dt = globalClock.getDt()
        
        # Mouse look
        if self.base.mouseWatcherNode.hasMouse():
            x = self.base.mouseWatcherNode.getMouseX()
            y = self.base.mouseWatcherNode.getMouseY()
            self.heading -= x * 90
            self.pitch = max(-85, min(85, self.pitch + y * 70))
            self.base.win.movePointer(0, self.base.win.getXSize() // 2, self.base.win.getYSize() // 2)
        
        self.base.camera.setHpr(self.heading, self.pitch, 0)

        # Movement logic
        speed = 12.0 if self.keys["run"] else 6.0
        move_dir = Vec3(0, 0, 0)
        rot_rad = math.radians(self.heading)
        fwd = Vec3(-math.sin(rot_rad), math.cos(rot_rad), 0)
        right = Vec3(math.cos(rot_rad), math.sin(rot_rad), 0)

        if self.keys["f"]: move_dir += fwd
        if self.keys["b"]: move_dir -= fwd
        if self.keys["r"]: move_dir += right
        if self.keys["l"]: move_dir -= right

        if move_dir.lengthSquared() > 0:
            move_dir.normalize()
            self.base.camera.setPos(self.base.camera.getPos() + move_dir * speed * dt)

        # Gravity
        pos = self.base.camera.getPos()
        ground_z = self.terrain.get_height_at(pos.x, pos.y) + 1.75
        if self.is_on_ground:
            pos.z = ground_z
            if self.keys["jump"]:
                self.velocity_z = 6.0
                self.is_on_ground = False
        else:
            self.velocity_z -= 15.0 * dt
            pos.z += self.velocity_z * dt
            if pos.z <= ground_z:
                pos.z = ground_z
                self.is_on_ground = True
        
        self.base.camera.setPos(pos)
        return task.cont