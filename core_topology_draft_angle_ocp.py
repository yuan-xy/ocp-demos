import math
from OCP.gp import gp_Dir, gp_Pln, gp_Ax3, gp, gp_Pnt
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepOffsetAPI import BRepOffsetAPI_DraftAngle
from OCP.Precision import Precision
from OCP.BRep import BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.Geom import Geom_Plane
from OCP.TopoDS import TopoDS

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

S = BRepPrimAPI_MakeBox(200.0, 300.0, 150.0).Shape()
adraft = BRepOffsetAPI_DraftAngle(S)
topExp = TopExp_Explorer()
topExp.Init(S, TopAbs_FACE)
while topExp.More():
    shape = topExp.Current()
    face = TopoDS.Face_s(shape)
    # Get surface - should be a Geom_Plane for planar faces
    surf = BRep_Tool.Surface_s(face)
    # Check if it's a plane
    if isinstance(surf, Geom_Plane):
        pln = surf.Pln()
        dirf = pln.Axis().Direction()
    else:
        # Not a plane, skip
        topExp.Next()
        continue
    ddd = gp_Dir(0, 0, 1)
    if dirf.IsNormal(ddd, 1e-7):  # Angular tolerance
        # Create XY plane
        adraft.Add(face, ddd, math.radians(15), gp_Pln(gp_Pnt(0,0,0), gp_Dir(0,0,1)))
    topExp.Next()
adraft.Build()
show_object(adraft.Shape(), color=blue_color())

show_all()