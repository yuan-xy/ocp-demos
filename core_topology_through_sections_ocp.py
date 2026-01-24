import sys
from math import pi

from OCP.gp import gp_Dir, gp_Pnt, gp_Circ, gp_Ax2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def through_sections():
    # ruled
    circle_1 = gp_Circ(gp_Ax2(gp_Pnt(-100.0, 0.0, -100.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_1 = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_1).Edge()).Wire()
    circle_2 = gp_Circ(gp_Ax2(gp_Pnt(-10.0, 0.0, -0.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_2 = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_2).Edge()).Wire()
    circle_3 = gp_Circ(gp_Ax2(gp_Pnt(-75.0, 0.0, 100.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_3 = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_3).Edge()).Wire()
    circle_4 = gp_Circ(gp_Ax2(gp_Pnt(0.0, 0.0, 200.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_4 = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_4).Edge()).Wire()

    generatorA = BRepOffsetAPI_ThruSections(False, True)
    for wir in [wire_1, wire_2, wire_3, wire_4]:
        generatorA.AddWire(wir)
    generatorA.Build()
    show_object(generatorA.Shape(), color=red_color())

    # smooth
    circle_1b = gp_Circ(gp_Ax2(gp_Pnt(100.0, 0.0, -100.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_1b = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_1b).Edge()).Wire()
    circle_2b = gp_Circ(gp_Ax2(gp_Pnt(210.0, 0.0, -0.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_2b = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_2b).Edge()).Wire()
    circle_3b = gp_Circ(gp_Ax2(gp_Pnt(275.0, 0.0, 100.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_3b = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_3b).Edge()).Wire()
    circle_4b = gp_Circ(gp_Ax2(gp_Pnt(200.0, 0.0, 200.0), gp_Dir(0.0, 0.0, 1.0)), 40.0)
    wire_4b = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle_4b).Edge()).Wire()
    generatorB = BRepOffsetAPI_ThruSections(True, False)
    for wir in [wire_1b, wire_2b, wire_3b, wire_4b]:
        generatorB.AddWire(wir)
    generatorB.Build()
    show_object(generatorB.Shape(), color=blue_color())

if __name__ == "__main__":
    through_sections()
    show_all()