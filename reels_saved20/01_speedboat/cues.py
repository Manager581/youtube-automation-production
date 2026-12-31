WH, YE = (255,255,255,255), (255,210,63,255)
def word(a, b, n, big, sub, sz=138): return dict(a=a, b=b, y=250, stagger=4, lines=[(f"{n} of 6", 46, WH), (big, sz, WH), (sub, 62, YE)])
CUES = [dict(a=-40, b=88, y=270, stagger=4, lines=[("This boat", 104, WH), ("never speeds up.", 104, YE)]), dict(a=26, b=163, y=(520), stagger=2, lines=[("No AI video. All code.", 48, WH)]),
 dict(a=92, b=163, y=290, stagger=4, lines=[("Same boat. Same speed.", 70, WH), ("Only the camera changes.", 70, YE)]),
 word(168,253,1,"Chase cam","follow from behind"), word(258,343,2,"Camera lag","let it pull away"), word(348,433,3,"Low pass","skim the water"), word(438,523,4,"Banking","lean into the turn"), word(528,613,5,"FOV kick","snap to a wide lens"), word(618,703,6,"Speed ramp","now the clock changes"),
 dict(a=709, b=780, y=290, stagger=4, lines=[("Save these", 118, WH), ("6 camera words", 118, YE), ("@jeffs_builds_", 54, WH)])]
