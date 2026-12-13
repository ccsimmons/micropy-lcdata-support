"""Fireplace API-1 package using LCData's shared rendering service."""
def create(context, settings):
    scene=context.fireplace()
    class Module:
        caption=scene.caption
        def enter(self): scene.enter()
        def exit(self): scene.exit()
        def update(self, elapsed_ms, display): scene.update(elapsed_ms,display)
        def configure(self, values):
            if values!={}: raise ValueError('Fireplace package has no custom settings')
        def close(self): pass
    return Module()
