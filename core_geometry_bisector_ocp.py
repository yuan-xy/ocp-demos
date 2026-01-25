from OCP.Bisector import Bisector_BisecCC
from OCP.GCE2d import GCE2d_MakeLine, GCE2d_MakeCircle
from OCP.GccAna import GccAna_Lin2dBisec, GccAna_CircLin2dBisec, GccAna_Pnt2dBisec
from OCP.gp import gp_Lin2d, gp_Pnt2d, gp_Dir2d, gp_Circ2d, gp_Ax22d, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeEdge2d
from OCP.BRepLib import BRepLib_MakeVertex
from OCP.Geom2d import Geom2d_Curve, Geom2d_TrimmedCurve

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def make_edge2d(curve2d, u_min=None, u_max=None):
    """Convert a Geom2d_Curve to a TopoDS_Edge"""
    if u_min is not None and u_max is not None:
        trimmed = Geom2d_TrimmedCurve(curve2d, u_min, u_max)
        curve2d = trimmed
    edge = BRepBuilderAPI_MakeEdge2d(curve2d).Edge()
    return edge


def make_vertex(pnt):
    """Convert gp_Pnt to TopoDS_Vertex"""
    return BRepLib_MakeVertex(pnt).Vertex()


def bisect_lineline():
    li1 = gp_Lin2d(gp_Pnt2d(), gp_Dir2d(1, 0))
    li2 = gp_Lin2d(gp_Pnt2d(), gp_Dir2d(0, 1))

    bi = GccAna_Lin2dBisec(li1, li2)
    bi_li1 = bi.ThisSolution(1)
    bi_li2 = bi.ThisSolution(2)

    for i in [li1, li2]:
        show_object(make_edge2d(i), color=green_color())
    for i in [bi_li1, bi_li2]:
        show_object(make_edge2d(i), color=blue_color())


def bisect_linecircle():
    ci1 = gp_Circ2d(gp_Ax22d(), 10000)
    li1 = gp_Lin2d(gp_Pnt2d(2000000, 20), gp_Dir2d(0, 1))
    bi = GccAna_CircLin2dBisec(ci1, li1)
    if not bi.IsDone():
        raise AssertionError("Bisec is not Done")
    bisec = bi.ThisSolution(1)
    pb = bisec.Parabola()
    breakpoint()
    show_object(make_edge2d(ci1), color=green_color())
    show_object(make_edge2d(li1), color=green_color())
    show_object(make_edge2d(pb), color=blue_color())


def bisect_pnt():
    p1 = gp_Pnt2d(1, 0.5)
    p2 = gp_Pnt2d(0, 1e5)
    bi = GccAna_Pnt2dBisec(p1, p2)
    bisec = bi.ThisSolution()
    p1_ = make_vertex(gp_Pnt(p1.X(), p1.Y(), 0))
    p2_ = make_vertex(gp_Pnt(p2.X(), p2.Y(), 0))
    show_object(p1_, color=green_color())
    show_object(p2_, color=green_color())
    show_object(make_edge2d(bisec), color=blue_color())



def bisect_crvcrv():
    ax = gp_Ax22d(gp_Pnt2d(), gp_Dir2d(1, 0), gp_Dir2d(0, -1))
    circ = gp_Circ2d(ax, 5)
    crv1 = GCE2d_MakeCircle(circ).Value()
    edg1 = make_edge2d(crv1, -3, 3)
    show_object(edg1, color=blue_color())

    p1 = gp_Pnt2d(-10, 0)
    p2 = gp_Pnt2d(-10, 10)
    crv2 = GCE2d_MakeLine(p1, p2).Value()
    edg2 = make_edge2d(crv2, -10.0, 10.0)
    show_object(edg2, color=green_color())
    
    bi = Bisector_BisecCC(crv1, crv2, 50, -5, gp_Pnt2d(0, 0))
    crv_bi = bi.Curve(1)
    edg3 = make_edge2d(crv_bi, -1.0, 1.0)
    show_object(edg3, color=red_color())


if __name__ == "__main__":
    bisect_lineline()
    bisect_linecircle()
    bisect_pnt()
    bisect_crvcrv()
    show_all()