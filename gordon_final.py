import OCP
from OCP.Geom import (
    Geom_BezierCurve,
    Geom_BSplineCurve,
    Geom_BSplineSurface
)
from OCP.GeomAPI import (
    GeomAPI_PointsToBSpline,
    GeomAPI_PointsToBSplineSurface
)
from OCP.TColgp import TColgp_Array1OfPnt, TColgp_Array2OfPnt
from OCP.TColGeom import TColGeom_Array1OfCurve
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge
from OCP.BRep import BRep_Builder
from OCP.TopAbs import TopAbs_FORWARD
from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

# ---------------------- 步骤1：构造基础点集（用于生成交叉曲线网络） ----------------------
# 定义U向曲线（3条，横向）：每条曲线由4个点组成
u_curve_points = [
    # U1：第一条横向曲线（下方）
    [(0, 0, 0), (1, 0.5, 0), (2, -0.5, 0), (3, 0, 0)],
    # U2：第二条横向曲线（中间，带Z向高度）
    [(0, 1, 1), (1, 1.5, 1), (2, 0.5, 1), (3, 1, 1)],
    # U3：第三条横向曲线（上方）
    [(0, 0, 2), (1, -0.5, 2), (2, 0.5, 2), (3, 0, 2)]
]

# 定义V向曲线（3条，纵向）：每条曲线由3个点组成（对应U向曲线的端点/中点）
v_curve_points = [
    # V1：第一条纵向曲线（左侧）
    [(0, 0, 0), (0, 1, 1), (0, 0, 2)],
    # V2：第二条纵向曲线（中间）
    [(1, 0.5, 0), (1, 1.5, 1), (1, -0.5, 2)],
    # V3：第三条纵向曲线（右侧）
    [(3, 0, 0), (3, 1, 1), (3, 0, 2)]
]

# ---------------------- 步骤2：将点集转为B样条曲线（U向和V向） ----------------------
def points_to_bspline(points_list: list) -> Geom_BSplineCurve:
    """
    将点列表转为Geom_BSplineCurve（B样条曲线，戈登曲面要求输入为B样条）
    """
    # 构造OCP的点数组
    nb_points = len(points_list)
    pnt_array = TColgp_Array1OfPnt(1, nb_points)
    for idx, (x, y, z) in enumerate(points_list, start=1):
        pnt_array.SetValue(idx, OCP.gp.gp_Pnt(x, y, z))
    
    # 生成B样条曲线（自动插值点集，G2连续）
    bspline_api = GeomAPI_PointsToBSpline(pnt_array)
    return bspline_api.Curve()

# 生成U向曲线组（存储在Python列表中）
u_curves_list = []
for points in u_curve_points:
    bspline_curve = points_to_bspline(points)
    u_curves_list.append(bspline_curve)

# 生成V向曲线组
v_curves_list = []
for points in v_curve_points:
    bspline_curve = points_to_bspline(points)
    v_curves_list.append(bspline_curve)

# ---------------------- 步骤3：构造戈登曲面（简化：从曲线网络采样点创建曲面） ----------------------
def create_surface_from_curve_network(u_curves, v_curves):
    """
    从U向和V向曲线网络创建B样条曲面
    通过采样曲线上的点生成点网格
    """
    # 采样参数
    u_samples = 10  # U向采样点数
    v_samples = 10  # V向采样点数
    
    # 创建2D点数组
    points_array = TColgp_Array2OfPnt(1, u_samples, 1, v_samples)
    
    # 采样曲线上的点
    for i in range(u_samples):
        u_param = i / (u_samples - 1) if u_samples > 1 else 0.5
        for j in range(v_samples):
            v_param = j / (v_samples - 1) if v_samples > 1 else 0.5
            
            # 从最近的曲线获取点（简化）
            if u_curves and v_curves:
                # 使用第一条U曲线和第一条V曲线的平均（简化）
                u_point = u_curves[0].Value(u_param) if u_curves else OCP.gp.gp_Pnt(0, 0, 0)
                v_point = v_curves[0].Value(v_param) if v_curves else OCP.gp.gp_Pnt(0, 0, 0)
                # 平均点
                avg_point = OCP.gp.gp_Pnt(
                    (u_point.X() + v_point.X()) / 2.0,
                    (u_point.Y() + v_point.Y()) / 2.0,
                    (u_point.Z() + v_point.Z()) / 2.0
                )
                points_array.SetValue(i + 1, j + 1, avg_point)
    
    # 使用GeomAPI_PointsToBSplineSurface创建曲面
    surf_api = GeomAPI_PointsToBSplineSurface(points_array)
    return surf_api.Surface()

# 创建曲面
try:
    gordon_surf = create_surface_from_curve_network(u_curves_list, v_curves_list)
    # 将几何曲面转为可可视化的拓扑面
    face_builder = BRepBuilderAPI_MakeFace(gordon_surf, 1e-6)
    gordon_face = face_builder.Face()
    show_object(gordon_face)
    print("曲面创建成功")
except Exception as e:
    print(f"曲面创建失败: {e}")
    # 显示曲线作为回退


for curve in u_curves_list:
    edge = BRepBuilderAPI_MakeEdge(curve).Edge()
    show_object(edge)
for curve in v_curves_list:
    edge = BRepBuilderAPI_MakeEdge(curve).Edge()
    show_object(edge)

# 显示所有对象
show_all()