import sys
from math import pi

from OCP.gp import gp_Dir, gp_Pln, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace
from OCP.BOPAlgo import BOPAlgo_Splitter
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def split_face_with_edge():
    p0 = gp_Pnt()
    vnorm = gp_Dir(1, 0, 0)
    pln = gp_Pln(p0, vnorm)
    face = BRepBuilderAPI_MakeFace(pln, -10, 10, -10, 10).Face()
    p1 = gp_Pnt(0, 0, 15)
    p2 = gp_Pnt(0, 0, -15)
    edge = BRepBuilderAPI_MakeEdge(p1, p2).Edge()
    
    # Initialize splitter
    splitter = BOPAlgo_Splitter()
    # Add the face as an argument and the edge as a tool. This will split
    # the face with the edge.
    splitter.AddArgument(face)
    splitter.AddTool(edge)
    splitter.Perform()
    
    # resulting shapes
    exp = TopExp_Explorer(splitter.Shape(), TopAbs_FACE)
    colors = [red_color(), green_color(), blue_color(), yellow_color()]
    i = 0
    while exp.More():
        show_object(exp.Current(), color=colors[i % len(colors)])
        exp.Next()
        i += 1

def split_edge_with_face():
    p0 = gp_Pnt()
    vnorm = gp_Dir(1, 0, 0)
    pln = gp_Pln(p0, vnorm)
    face = BRepBuilderAPI_MakeFace(pln, -10, 10, -10, 10).Face()
    p1 = gp_Pnt(0, 0, 15)
    p2 = gp_Pnt(0, 0, -15)
    edge = BRepBuilderAPI_MakeEdge(p1, p2).Edge()
    
    # Initialize splitter
    splitter = BOPAlgo_Splitter()
    # Add the edge as an argument and the face as a tool. This will split
    # the edge with the face.
    splitter.AddArgument(edge)
    splitter.AddTool(face)
    splitter.Perform()
    
    # resulting shapes
    exp = TopExp_Explorer(splitter.Shape(), TopAbs_EDGE)
    colors = [red_color(), green_color(), blue_color(), yellow_color()]
    i = 0
    while exp.More():
        show_object(exp.Current(), color=colors[i % len(colors)])
        exp.Next()
        i += 1

if __name__ == "__main__":
    split_face_with_edge()
    # split_edge_with_face()
    show_all()