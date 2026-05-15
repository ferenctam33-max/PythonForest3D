from panda3d.core import DirectionalLight, AmbientLight, Vec4, Fog

class LightingSystem:
    def __init__(self, base):
        # Single sunset sun - strong, from one side only
        sun = DirectionalLight("sun")
        sun.setColor(Vec4(1.6, 0.70, 0.20, 1.0))  # deep golden orange

        sun_np = base.render.attachNewNode(sun)
        # Sun comes from the left-front at very low angle
        sun_np.setHpr(-60, -15, 0)
        base.render.setLight(sun_np)

        # Very dark ambient - shadow side stays deep and dark
        amb = AmbientLight("ambient")
        amb.setColor(Vec4(0.10, 0.07, 0.04, 1.0))
        base.render.setLight(base.render.attachNewNode(amb))

        # Sunset fog - rich orange, fades horizon naturally
        fog = Fog("sunset_fog")
        fog.setColor(0.92, 0.50, 0.12)
        fog.setLinearRange(120, 380)
        base.render.setFog(fog)

        base.render.setShaderAuto()