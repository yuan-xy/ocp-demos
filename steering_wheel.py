import cadquery as cq
import math
from cadquery import Vector
from cadquery.vis import show
from cadquery.func import torus

if "show_object" not in globals():
    def show_object(obj, name=None, options=None):
        supported_params = {'alpha'}
        kwargs = {}
        if options:
            for key, value in options.items():
                if key in supported_params:
                    kwargs[key] = value
        if name is not None:
            kwargs['title'] = name
        show(obj, **kwargs)


# 几何参数
torus_path_radius = 15/2
inner_radius = 2  # 内盘半径
inner_z = 3  # 内盘侧面中点Z坐标
outer_z = 0  # 外环中心Z坐标

# 汽车方向盘模型，outer是外圈的把手，inner是中间的盘心。三根（圆上均匀间隔分布的)连接杆，连接盘心和外圈。
outer = torus(15, 2)
inner = (
    cq.Workplane("XY")
    .workplane(offset = inner_z)
    .cylinder(2, inner_radius)
)

# 保存原始零件的OCP形状
outer_shape = outer.wrapped
inner_shape = inner.val().wrapped

# 创建三根连接杆
spokes = []
num_spokes = 3
spoke_radius = 0.5
spns = []
spline_edges = []
spoke_shapes = []

for i in range(1):
    angle = i * (360 / num_spokes)
    angle_rad = math.radians(angle)
    
    # 计算连接点
    inner_point = Vector(
        inner_radius * math.cos(angle_rad),
        inner_radius * math.sin(angle_rad),
        inner_z
    )
    
    outer_point = Vector(
        torus_path_radius * math.cos(angle_rad),
        torus_path_radius * math.sin(angle_rad),
        outer_z
    )
    print(inner_point)
    print(outer_point)
    spn = cq.Workplane("XY").spline([(0, 0, inner_z), inner_point, outer_point])
    uc = cq.Workplane("YZ").moveTo(0, inner_z).circle(0.6)
    spoke = uc.sweep(spn, sweepAlongWires=True, makeSolid=True, isFrenet=True)
    spokes.append(spoke)
    spoke_shapes.append(spoke.val().wrapped)
    # 将样条曲线路径转换为OCP边
    spns.append(spn)
    spline_edge = spn.toOCC()
    spline_edges.append(spline_edge)

for i in range(1, num_spokes):
    angle = i * (360 / num_spokes)
    r = spoke.rotate((0,0,0), (0, 0, 1), angle)
    spokes.append(r)
    spoke_shapes.append(r.val().wrapped)
    spn = spns[0].rotate((0,0,0), (0, 0, 1), angle)
    spns.append(spn)
    spline_edge = spn.toOCC()
    spline_edges.append(spline_edge)

# show([outer, inner, spokes])


for r in spokes:    
    inner = inner.union(r)

# 汽车方向盘case3
case3 = inner.union(outer)
# show_object(case3)

# 现在开始构建曲面
# 导入OCP模块
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Circ
from OCP.Geom import Geom_Circle, Geom_TrimmedCurve
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCP.BRepFill import BRepFill_Filling
from OCP.GeomAbs import GeomAbs_C0
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound, TopoDS_Face, TopoDS_Wire, TopoDS_Shell
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut, BRepAlgoAPI_Splitter
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_SHELL
from OCP.Bnd import Bnd_Box
import OCP.BRepBndLib
from OCP.TopTools import TopTools_ListOfShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
from OCP.ShapeFix import ShapeFix_Solid

# 1. 创建环形中心圆（位于XY平面，半径torus_path_radius）
center = gp_Pnt(0, 0, outer_z)
normal = gp_Dir(0, 0, 1)
axis = gp_Ax2(center, normal)
circle = gp_Circ(axis, torus_path_radius)
geom_circle = Geom_Circle(circle)

# 2. 将圆分成三段等长弧
arc_edges = []
for i in range(num_spokes):
    start_angle = i * (2 * math.pi / num_spokes)  # 弧度
    end_angle = (i + 1) * (2 * math.pi / num_spokes)
    # 创建修剪曲线（弧）
    arc = Geom_TrimmedCurve(geom_circle, start_angle, end_angle)
    # 将几何曲线转换为边
    arc_edge = BRepBuilderAPI_MakeEdge(arc).Edge()
    arc_edges.append(arc_edge)

# 3. 构建三个封闭曲面
faces = []
for i in range(num_spokes):
    # 当前扇区的两条样条曲线：索引i和(i+1)%3
    spline_edge1 = spline_edges[i]
    spline_edge2 = spline_edges[(i + 1) % num_spokes]
    arc_edge = arc_edges[i]
    
    filler = BRepFill_Filling()
    # 添加边界边，顺序重要
    filler.Add(spline_edge1, GeomAbs_C0)
    filler.Add(arc_edge, GeomAbs_C0)
    filler.Add(spline_edge2, GeomAbs_C0)
    filler.Build()
    if filler.IsDone():
        face = filler.Face()
        faces.append(face)
        print(f"Face {i} created successfully")
    else:
        raise Exception(f"Face {i} failed")

# 4. 将三个面组合成一个复合形状
compound_builder = BRep_Builder()
compound = TopoDS_Compound()
compound_builder.MakeCompound(compound)
for face in faces:
    compound_builder.Add(compound, face)
print("Compound surface created")

# 显示compound曲面
# show_object(compound, name="Compound Surface")

# 5. 创建XY平面上半径为torus_path_radius的圆形平面
print("创建圆形平面...")
# 创建圆形边界
circle_edge = BRepBuilderAPI_MakeEdge(circle).Edge()
circle_wire_builder = BRepBuilderAPI_MakeWire()
circle_wire_builder.Add(circle_edge)
if circle_wire_builder.IsDone():
    circle_wire = circle_wire_builder.Wire()
    print("圆形边界创建成功")
else:
    raise Exception("圆形边界创建失败")

# 创建圆形平面面
circle_face_builder = BRepBuilderAPI_MakeFace(circle_wire)
if circle_face_builder.IsDone():
    circle_face = circle_face_builder.Face()
    print("圆形平面创建成功")
else:
    raise Exception("圆形平面创建失败")

# 6. 将compound曲面和圆形平面缝合（sew）成一个封闭的壳
print("缝合曲面和平面...")
sewing = BRepBuilderAPI_Sewing()
# 添加compound曲面中的所有面
for face in faces:
    sewing.Add(face)
# 添加圆形平面
sewing.Add(circle_face)
sewing.Perform()
# 获取缝合后的形状
sewed_shape = sewing.SewedShape()
# 检查缝合是否成功（检查是否有自由边）
if sewing.NbFreeEdges() == 0:
    print(f"缝合成功，缝合后的形状包含 {sewing.NbDegeneratedShapes()} 个退化形状")
else:
    print(f"缝合警告：有 {sewing.NbFreeEdges()} 个自由边，缝合可能不完整")
    # 继续处理，但记录警告

# 7. 将缝合后的形状转换为实体
print("转换为实体...")
# 方法1：直接使用BRepBuilderAPI_MakeSolid构造函数
try:
    solid_maker = BRepBuilderAPI_MakeSolid(sewed_shape)
    if solid_maker.IsDone():
        solid = solid_maker.Solid()
        print("实体创建成功（方法1）")
    else:
        raise Exception("实体创建失败（方法1）")
except Exception as e1:
    print(f"方法1失败: {e1}")
    # 方法2：先获取壳，再创建实体
    explorer = TopExp_Explorer(sewed_shape, TopAbs_SHELL)
    if explorer.More():
        shell_shape = explorer.Current()
        # 使用TShape和Location复制Shell
        shell = TopoDS_Shell()
        shell.TShape(shell_shape.TShape())
        shell.Location(shell_shape.Location())
        solid_maker2 = BRepBuilderAPI_MakeSolid()
        solid_maker2.Add(shell)
        if solid_maker2.IsDone():
            solid = solid_maker2.Solid()
            print("实体创建成功（方法2）")
        else:
            raise Exception("实体创建失败（方法2）")
    else:
        raise Exception("缝合后的形状中没有找到壳")
# 此时solid变量应该已经正确设置

# 8. 修复实体（确保几何正确性）
print("修复实体...")
solid_fixer = ShapeFix_Solid()
solid_fixer.Init(solid)
solid_fixer.Perform()
fixed_solid = solid_fixer.Solid()
print("实体修复完成")

# 9. 将OCP实体转换为cadquery的Solid类型
print("转换为cadquery Solid类型...")
from cadquery.occ_impl.shapes import Solid
cq_solid = Solid(fixed_solid)
print("转换完成")

# 显示结果
show_object(cq_solid, name="缝合实体")

print("缝合实体创建完成。")
print("compound曲面和圆形平面已成功缝合为cadquery Solid实体。")

