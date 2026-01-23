from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.GeomAbs import GeomAbs_Arc
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeEvolved

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

def evolved_shape():
    P = BRepBuilderAPI_MakePolygon()
    P.Add(gp_Pnt(0.0, 0.0, 0.0))
    P.Add(gp_Pnt(200.0, 0.0, 0.0))
    P.Add(gp_Pnt(200.0, 200.0, 0.0))
    P.Add(gp_Pnt(0.0, 200.0, 0.0))
    P.Add(gp_Pnt(0.0, 0.0, 0.0))
    wprof = BRepBuilderAPI_MakePolygon(
        gp_Pnt(0.0, 0.0, 0.0), gp_Pnt(-60.0, -60.0, -200.0)
    )
    S = BRepOffsetAPI_MakeEvolved(
        P.Wire(), wprof.Wire(), GeomAbs_Arc, True, False, True, 0.0001
    )
    S.Build()
    show_object(S.Shape(), color=blue_color())

if __name__ == "__main__":
    evolved_shape()
    show_all()