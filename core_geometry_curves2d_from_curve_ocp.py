from OCP.gp import gp_Pnt2d, gp_Dir2d, gp_Ax22d
from OCP.GCE2d import GCE2d_MakeEllipse
from OCP.Geom2d import Geom2d_TrimmedCurve
from OCP.Geom2dConvert import Geom2dConvert
from OCP.Convert import Convert_TgtThetaOver2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge2d

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def make_edge2d(curve2d):
    """Convert a Geom2d_Curve to a TopoDS_Edge"""
    edge = BRepBuilderAPI_MakeEdge2d(curve2d).Edge()
    return edge


def curves2d_from_curves():
    major, minor = 12, 4
    axis = gp_Ax22d(gp_Pnt2d(), gp_Dir2d(1,0), gp_Dir2d(0,1))
    ellipse = GCE2d_MakeEllipse(axis, major, minor).Value()
    trimmed_curve = Geom2d_TrimmedCurve(ellipse, -1, 2, True)
    bspline = Geom2dConvert.CurveToBSplineCurve_s(trimmed_curve, Convert_TgtThetaOver2)
    
    edge = make_edge2d(bspline)
    show_object(edge, color=blue_color())


if __name__ == "__main__":
    curves2d_from_curves()
    show_all()