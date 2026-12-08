def build_shot(scene, shot, start, end, helpers):
    if shot["preset"] != "beacon":
        return False
    helpers.lighting(scene, (0.18, 0.25, 0.40))
    helpers.cube(scene, "Salt flats", (0, 0, -.18), (40, 40, .3),
                 helpers.material("Stone", (.27, .31, .42)))
    helpers.cube(scene, "Beacon", (0, 3, 1), (.8, .8, 2),
                 helpers.material("Rust", (.48, .12, .09)))
    helpers.cube(scene, "Lit beacon pane", (0, 3, 2.05), (.56, .56, .32),
                 helpers.material("Amber", (1, .32, .06), emission=2.0))
    helpers.weather(scene, start, end, rain=False)
    return True
