from OCP.gp import gp_Pnt2d
from OCP.TColgp import TColgp_Array1OfPnt2d
from OCP.Geom2dAPI import Geom2dAPI_PointsToBSpline
from OCP.Geom2d import Geom2d_OffsetCurve
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge2d

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def make_edge2d(curve2d):
    """Convert a Geom2d_Curve to a TopoDS_Edge"""
    edge = BRepBuilderAPI_MakeEdge2d(curve2d).Edge()
    return edge


def curves2d_from_offset():
    pnt2d_array = TColgp_Array1OfPnt2d(1, 5)
    pnt2d_array.SetValue(1, gp_Pnt2d(-4, 0))
    pnt2d_array.SetValue(2, gp_Pnt2d(-7, 2))
    pnt2d_array.SetValue(3, gp_Pnt2d(-6, 3))
    pnt2d_array.SetValue(4, gp_Pnt2d(-4, 3))
    pnt2d_array.SetValue(5, gp_Pnt2d(-3, 5))

    spline_1 = Geom2dAPI_PointsToBSpline(pnt2d_array).Curve()

    dist = 1
    offset_curve1 = Geom2d_OffsetCurve(spline_1, dist)
    result = offset_curve1.IsCN(2)
    print("Offset curve yellow is C2: %r" % result)
    dist2 = 1.5
    offset_curve2 = Geom2d_OffsetCurve(spline_1, dist2)
    result2 = offset_curve2.IsCN(2)
    print("Offset curve blue is C2: %r" % result2)
    # breakpoint()

    edge1 = make_edge2d(spline_1)
    edge2 = make_edge2d(offset_curve1)
    edge3 = make_edge2d(offset_curve2)
    
    show_object(edge1, color=red_color())
    show_object(edge2, color=yellow_color())
    show_object(edge3, color=blue_color())


if __name__ == "__main__":
    curves2d_from_offset()
    show_all()