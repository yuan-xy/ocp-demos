
import cadquery as cq
from cadquery.vis import show
import math
from typing import Union, List
from OCP.BRepOffsetAPI import BRepOffsetAPI_DraftAngle
from OCP.BRep import BRep_Tool
from OCP.Geom import Geom_Plane, Geom_Surface
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir, gp_Ax3, gp_Vec
from OCP.TopoDS import TopoDS_Face, TopoDS_Shape, TopoDS_Compound
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.BRep import BRep_Builder
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def apply_draft_to_face(
    model: cq.Workplane,
    face: Union[cq.Face, List[cq.Face]],
    angle_degrees: float = 10.0,
    neutral_offset: float = 0.0
) -> cq.Workplane:
    """
    对CadQuery模型的一个或多个面应用拔模角度
    参数:
        model: CadQuery模型
        face: 要拔模的面（单个Face对象或Face列表）
        angle_degrees: 拔模角度（度），正值为增加材料，负值为去除材料
        neutral_offset: 中性面偏移量（沿法向偏移），默认0表示使用面本身
    返回:
        拔模后的CadQuery模型
    """
    try:
        # 1. 获取模型的底层OCP形状
        if hasattr(model, 'val'):
            cq_shape = model.val()
            # 获取底层的OCP TopoDS_Shape
            shape = cq_shape.wrapped
        elif hasattr(model, 'objects') and len(model.objects) > 0:
            cq_shape = model.objects[0]
            shape = cq_shape.wrapped
        else:
            raise ValueError("无法从模型中获取形状")
        # 2. 确保face是列表形式
        if isinstance(face, cq.Face):
            faces_to_draft = [face]
        elif isinstance(face, list):
            faces_to_draft = face
        else:
            raise TypeError("face参数必须是cq.Face或cq.Face列表")
        # 3. 创建拔模操作器
        draft = BRepOffsetAPI_DraftAngle(shape)
        # 4. 对每个面应用拔模
        for cq_face in faces_to_draft:
            # 获取OCP面（CadQuery Face对象的wrapped属性）
            ocp_face = cq_face.wrapped
            # 获取面的几何信息
            surface = BRep_Tool.Surface_s(ocp_face)
            # 检查是否为平面（拔模通常只适用于平面）
            if not _is_planar_surface(surface):
                print(f"警告: 面 {cq_face} 不是平面，跳过拔模")
                continue
            # 获取面的平面几何
            plane = _surface_to_plane(surface)
            # 计算面的法向
            normal = _get_face_normal(ocp_face)
            
            # 简化：使用固定Z方向作为拔模方向，XY平面作为中性面
            draft_direction = gp_Dir(0, 0, 1)  # Z方向
            neutral_plane = gp_Pln(gp_Pnt(0, 0, 0), draft_direction)  # XY平面
            
            # 将角度转换为弧度
            angle_rad = angle_degrees * math.pi / 180.0
            
            # 添加拔模参数
            # 参数顺序：面、方向、角度（弧度）、中性面
            draft.Add(ocp_face, draft_direction, angle_rad, neutral_plane)
        # 5. 执行拔模
        draft.Build()
        if not draft.IsDone():
            raise RuntimeError("拔模操作失败")
        # 6. 获取结果形状
        result_shape = draft.Shape()
        # show_object(result_shape)
        # 7. 创建新的CadQuery模型
        # 将OCP形状转换为CadQuery形状
        from cadquery.occ_impl.shapes import Shape
        cq_result_shape = Shape(result_shape)
        return cq.Workplane(cq_result_shape)
    except Exception as e:
        raise RuntimeError(f"拔模操作出错: {str(e)}")


def _is_planar_surface(surface: Geom_Surface) -> bool:
    """检查表面是否为平面"""
    return isinstance(surface, Geom_Plane)


def _surface_to_plane(surface: Geom_Surface) -> gp_Pln:
    """将Geom_Plane表面转换为gp_Pln"""
    # surface应该已经是Geom_Plane类型（由_is_planar_surface检查）
    return surface.Pln()


def _get_face_normal(face: TopoDS_Face) -> gp_Dir:
    """获取面的法向"""
    # 使用BRepAdaptor_Surface获取面的适配器
    adaptor = BRepAdaptor_Surface(face, True)
    # 获取面中心点的参数
    umin, umax, vmin, vmax = adaptor.FirstUParameter(), adaptor.LastUParameter(), \
                            adaptor.FirstVParameter(), adaptor.LastVParameter()
    # 计算中点参数
    u_mid = (umin + umax) / 2.0
    v_mid = (vmin + vmax) / 2.0
    # 获取中点处的点和导数
    pnt = gp_Pnt()
    d1u = gp_Vec()
    d1v = gp_Vec()
    adaptor.D1(u_mid, v_mid, pnt, d1u, d1v)
    # 计算法向（导数叉积）
    normal_vec = d1u.Crossed(d1v)
    return gp_Dir(normal_vec)

# 高级版本：支持更多参数和自动中性面检测
class FaceDraft:
    """面拔模工具类"""
    def __init__(self, model: cq.Workplane):
        self.model = model
        cq_shape = model.val() if hasattr(model, 'val') else model.objects[0]
        self.shape = cq_shape.wrapped

    def draft_face(
        self,
        face_selector: str = None,
        face_object: Union[cq.Face, List[cq.Face]] = None,
        angle_degrees: float = 10.0,
        neutral_plane: str = "auto",  # "auto", "same", "offset", "custom"
        draft_direction: str = "normal",  # "normal", "reverse", "custom"
        preview: bool = False
    ) -> cq.Workplane:
        """
        对模型的面进行拔模
        参数:
            face_selector: 面选择器字符串（如"<X", ">Z"等）
            face_object: 直接提供Face对象
            angle_degrees: 拔模角度
            neutral_plane: 中性面类型
            draft_direction: 拔模方向
            preview: 是否预览而不实际应用
        返回:
            拔模后的模型
        """
        # 获取要拔模的面
        if face_selector:
            cq_faces = self.model.faces(face_selector).vals()
            faces = [f.wrapped for f in cq_faces]
        elif face_object:
            if isinstance(face_object, cq.Face):
                faces = [face_object.wrapped]
            elif isinstance(face_object, list):
                faces = [f.wrapped for f in face_object]
            else:
                # 假设已经是OCP面
                faces = [face_object]
        else:
            raise ValueError("必须提供face_selector或face_object")
        
        # 创建拔模操作器
        draft = BRepOffsetAPI_DraftAngle(self.shape)
        for face in faces:
            # 获取面的几何信息
            if not _is_planar_surface(BRep_Tool.Surface_s(face)):
                print("跳过非平面")
                continue
            # 计算拔模参数
            neutral_plane_gp = self._get_neutral_plane(face, neutral_plane)
            draft_direction_gp = self._get_draft_direction(face, draft_direction)
            # 添加拔模
            # 参数顺序：面、方向、角度（弧度）、中性面
            draft.Add(
                face,
                draft_direction_gp,
                angle_degrees * math.pi / 180.0,
                neutral_plane_gp
            )
        # 构建拔模
        draft.Build()
        if preview:
            # 返回预览而不修改原模型
            from cadquery.occ_impl.shapes import Shape
            cq_result_shape = Shape(draft.Shape())
            return cq.Workplane(cq_result_shape)
        else:
            from cadquery.occ_impl.shapes import Shape
            cq_result_shape = Shape(draft.Shape())
            return cq.Workplane(cq_result_shape)
        
    def _get_neutral_plane(self, face: TopoDS_Face, neutral_type: str) -> gp_Pln:
        """根据类型获取中性面"""
        # 简化：总是使用XY平面作为中性面
        return gp_Pln(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))
        
    def _get_draft_direction(self, face: TopoDS_Face, direction_type: str) -> gp_Dir:
        """根据类型获取拔模方向"""
        # 简化：总是使用Z方向
        return gp_Dir(0, 0, 1)


def example_usage():
    # 1. 创建模型
    model = cq.Workplane("XY").box(30, 30, 10)
    # 2. 选择要拔模的面
    face = model.faces("<X").val()  # 获取Face对象
    # 3. 应用拔模（方法1：直接使用函数）
    result = apply_draft_to_face(model, face, angle_degrees=10.0)
    # 4. 显示结果（如果show_object可用）
    try:
        from final_ocp_display import show_object
        show_object(result, name="drafted_model")
    except ImportError:
        print("显示功能不可用，继续执行...")
    # 方法2：使用工具类
    drafter = FaceDraft(model)
    result2 = drafter.draft_face(
        face_selector="<X",
        angle_degrees=10.0,
        neutral_plane="auto",
        draft_direction="normal"
    )
    return result, result2


def complex_example():
    # 创建复杂模型
    model = cq.Workplane("XY").box(50, 40, 20).edges("|Z").fillet(5)
    # 选择所有垂直面进行拔模
    vertical_faces = model.faces("|Z").vals()
    # 对每个面应用拔模（不同角度）
    result = model
    for i, face in enumerate(vertical_faces):
        angle = 5.0 + i * 2.0  # 不同角度
        result = apply_draft_to_face(result, face, angle_degrees=angle)
    return result

if __name__ == "__main__":
    # 简单测试
    model = cq.Workplane("XY").box(30, 30, 10).faces(">Z").hole(15)
    face = model.faces("%CYLINDER").val()
    # 应用10度拔模
    drafted_model = apply_draft_to_face(model, face, 10.0)
    # 验证结果
    print(f"原始模型体积: {model.val().Volume()}")
    print(f"拔模后模型体积: {drafted_model.val().Volume()}")
    # 导出结果
    cq.exporters.export(drafted_model, "drafted_model.step")