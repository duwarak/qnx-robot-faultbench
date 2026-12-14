"""Editable SVG control and evidence diagram for the marker bench."""
from figures import start, path, box, dot, text, save, INK, TEAL, VIOLET, MUTED, PAPER, ICE, EDGE, svg

def arrow(d,x,y,direction="right",proposed=False):
    c = VIOLET if proposed else TEAL
    path(d,c,4,proposed)
    angle = {"right":0,"down":90,"left":180,"up":270}[direction]
    svg.append(f'<path transform="translate({x} {y}) rotate({angle})" d="M0 0L-16 -8V8Z" fill="{c}"/>')

def node(x,y,w,title,a,b,fill=PAPER):
    box(x,y,w,115,fill,EDGE,10)
    text(x+17,y+32,title,24,INK,True)
    text(x+17,y+65,a,20,MUTED)
    text(x+17,y+93,b,20,MUTED)

def middle(x,y,s,size=19,c=TEAL):
    text(x,y,s,size,c,True,"middle")

def render():
    start("Windows marker control loop and QNX cross-build",1110)
    text(38,48,"FAULTBENCH    /    SYSTEM ARCHITECTURE",21,TEAL,True)
    text(38,106,"One controller, two simulation engines",46,INK,True)
    arrow("M969 53h70",1039,53)
    text(1053,61,"Verified on Windows",21,INK,True)
    arrow("M969 93h70",1039,93,proposed=True)
    text(1053,101,"Proposed guest execution",21,VIOLET,True)
    box(28,143,1384,719,"#e8f0f3","#c1d3dc",20)
    text(53,182,"WINDOWS HOST    /    4 ms simulated step    /    One engine per trial",22,INK,True)
    # The state return and applied-command path wrap the C process.
    arrow("M1200 274V228H237V274",237,274,"down")
    box(417,205,606,42,"#e8f0f3","#e8f0f3")
    middle(720,234,"Feedback    /    joint angles (rad) and distal link pose",21)
    for x,w,title,sub in [(49,378,"01    Trial runner","VS Code   /   Python"),
                          (531,378,"02    C controller","MSVC   /   local process"),
                          (1013,378,"03    Virtual plant","Webots   /   MuJoCo")]:
        box(x,276,w,493,"white",EDGE)
        text(x+19,314,title,26,INK,True)
        text(x+19,344,sub,20,MUTED)
    node(67,368,342,"Build observation","Seed, mode, motion frequency","Angles + velocity (rad/s)")
    node(67,500,342,"Inject state delay","0, 8 or 16 ms observation age","Sequence and times in µs")
    node(67,632,342,"Check reply and apply","Identity, expiry, torque bounds","Reject → zero  /  weak → 50%")
    node(549,368,342,"Validate FB1 frame","Age ≤ 8 ms  /  late ≤ 4 ms","Order, ranges, finite values",ICE)
    node(549,500,342,"Compute torque","Inverse dynamics + PD","Bounded gain and travel cap",ICE)
    node(549,632,342,"Enforce limits","±9 and ±3 N·m  /  4 ms budget","Echo IDs, status and timing",ICE)
    arrow("M237 483v16",237,499,"down")
    arrow("M409 554H478V425H548",548,425)
    middle(471,399,"FB1")
    middle(469,594,"Pipe",18)
    arrow("M720 483v16",720,499,"down")
    arrow("M720 615v16",720,631,"down")
    arrow("M549 690H410",410,690,"left")
    middle(479,667,"Reply")
    middle(479,719,"N·m",18)
    # Robot and exclusion strip use original SVG primitives.
    box(1032,368,340,124,INK,INK)
    path("M1048 390H1356","#dd7860",13)
    path("M1082 465L1190 415","#36c3c0",22)
    path("M1190 415L1322 439","#ffa85d",19)
    for a,b,r in [(1082,465,16),(1190,415,13),(1322,439,9)]:
        dot(a,b,r,"#ddebf2")
    dot(1322,439,6,"#ffbf29")
    node(1032,505,340,"Webots R2027a","Primary board and recording","4 ms rigid-body integration")
    node(1032,632,340,"MuJoCo 4.1.0","Separate matched runs","4 ms or two 2 ms substeps")
    arrow("M237 747V811H1202V770",1202,770,"up")
    box(407,790,626,40,"#e8f0f3","#e8f0f3")
    middle(720,818,"Applied torque (N·m)    /    advance one simulation step",21)
    box(30,883,1380,86,INK,INK)
    text(52,918,"TRIAL LOG",20,"#93e6d4",True)
    text(52,949,"90,000 ticks",20,"white")
    text(252,918,"Simulation clock",22,"white",True)
    text(252,949,"Observe, apply, now (µs)",20,"#d5e7ea")
    text(619,918,"Host wall clock",22,"white",True)
    text(619,949,"Compute time and pipe RTT",20,"#d5e7ea")
    text(1025,918,"Workspace scoring",22,"white",True)
    text(1025,949,"RMSE and marker clearance (mm)",20,"#d5e7ea")
    box(30,988,662,96,"white",EDGE)
    text(49,1026,"Verified build    /    QNX SDP 8",24,INK,True)
    text(49,1060,"qcc   →   x86-64 ELF   /   QNX loader inspected",21,MUTED)
    arrow("M695 1035H792",792,1035,proposed=True)
    box(797,988,612,96,"#f3eff8",VIOLET,12,True)
    text(817,1026,"Proposed    /    QNX guest in QEMU",24,VIOLET,True)
    text(817,1060,"Periodic release and guest timing remain untested",21,MUTED)
    save("system")

if __name__=="__main__":
    render()
