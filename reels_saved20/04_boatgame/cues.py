WH, YE = (255,255,255,255), (255,210,63,255)
def lay(i, big, sub): a = 165+75*(i-1); return dict(a=a+6, b=(a+75 if i < 7 else 718), y=250, stagger=3, lines=[(f"{i} of 7", 46, WH), (big, 138, WH), (sub, 62, YE)])
CUES = [dict(a=-40, b=74, y=270, stagger=4, lines=[("You ask AI for", 100, WH), ("a boat game.", 124, YE)]), dict(a=80, b=163, y=270, stagger=5, lines=[("And you get", 100, WH), ("this.", 150, YE)]),
 lay(1,"Meshes","real shapes, not boxes"), lay(2,"Materials","paint, rock and leather"), lay(3,"Sunlight","one sun, real shadows"), lay(4,"Water","ripples and reflections"), lay(5,"Wake","foam and flying spray"), lay(6,"Haze","far things fade out"), lay(7,"Camera","low, wide and shaky"),
 dict(a=726, b=809, y=70, stagger=3, lines=[("First try", 84, WH)]), dict(a=740, b=809, y=1010, stagger=3, lines=[("7 layers later", 84, YE)]),
 dict(a=815, b=900, y=280, stagger=4, lines=[("Which layer", 112, WH), ("did the most?", 112, YE), ("@jeffs_builds_", 54, WH)])]
