"""Generate the visual board while preserving the validated arm's dynamics."""
from pathlib import Path

def shape(pos,geom,col,glow=False):
    extra=f"emissiveColor {col}" if glow else ""
    return f"Pose {{ translation {pos} children [ Shape {{ appearance PBRAppearance {{ baseColor {col} {extra} roughness .5 metalness 0 }} geometry {geom} }} ] }}"

def box(x,y,z,s,c):
    return shape(f"{x} {y} {z}",f"Box {{ size {s} }}",c)

def disc(pos,r,h,c,glow=False):
    return shape(pos,f"Cylinder {{ radius {r} height {h} subdivision 48 }}",c,glow)

def generate():
    world=Path("worlds/arm.wbt").read_text()
    world=world.replace("0 1 0 1.570796","-0.4522 0.4522 0.7688 1.8358").replace("0.36 0 2.85","0.40 -0.76 1.84")
    world=world.replace("0.10 0.18 0.25","0.04 0.08 0.13")
    dark=".055 .14 .20"
    board=[box(.4,.18,.001,"1.14 .82 .02",".19 .32 .42"),
           box(.4,.18,.014,"1.1 .78 .012",dark),
           box(.4,.49,.022,"1.1 .132 .002",".54 .065 .085"),
           box(.4,.425,.025,"1.10 .002 .002","1 .32 .24")]
    for i in range(-1,10):
        board.append(box(i/10,.11,.021,".001 .62 .001",".17 .34 .41"))
    for i in range(-2,5):
        board.append(box(.4,i/10,.021,"1.07 .001 .001",".17 .34 .41"))
    for i in range(26):
        board.append(box(-.105+.04*i,.445,.0245,".02 .004 .001","1 .56 .39"))
    for x in [-.12,.92]:
        for y in [-.18,.53]:
            board.append(disc(f"{x} {y} .026",.012,.006,".65 .73 .78"))
    board.append('DEF TARGET Pose { translation .8 0 .03 children [ '+
                 disc("0 0 0",.034,.003,".2 .95 .54",True)+
                 disc("0 0 .003",.027,.003,dark)+
                 disc("0 0 .006",.005,.003,".2 .95 .54",True)+" ] }")
    world=world.replace("DEF ARM Robot","\n".join(board)+"\nDEF ARM Robot")
    tip=disc(".35 0 -.084",.009,.105,".7 .8 .85")+disc(".35 0 -.141",.014,.015,"1 .67 .1",True)
    tip+=disc(".35 0 .044",.014,.008,"1 .67 .1",True)
    world=world.replace("Pose { translation 0.35 0 0 children",tip+" Pose { translation 0.35 0 0 children")
    Path("worlds/phantom.wbt").write_text(world,encoding="ascii")

if __name__=="__main__":
    generate()
