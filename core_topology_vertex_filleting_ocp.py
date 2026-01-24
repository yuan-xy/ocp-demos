import sys
from math import pi

from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def simple_fillet(cube_shp):
    # apply a fillet on all edges
    afillet = BRepFilletAPI_MakeFillet(cube_shp)
    
    # Get all edges
    exp = TopExp_Explorer()
    exp.Init(cube_shp, TopAbs_EDGE)
    
    while exp.More():
        edge = TopoDS.Edge_s(exp.Current())
        afillet.Add(15.0, edge)
        exp.Next()
    
    afillet.Build()
    if afillet.IsDone():
        return afillet.Shape()
    else:
        print("Warning: Fillet not done")
        return cube_shp

if __name__ == "__main__":
    # create shape
    cube = BRepPrimAPI_MakeBox(100, 100, 100).Shape()
    
    # Apply fillet to all edges (simplified version)
    filleted_cube = simple_fillet(cube)
    
    show_object(filleted_cube, color=blue_color())
    show_all()