import OCP
from OCP.Geom import Geom_BSplineCurve, Geom_BSplineSurface
from OCP.GeomAPI import GeomAPI_PointsToBSpline, GeomAPI_PointsToBSplineSurface
from OCP.TColgp import TColgp_Array1OfPnt, TColgp_Array2OfPnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge
from final_ocp_display import show_object, show_all

u_curve_points = [
    [(0, 0, 0), (1, 0.5, 0), (2, -0.5, 0), (3, 0, 0)],
    [(0, 1, 1), (1, 1.5, 1), (2, 0.5, 1), (3, 1, 1)],
    [(0, 0, 2), (1, -0.5, 2), (2, 0.5, 2), (3, 0, 2)]
]

v_curve_points = [
    [(0, 0, 0), (0, 1, 1), (0, 0, 2)],
    [(1, 0.5, 0), (1, 1.5, 1), (1, -0.5, 2)],
    [(3, 0, 0), (3, 1, 1), (3, 0, 2)]
]

def points_to_bspline(points_list):
    nb_points = len(points_list)
    pnt_array = TColgp_Array1OfPnt(1, nb_points)
    for idx, (x, y, z) in enumerate(points_list, start=1):
        pnt_array.SetValue(idx, OCP.gp.gp_Pnt(x, y, z))
    bspline_api = GeomAPI_PointsToBSpline(pnt_array)
    return bspline_api.Curve()

u_curves = [points_to_bspline(points) for points in u_curve_points]
v_curves = [points_to_bspline(points) for points in v_curve_points]

control_points = TColgp_Array2OfPnt(1, 3, 1, 3)

for i in range(3):
    for j in range(3):
        u_idx = min(j, len(u_curve_points[i]) - 1)
        u_point = u_curve_points[i][u_idx]
        v_idx = min(i, len(v_curve_points[j]) - 1)
        v_point = v_curve_points[j][v_idx]
        x = (u_point[0] + v_point[0]) / 2.0
        y = (u_point[1] + v_point[1]) / 2.0
        z = (u_point[2] + v_point[2]) / 2.0
        control_points.SetValue(i + 1, j + 1, OCP.gp.gp_Pnt(x, y, z))

surf_api = GeomAPI_PointsToBSplineSurface(control_points)
surface = surf_api.Surface()
face = BRepBuilderAPI_MakeFace(surface, 1e-6).Face()
show_object(face)

for curve in u_curves:
    edge = BRepBuilderAPI_MakeEdge(curve).Edge()
    show_object(edge)
for curve in v_curves:
    edge = BRepBuilderAPI_MakeEdge(curve).Edge()
    show_object(edge)

show_all()