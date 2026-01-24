from OCP.BRepAlgoAPI import (
    BRepAlgoAPI_Fuse,
    BRepAlgoAPI_Common,
    BRepAlgoAPI_Section,
    BRepAlgoAPI_Cut,
)
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import (
    BRepPrimAPI_MakeBox,
    BRepPrimAPI_MakeWedge,
    BRepPrimAPI_MakeSphere,
    BRepPrimAPI_MakeTorus,
)
from OCP.gp import gp_Vec, gp_Ax2, gp_Pnt, gp_Dir, gp_Pln, gp_Trsf

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def translate_topods_from_vector(brep_or_iterable, vec, copy=False):
    trns = gp_Trsf()
    trns.SetTranslation(vec)
    brep_trns = BRepBuilderAPI_Transform(brep_or_iterable, trns, copy)
    brep_trns.Build()
    return brep_trns.Shape()


def fuse():
    box1 = BRepPrimAPI_MakeBox(2, 1, 1).Shape()
    box2 = BRepPrimAPI_MakeBox(2, 1, 1).Shape()
    box1 = translate_topods_from_vector(box1, gp_Vec(0.5, 0.5, 0))
    fuse_shp = BRepAlgoAPI_Fuse(box1, box2).Shape()
    show_object(fuse_shp, color=blue_color())


def common():
    axe = gp_Ax2(gp_Pnt(10, 10, 10), gp_Dir(1, 2, 1))
    Box = BRepPrimAPI_MakeBox(axe, 60, 80, 100).Shape()
    Wedge = BRepPrimAPI_MakeWedge(60.0, 100.0, 80.0, 20.0).Shape()
    CommonSurface = BRepAlgoAPI_Common(Box, Wedge).Shape()
    show_object(Box, color=red_color())
    show_object(Wedge, color=green_color())
    show_object(CommonSurface, color=blue_color())


def slicer():
    Zmin, Zmax, deltaZ = -100, 100, 5
    shape = BRepPrimAPI_MakeSphere(60.0).Shape()
    D = gp_Dir(0.0, 0.0, 1.0)
    sections = []
    for z in range(Zmin, Zmax, deltaZ):
        P = gp_Pnt(0, 0, z)
        Pln = gp_Pln(P, D)
        face = BRepBuilderAPI_MakeFace(Pln).Shape()
        section_shp = BRepAlgoAPI_Section(shape, face)
        if section_shp.IsDone():
            sections.append(section_shp)
    show_object(shape, color=red_color())
    for section_ in sections:
        show_object(section_.Shape(), color=green_color())


def section():
    torus = BRepPrimAPI_MakeTorus(120, 20).Shape()
    radius = 120.0
    sections = []
    for i in range(-3, 4):
        sphere = BRepPrimAPI_MakeSphere(gp_Pnt(26 * 3 * i, 0, 0), radius).Shape()
        section_shp = BRepAlgoAPI_Section(torus, sphere, False)
        section_shp.ComputePCurveOn1(True)
        section_shp.Approximation(True)
        section_shp.Build()
        sections.append(section_shp)
    show_object(torus, color=red_color())
    for section_ in sections:
        show_object(section_.Shape(), color=green_color())


def cut():
    Box = BRepPrimAPI_MakeBox(200, 60, 60).Shape()
    Sphere = BRepPrimAPI_MakeSphere(gp_Pnt(100, 20, 20), 80).Shape()
    Cut = BRepAlgoAPI_Cut(Sphere, Box).Shape()
    # import cadquery as cq
    # cqBox = cq.Shape(Box)
    # cqSphere = cq.Shape(Sphere)
    # cqCut = cq.Shape(Cut)
    # breakpoint()
    show_object(Box, color=red_color(), alpha=0.1)
    show_object(Cut, color=blue_color())


if __name__ == "__main__":
    # fuse()
    # common()
    # slicer()
    # section()
    cut()
    show_all()