import sys
from math import cos, pi

from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.TColgp import TColgp_Array1OfPnt2d
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Pnt2d
from OCP.TopoDS import TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def fillet():
    box = BRepPrimAPI_MakeBox(gp_Pnt(-400, 0, 0), 200, 230, 180).Shape()
    fillet = BRepFilletAPI_MakeFillet(box)
    exp = TopExp_Explorer()
    exp.Init(box, TopAbs_EDGE)
    while exp.More():
        e = exp.Current()
        fillet.Add(20, TopoDS.Edge_s(e))
        exp.Next()
    blended_box = fillet.Shape()
    show_object(blended_box, color=blue_color())

def rake():
    box = BRepPrimAPI_MakeBox(200, 200, 200).Shape()
    rake = BRepFilletAPI_MakeFillet(box)
    exp = TopExp_Explorer()
    exp.Init(box, TopAbs_EDGE)
    edges = []
    while exp.More():
        edges.append(exp.Current())
        exp.Next()
    rake.Add(8, 50, TopoDS.Edge_s(edges[3]))
    rake.Build()
    if rake.IsDone():
        evolved_box = rake.Shape()
        show_object(evolved_box, color=green_color())

def fillet_cylinder():
    cylinder = BRepPrimAPI_MakeCylinder(
        gp_Ax2(gp_Pnt(-300, 0, 0), gp_Dir(0, 0, 1)), 100, 200
    ).Shape()
    fillet = BRepFilletAPI_MakeFillet(cylinder)
    show_object(cylinder, color=red_color())
    tab_point_2 = TColgp_Array1OfPnt2d(0, 20)
    for i in range(0, 20):
        point_2d = gp_Pnt2d(i * 2 * pi / 19, 60 * cos(i * pi / 19 - pi / 2) + 10)
        tab_point_2.SetValue(i, point_2d)
        # show_object(point_2d)  # Cannot display gp_Pnt2d
    exp = TopExp_Explorer()
    exp.Init(cylinder, TopAbs_EDGE)
    e = exp.Current()
    fillet.Add(tab_point_2, TopoDS.Edge_s(e))
    fillet.Build()
    if fillet.IsDone():
        law_evolved_cylinder = fillet.Shape()
        show_object(law_evolved_cylinder, color=yellow_color())

def variable_filleting():
    a_pnt = gp_Pnt(350, 0, 0)
    box_2 = BRepPrimAPI_MakeBox(a_pnt, 200, 200, 200).Shape()
    a_fillet = BRepFilletAPI_MakeFillet(box_2)
    tab_point = TColgp_Array1OfPnt2d(1, 6)
    p_1 = gp_Pnt2d(0.0, 8.0)
    p_2 = gp_Pnt2d(0.2, 16.0)
    p_3 = gp_Pnt2d(0.4, 25.0)
    p_4 = gp_Pnt2d(0.6, 55.0)
    p_5 = gp_Pnt2d(0.8, 28.0)
    p_6 = gp_Pnt2d(1.0, 20.0)
    tab_point.SetValue(1, p_1)
    tab_point.SetValue(2, p_2)
    tab_point.SetValue(3, p_3)
    tab_point.SetValue(4, p_4)
    tab_point.SetValue(5, p_5)
    tab_point.SetValue(6, p_6)
    exp = TopExp_Explorer()
    exp.Init(box_2, TopAbs_EDGE)
    edges = []
    while exp.More():
        edges.append(exp.Current())
        exp.Next()
    a_fillet.Add(tab_point, TopoDS.Edge_s(edges[9]))
    a_fillet.Build()
    if a_fillet.IsDone():
        law_evolved_box = a_fillet.Shape()
        show_object(law_evolved_box, color=red_color())

if __name__ == "__main__":
    fillet()
    rake()
    fillet_cylinder()
    variable_filleting()
    show_all()