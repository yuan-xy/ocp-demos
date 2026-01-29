#!/usr/bin/env python

from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
from OCP.GeomAPI import GeomAPI_ProjectPointOnCurve
from OCP.Geom import Geom_Circle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def project_point_on_curve():
    point_to_project = gp_Pnt(1.0, 2.0, 3.0)
    radius = 5.0

    circle = Geom_Circle(gp_Ax2(gp_Pnt(0,0,0), gp_Dir(0,0,1)), radius)
    edge = BRepBuilderAPI_MakeEdge(circle).Edge()
    show_object(edge, color=blue_color())
    vertex = BRepBuilderAPI_MakeVertex(point_to_project).Vertex()
    show_object(vertex, color=red_color())

    projection = GeomAPI_ProjectPointOnCurve(point_to_project, circle)
    projected_point = projection.NearestPoint()
    nb_results = projection.NbPoints()
    print("NbResults : %i" % nb_results)

    proj_vertex = BRepBuilderAPI_MakeVertex(projected_point).Vertex()
    show_object(proj_vertex, color=green_color())

    if nb_results > 0:
        for i in range(1, nb_results + 1):
            Q = projection.Point(i)
            distance = projection.Distance(i)
            print("Q%i: at Distance :%f" % (i, distance))
            q_vertex = BRepBuilderAPI_MakeVertex(Q).Vertex()
            show_object(q_vertex, color=yellow_color())


if __name__ == "__main__":
    project_point_on_curve()
    show_all()