#!/usr/bin/env python

from OCP.gp import gp_Pln, gp_Ax3, gp_Ax2, gp_Elips, gp_Pnt, gp_Dir
from OCP.IntAna import IntAna_IntConicQuad
# Use standard precision values
precision_Angular = lambda: 1e-7
precision_Confusion = lambda: 1e-9
from OCP.GC import GC_MakePlane, GC_MakeEllipse
from OCP.Geom import Geom_RectangularTrimmedSurface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def points_from_intersection():
    # XOY plane: origin (0,0,0), Z-axis normal (0,0,1), X direction (1,0,0)
    xoy_ax3 = gp_Ax3(gp_Pnt(0,0,0), gp_Dir(0,0,1), gp_Dir(1,0,0))
    plane = gp_Pln(xoy_ax3)
    minor_radius, major_radius = 5.0, 8.0
    # YOZ plane: use gp_Ax2 with X direction as main axis
    yoz_ax2 = gp_Ax2(gp_Pnt(0,0,0), gp_Dir(1,0,0))
    ellips = gp_Elips(yoz_ax2, major_radius, minor_radius)
    intersection = IntAna_IntConicQuad(
        ellips, plane, precision_Angular(), precision_Confusion()
    )
    a_plane = GC_MakePlane(plane).Value()
    a_surface = Geom_RectangularTrimmedSurface(
        a_plane, -8.0, 8.0, -12.0, 12.0, True, True
    )
    face = BRepBuilderAPI_MakeFace(a_surface, 1e-6).Face()
    show_object(face, color=blue_color())

    anEllips = GC_MakeEllipse(ellips).Value()
    edge = BRepBuilderAPI_MakeEdge(anEllips).Edge()
    show_object(edge, color=green_color())

    if intersection.IsDone():
        nb_results = intersection.NbPoints()
        if nb_results > 0:
            for i in range(1, nb_results + 1):
                P = intersection.Point(i)
                print("Intersection point P%i: %s" % (i, P))
                vertex = BRepBuilderAPI_MakeVertex(P).Vertex()
                show_object(vertex, color=red_color())


if __name__ == "__main__":
    points_from_intersection()
    show_all()