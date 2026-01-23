import sys
from math import pi

from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeWire,
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_Transform,
)
from OCP.BRepFeat import (
    BRepFeat_MakePrism,
    BRepFeat_MakeDPrism,
    BRepFeat_SplitShape,
    BRepFeat_MakeLinearForm,
    BRepFeat_MakeRevol,
)
from OCP.BRepOffset import BRepOffset_Skin
from OCP.BRepOffsetAPI import (
    BRepOffsetAPI_MakeThickSolid,
    BRepOffsetAPI_MakeOffsetShape,
)
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.GCE2d import GCE2d_MakeLine
from OCP.Geom import Geom_Plane
from OCP.Geom2d import Geom2d_Circle
from OCP.GeomAbs import GeomAbs_Arc
from OCP.TopTools import TopTools_ListOfShape
from OCP.TopAbs import TopAbs_FACE, TopAbs_VERTEX, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Face, TopoDS_Vertex, TopoDS_Edge
from OCP.gp import (
    gp,
    gp_Pnt2d,
    gp_Circ2d,
    gp_Ax2d,
    gp_Dir2d,
    gp_Pnt,
    gp_Pln,
    gp_Vec,
    gp_Trsf,
    gp_GTrsf,
    gp_Ax1,
    gp_Dir,
)

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def get_faces(shape):
    exp = TopExp_Explorer()
    exp.Init(shape, TopAbs_FACE)
    faces = []
    while exp.More():
        faces.append(TopoDS.Face_s(exp.Current()))
        exp.Next()
    return faces

def get_vertices(shape):
    exp = TopExp_Explorer()
    exp.Init(shape, TopAbs_VERTEX)
    verts = []
    while exp.More():
        verts.append(TopoDS.Vertex_s(exp.Current()))
        exp.Next()
    return verts

def extrusion():
    import sys
    print("Step 1: Creating box...")
    sys.stdout.flush()
    Box = BRepPrimAPI_MakeBox(400.0, 250.0, 300.0)
    S = Box.Shape()
    print("Step 2: Displaying box...")
    show_object(S, color=blue_color())
    
    print("Step 3: Getting faces...")
    faces = get_faces(S)
    print(f"Found {len(faces)} faces")
    F = faces[0]
    
    print("Step 4: Getting surface...")
    surf = BRep_Tool.Surface_s(F)
    print(f"Surface type: {surf.__class__.__name__}")
    
    print("Step 5: Checking if plane...")
    if surf.IsKind("Geom_Plane"):
        print("Surface is a plane")
        Pln = surf.Pln()
        D = Pln.Axis().Direction()
        # D.Reverse()
        print(f"Direction: ({D.X()}, {D.Y()}, {D.Z()})")
    else:
        print("Surface is not a plane, using default direction")
        D = gp_Dir(0, 0, -1)
    
    print("Step 6: Creating wire...")
    MW = BRepBuilderAPI_MakeWire()
    p1 = gp_Pnt2d(200.0, -100.0)
    p2 = gp_Pnt2d(100.0, -100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    Edge1 = BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2))
    MW.Add(Edge1.Edge())
    print("Added edge 1")
    
    p1 = p2
    p2 = gp_Pnt2d(100.0, -200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    Edge2 = BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2))
    MW.Add(Edge2.Edge())
    print("Added edge 2")
    
    p1 = p2
    p2 = gp_Pnt2d(200.0, -200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    Edge3 = BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2))
    MW.Add(Edge3.Edge())
    print("Added edge 3")
    
    p1 = p2
    p2 = gp_Pnt2d(200.0, -100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    Edge4 = BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2))
    MW.Add(Edge4.Edge())
    print("Added edge 4")
    
    print("Step 7: Creating face from wire...")
    MKF = BRepBuilderAPI_MakeFace()
    MKF.Init(surf, False, 1e-6)
    MKF.Add(MW.Wire())
    if not MKF.IsDone():
        print("Error: Face not created properly")
        return
    FP = MKF.Face()
    print("Face created")
    
    print("Step 8: Creating prism feature...")
    MKP = BRepFeat_MakePrism(S, FP, F, D, False, True)
    print("Prism object created")
    print("Performing prism...")
    MKP.Perform(200.0)
    print("Prism performed")
    
    assert MKP.IsDone()
    res1 = MKP.Shape()
    print("Step 9: Displaying result...")
    show_object(res1, color=blue_color())
    print("extrusion() completed")

def brepfeat_prism():
    import sys
    print("1. brepfeat_prism started")
    sys.stdout.flush()
    print("2. Creating box...")
    sys.stdout.flush()
    box = BRepPrimAPI_MakeBox(400, 250, 300).Shape()
    print("3. Getting faces...")
    sys.stdout.flush()
    faces = get_faces(box)
    F = faces[4]
    print("4. Getting surface...")
    sys.stdout.flush()
    surf = BRep_Tool.Surface_s(F)
    c = gp_Circ2d(gp_Ax2d(gp_Pnt2d(200, 130), gp_Dir2d(1, 0)), 75)
    circle = Geom2d_Circle(c)
    wire = BRepBuilderAPI_MakeWire()
    wire.Add(BRepBuilderAPI_MakeEdge(circle, surf, 0.0, pi).Edge())
    wire.Add(BRepBuilderAPI_MakeEdge(circle, surf, pi, 2.0 * pi).Edge())
    print("5. Wire built")
    sys.stdout.flush()
    mkf = BRepBuilderAPI_MakeFace()
    mkf.Init(surf, False, 1e-6)
    mkf.Add(wire.Wire())
    print("6. Face built")
    sys.stdout.flush()
    new_face = mkf.Face()
    # breplib.BuildCurves3d(new_face)
    print("7. Creating BRepFeat_MakeDPrism...")
    sys.stdout.flush()
    prism = BRepFeat_MakeDPrism(box, mkf.Face(), F, 100, True, True)
    print("8. Performing prism...")
    sys.stdout.flush()
    prism.Perform(400)
    print("9. Prism performed")
    sys.stdout.flush()
    assert prism.IsDone()
    print("10. Showing object...")
    sys.stdout.flush()
    show_object(prism.Shape(), color=red_color())
    print("11. brepfeat_prism completed")

def thick_solid():
    S = BRepPrimAPI_MakeBox(150, 200, 110).Shape()
    verts = get_vertices(S)
    vert = verts[0]
    faces = get_faces(S)
    shapes = TopTools_ListOfShape()
    for f in faces:
        shapes.Append(f)
    ts = BRepOffsetAPI_MakeThickSolid()
    ts.MakeThickSolidByJoin(S, shapes, 15, 0.01)
    ts.Build()
    thick_solid = ts.Shape()
    show_object(thick_solid, color=green_color())

def offset_cube():
    S2 = BRepPrimAPI_MakeBox(gp_Pnt(300, 0, 0), 220, 140, 180).Shape()
    offsetB = BRepOffsetAPI_MakeOffsetShape()
    offsetB.PerformByJoin(S2, -20, 0.01, BRepOffset_Skin, False, False, GeomAbs_Arc)
    show_object(S2, color=blue_color())
    show_object(offsetB.Shape(), color=green_color())

def split_shape():
    S = BRepPrimAPI_MakeBox(gp_Pnt(-100, -60, -80), 150, 200, 170).Shape()
    asect = BRepAlgoAPI_Section(S, gp_Pln(1, 2, 1, -15), False)
    asect.ComputePCurveOn1(True)
    asect.Approximation(True)
    asect.Build()
    R = asect.Shape()
    asplit = BRepFeat_SplitShape(S)
    exp = TopExp_Explorer()
    exp.Init(R, TopAbs_EDGE)
    while exp.More():
        edg = TopoDS.Edge_s(exp.Current())
        face = TopoDS_Face()
        if asect.HasAncestorFaceOn1(edg, face):
            asplit.Add(edg, face)
        exp.Next()
    asplit.Build()
    show_object(asplit.Shape(), color=yellow_color())

def brep_feat_rib():
    mkw = BRepBuilderAPI_MakeWire()
    mkw.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(0.0, 0.0, 0.0), gp_Pnt(200.0, 0.0, 0.0)).Edge())
    mkw.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(200.0, 0.0, 0.0), gp_Pnt(200.0, 0.0, 50.0)).Edge())
    mkw.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(200.0, 0.0, 50.0), gp_Pnt(50.0, 0.0, 50.0)).Edge())
    mkw.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(50.0, 0.0, 50.0), gp_Pnt(50.0, 0.0, 200.0)).Edge())
    mkw.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(50.0, 0.0, 200.0), gp_Pnt(0.0, 0.0, 200.0)).Edge())
    S = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(mkw.Wire()).Face(), gp_Vec(gp_Pnt(0.0, 0.0, 0.0), gp_Pnt(0.0, 100.0, 0.0)))
    W = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Pnt(50.0, 45.0, 100.0), gp_Pnt(100.0, 45.0, 50.0)).Edge())
    aplane = Geom_Plane(0.0, 1.0, 0.0, -45.0)
    aform = BRepFeat_MakeLinearForm(S.Shape(), W.Wire(), aplane, gp_Vec(0.0, 10.0, 0.0), gp_Vec(0.0, 0.0, 0.0), 1, True)
    aform.Perform()
    if aform.IsDone():
        show_object(aform.Shape(), color=red_color())
    else:
        print("Warning: BRepFeat_MakeLinearForm not done")

def brep_feat_local_revolution():
    import sys
    print("1. brep_feat_local_revolution started")
    sys.stdout.flush()
    S = BRepPrimAPI_MakeBox(400.0, 250.0, 300.0).Shape()
    faces = get_faces(S)
    F1 = faces[2]
    print("2. Getting surface...")
    sys.stdout.flush()
    surf = BRep_Tool.Surface_s(F1)
    print("3. Creating axis...")
    sys.stdout.flush()
    D = gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0))
    print("4. Creating wire...")
    sys.stdout.flush()
    MW1 = BRepBuilderAPI_MakeWire()
    p1 = gp_Pnt2d(100.0, 100.0)
    p2 = gp_Pnt2d(200.0, 100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW1.Add(BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2)).Edge())
    p1 = gp_Pnt2d(200.0, 100.0)
    p2 = gp_Pnt2d(150.0, 200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW1.Add(BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2)).Edge())
    p1 = gp_Pnt2d(150.0, 200.0)
    p2 = gp_Pnt2d(100.0, 100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW1.Add(BRepBuilderAPI_MakeEdge(aline, surf, 0.0, p1.Distance(p2)).Edge())
    MKF1 = BRepBuilderAPI_MakeFace()
    MKF1.Init(surf, False, 1e-6)
    MKF1.Add(MW1.Wire())
    print("5. Face created")
    sys.stdout.flush()
    FP = MKF1.Face()
    # breplib.BuildCurves3d(FP)
    print("6. Creating BRepFeat_MakeRevol...")
    sys.stdout.flush()
    MKrev = BRepFeat_MakeRevol(S, FP, F1, D, 1, True)
    F2 = faces[4]
    print("7. Performing revolution...")
    sys.stdout.flush()
    MKrev.Perform(F2)
    print("8. Showing object...")
    sys.stdout.flush()
    if MKrev.IsDone():
        show_object(MKrev.Shape(), color=green_color())
    else:
        print("Warning: BRepFeat_MakeRevol not done")

def brep_feat_extrusion_protrusion():
    S = BRepPrimAPI_MakeBox(400.0, 250.0, 300.0).Shape()
    faces = get_faces(S)
    F = faces[0]
    surf1 = BRep_Tool.Surface_s(F)
    if surf1.IsKind("Geom_Plane"):
        Pl1 = Geom_Plane.DownCast(surf1)
        D1 = Pl1.Pln().Axis().Direction().Reversed()
    else:
        D1 = gp_Dir(0, 0, -1)  # 默认方向
    MW = BRepBuilderAPI_MakeWire()
    p1, p2 = gp_Pnt2d(200.0, -100.0), gp_Pnt2d(100.0, -100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW.Add(BRepBuilderAPI_MakeEdge(aline, surf1, 0.0, p1.Distance(p2)).Edge())
    p1, p2 = gp_Pnt2d(100.0, -100.0), gp_Pnt2d(100.0, -200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW.Add(BRepBuilderAPI_MakeEdge(aline, surf1, 0.0, p1.Distance(p2)).Edge())
    p1, p2 = gp_Pnt2d(100.0, -200.0), gp_Pnt2d(200.0, -200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW.Add(BRepBuilderAPI_MakeEdge(aline, surf1, 0.0, p1.Distance(p2)).Edge())
    p1, p2 = gp_Pnt2d(200.0, -200.0), gp_Pnt2d(200.0, -100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW.Add(BRepBuilderAPI_MakeEdge(aline, surf1, 0.0, p1.Distance(p2)).Edge())
    MKF = BRepBuilderAPI_MakeFace()
    MKF.Init(surf1, False, 1e-6)
    MKF.Add(MW.Wire())
    FP = MKF.Face()
    # breplib.BuildCurves3d(FP)
    MKP = BRepFeat_MakePrism(S, FP, F, D1, 0, True)
    MKP.PerformThruAll()
    res1 = MKP.Shape()
    show_object(res1, color=blue_color())
    F2 = faces[1]
    surf2 = BRep_Tool.Surface_s(F2)
    if surf2.IsKind("Geom_Plane"):
        Pl2 = Geom_Plane.DownCast(surf2)
        D2 = Pl2.Pln().Axis().Direction().Reversed()
    else:
        D2 = gp_Dir(0, -1, 0)  # 默认方向
    MW2 = BRepBuilderAPI_MakeWire()
    p1, p2 = gp_Pnt2d(100.0, 100.0), gp_Pnt2d(200.0, 100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW2.Add(BRepBuilderAPI_MakeEdge(aline, surf2, 0.0, p1.Distance(p2)).Edge())
    p1, p2 = gp_Pnt2d(200.0, 100.0), gp_Pnt2d(150.0, 200.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW2.Add(BRepBuilderAPI_MakeEdge(aline, surf2, 0.0, p1.Distance(p2)).Edge())
    p1, p2 = gp_Pnt2d(150.0, 200.0), gp_Pnt2d(100.0, 100.0)
    aline = GCE2d_MakeLine(p1, p2).Value()
    MW2.Add(BRepBuilderAPI_MakeEdge(aline, surf2, 0.0, p1.Distance(p2)).Edge())
    MKF2 = BRepBuilderAPI_MakeFace()
    MKF2.Init(surf2, False, 1e-6)
    MKF2.Add(MW2.Wire())
    MKF2.Build()
    FP = MKF2.Face()
    # breplib.BuildCurves3d(FP)
    MKP2 = BRepFeat_MakePrism(res1, FP, F2, D2, 0, True)
    MKP2.PerformThruAll()
    trf = gp_Trsf()
    trf.SetTranslation(gp_Vec(0, 0, 300))
    tr = BRepBuilderAPI_Transform(MKP2.Shape(), trf, True)
    fused = BRepAlgoAPI_Fuse(tr.Shape(), MKP2.Shape())
    fused.Build()
    show_object(fused.Shape(), color=green_color())

if __name__ == "__main__":
    # extrusion()
    # brepfeat_prism()
    # thick_solid()
    # offset_cube()
    # split_shape()
    # brep_feat_rib()
    brep_feat_local_revolution()
    # brep_feat_extrusion_protrusion()
    # show_all()
    print("Test completed without display")