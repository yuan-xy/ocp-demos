#!/usr/bin/env python

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, magenta_color, cyan_color

from OCP.gp import gp_Pnt, gp_Vec
from OCP.GeomFill import (
    GeomFill_BSplineCurves,
    GeomFill_StretchStyle,
    GeomFill_CoonsStyle,
    GeomFill_CurvedStyle,
)
from OCP.GeomAPI import GeomAPI_PointsToBSpline
from OCP.Geom import Geom_BSplineCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex
from OCP.TopoDS import TopoDS_Compound, TopoDS_Edge, TopoDS_Vertex
from OCP.BRep import BRep_Builder


def point_list_to_TColgp_Array1OfPnt(pnt_list):
    """Convert a list of gp_Pnt to TColgp_Array1OfPnt"""
    array = TColgp_Array1OfPnt(1, len(pnt_list))
    for i, pnt in enumerate(pnt_list, start=1):
        array.SetValue(i, pnt)
    return array


def make_face(surface, tolerance=1e-6):
    """Create a face from a Geom_Surface"""
    return BRepBuilderAPI_MakeFace(surface, tolerance).Face()


def curve_to_edge(curve):
    """Convert a Geom_BSplineCurve to TopoDS_Edge"""
    return BRepBuilderAPI_MakeEdge(curve).Edge()


def points_to_shape(points):
    """Convert a list of gp_Pnt to TopoDS_Compound of vertices"""
    builder = BRep_Builder()
    compound = TopoDS_Compound()
    builder.MakeCompound(compound)
    for pnt in points:
        vertex = BRepBuilderAPI_MakeVertex(pnt).Vertex()
        builder.Add(compound, vertex)
    return compound


def surface_from_curves():
    # First spline
    array = []
    array.append(gp_Pnt(-4, 0, 2))
    array.append(gp_Pnt(-7, 2, 2))
    array.append(gp_Pnt(-6, 3, 1))
    array.append(gp_Pnt(-4, 3, -1))
    array.append(gp_Pnt(-3, 5, -2))

    pt_list1 = point_list_to_TColgp_Array1OfPnt(array)
    SPL1 = GeomAPI_PointsToBSpline(pt_list1).Curve()
    show_object(points_to_shape(array), color=red_color())
    show_object(curve_to_edge(SPL1))

    # Second spline
    a2 = []
    a2.append(gp_Pnt(-4, 0, 2))
    a2.append(gp_Pnt(-2, 2, 0))
    a2.append(gp_Pnt(2, 3, -1))
    a2.append(gp_Pnt(3, 7, -2))
    a2.append(gp_Pnt(4, 9, -1))
    pt_list2 = point_list_to_TColgp_Array1OfPnt(a2)
    SPL2 = GeomAPI_PointsToBSpline(pt_list2).Curve()
    show_object(points_to_shape(a2))
    show_object(curve_to_edge(SPL2))

    # Fill with StretchStyle
    aGeomFill1 = GeomFill_BSplineCurves(SPL1, SPL2, GeomFill_StretchStyle)

    # In OCP, we can directly use the translated curve
    SPL3 = SPL1.Translated(gp_Vec(10, 0, 0))
    SPL4 = SPL2.Translated(gp_Vec(10, 0, 0))
    # Fill with CoonsStyle
    aGeomFill2 = GeomFill_BSplineCurves(SPL3, SPL4, GeomFill_CoonsStyle)
    
    SPL5 = SPL1.Translated(gp_Vec(20, 0, 0))
    SPL6 = SPL2.Translated(gp_Vec(20, 0, 0))
    # Fill with CurvedStyle
    aGeomFill3 = GeomFill_BSplineCurves(SPL5, SPL6, GeomFill_CurvedStyle)

    aBSplineSurface1 = aGeomFill1.Surface()
    aBSplineSurface2 = aGeomFill2.Surface()
    aBSplineSurface3 = aGeomFill3.Surface()

    face1 = make_face(aBSplineSurface1, 1e-6)
    face2 = make_face(aBSplineSurface2, 1e-6)
    face3 = make_face(aBSplineSurface3, 1e-6)

    show_object(face1, color=blue_color())
    show_object(face2, color=green_color())
    show_object(face3, color=yellow_color())


if __name__ == "__main__":
    surface_from_curves()
    show_all()