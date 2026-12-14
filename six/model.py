"""Original six-axis geometry. SI units. Shared between Webots and MuJoCo."""
from pathlib import Path
import math
ROOT=Path("build/six")
PICK=(.435,-.16,.023)
GOAL=(.435,.16,.023)
AXES=["0 0 1","0 1 0","0 1 0","1 0 0","0 1 0","0 0 1"]
OFF=["0 0 .435","0 0 0",".34 0 0",".30 0 0","0 0 0","0 0 0"]
WHITE=".8 .87 .93"
NAVY=".045 .095 .16"
TEAL=".025 .67 .69"
GOLD="1 .59 .10"
BLUE=".09 .47 1"
def shape(p,geom,color,rot="0 0 1 0"):
    return f"Pose {{ translation {p} rotation {rot} children [ Shape {{ appearance PBRAppearance {{ baseColor {color} roughness .37 metalness .13 }} geometry {geom} }} ] }}\n"
def box(p,size,c):
    return shape(p,"Box { size "+size+" }",c)
def cyl(p,r,h,c,a="0 0 1 0"):
    return shape(p,f"Cylinder {{ radius {r} height {h} subdivision 40 }}",c,a)
def joint(i):
    if i==6:
        parts=cyl("0 0 -.045",.022,.09,WHITE)+cyl("0 0 -.091",.021,.02,TEAL)+box("0 0 -.118",".043 .091 .036",NAVY)
        for k,s in enumerate((-1,1)):
            parts+=f'''SliderJoint {{
 jointParameters JointParameters {{ axis 0 {s} 0 }}
 device [ LinearMotor {{ name "finger{k}" maxVelocity 1 maxForce 10 }} PositionSensor {{ name "gap{k}" }} ]
 endPoint Solid {{ name "pad{k}" translation 0 {s*.022} -.158
 children [ {box("0 0 0",".016 .009 .065",WHITE)} {box(f"0 {-s*.005} -.02",".016 .002 .022",GOLD)} ] }}
}}\n'''
        return parts
    parts=""
    if i in (1,2):
        l=(.34,.30)[i-1]
        parts+=cyl(f"{l/2} 0 0",.03 if i==1 else .024,l,WHITE,"0 1 0 1.570796")
        parts+=cyl(f"{l*.72} 0 0",.031 if i==1 else .025,.03,TEAL,"0 1 0 1.570796")
        parts+=cyl("0 0 0",.047,.087,NAVY,"1 0 0 1.570796")
        parts+=cyl("0 0 0",.035,.09,WHITE,"1 0 0 1.570796")
        parts+=cyl("0 0 0",.017,.092,TEAL,"1 0 0 1.570796")
    if i==4:
        parts+=cyl("0 0 0",.035,.074,NAVY,"1 0 0 1.570796")+cyl("0 0 0",.018,.077,TEAL,"1 0 0 1.570796")
    return f'''HingeJoint {{
 jointParameters HingeJointParameters {{ axis {AXES[i]} anchor {OFF[i]} }}
 device [ RotationalMotor {{ name "m{i}" maxVelocity 1000 maxTorque 50 }} PositionSensor {{ name "q{i}" }} ]
 endPoint DEF L{i} Solid {{ name "axis{i}" translation {OFF[i]}
 children [ {parts} {joint(i+1)} ] }}
}}\n'''
def generate():
    ROOT.mkdir(exist_ok=True,parents=True)
    w="""#VRML_SIM R2027a utf8
WorldInfo { basicTimeStep 10 randomSeed 17 optimalThreadCount 1 }
Viewpoint { orientation -.202 .202 .9583 1.613 position .30 -1.73 1.04 fieldOfView .965 }
Background { skyColor [ .035 .066 .108 ] }
DirectionalLight { direction -.45 .42 -1 intensity 1.8 ambientIntensity .69 }
DirectionalLight { direction .6 -.3 -.8 intensity .6 }
Solid { translation .32 0 -.025 children [
 Shape { appearance PBRAppearance { baseColor .19 .29 .37 roughness .65 metalness .1 }
 geometry DEF TOP Box { size 1.16 .90 .05 } } ] boundingObject USE TOP }
"""
    w+=box(".32 0 -.072","1.12 .86 .05",NAVY)+box(".32 0 -.051","1.14 .88 .005",TEAL)
    w+=box(".44 0 .0006",".46 .61 .001",NAVY)
    for j in range(9):
        w+=box(f"{.24+.05*j} 0 .0013",".001 .6 .0003",".14 .23 .29")
    for j in range(-5,6):
        w+=box(f".44 {j*.05} .0013",".45 .001 .0003",".14 .23 .29")
    for y,c in [(-.16,GOLD),(.16,TEAL)]:
        for d in (-1,1):
            w+=box(f".435 {y+d*.055} .002",".115 .005 .002",c)+box(f"{.435+d*.055} {y} .002",".005 .11 .002",c)
    w+=cyl("0 0 .034",.112,.068,WHITE)+cyl("0 0 .071",.094,.014,TEAL)
    w+=cyl("0 0 .25",.054,.35,WHITE)+cyl("0 0 .352",.056,.065,NAVY)
    w+=box("-.10 .27 .147",".039 .039 .29",WHITE)+box("-.10 .27 .32",".245 .04 .157",NAVY)
    w+=box("-.10 .248 .32",".22 .002 .13",".07 .17 .23")
    for j,h in enumerate([.03,.062,.087,.055,.077,.032]):
        w+=box(f"{-.18+j*.031} .245 {.273+h/2}",f".016 .004 {h}",TEAL)
    w+='''DEF TOKEN Solid { name "token" translation .435 -.16 .02
 children [ Shape { appearance PBRAppearance { baseColor .07 .45 1 roughness .4 metalness 0 }
 geometry DEF CUBE Box { size .034 .034 .036 } } ]
 boundingObject USE CUBE physics Physics { density -1 mass .04 } }
Robot { name "faultbench" supervisor TRUE controller "<extern>" children [
'''+joint(0)+"] }\n"
    (ROOT/"transfer.wbt").write_text(w,encoding="ascii")
    xml='<mujoco><compiler angle="radian"/><option timestep=".002"/><worldbody><geom type="plane" size="1 1 .01"/>'
    for i in range(6):
        xml+=f'<body name="axis{i}" pos="{OFF[i]}"><joint name="j{i}" axis="{AXES[i]}"/><inertial pos="0 0 0" mass=".1" diaginertia=".01 .01 .01"/>'
    xml+='<site name="tcp" pos="0 0 -.18"/>'
    for s in (-1,1):
        xml+=f'<body pos="0 {s*.022} -.158"><joint type="slide" axis="0 {s} 0"/><geom type="box" size=".008 .0045 .0325" mass=".02" contype="0" conaffinity="0"/></body>'
    xml+='</body>'*6+'<body name="token" pos=".435 -.16 .02"><freejoint/><geom type="box" size=".017 .017 .018" mass=".04"/></body></worldbody></mujoco>'
    (ROOT/"transfer.xml").write_text(xml)
if __name__=="__main__":generate()
