from OCP.gp import gp_Pnt
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def detect_shape_overlap():
    """Detect overlapping faces between two intersecting boxes"""
    
    # create two boxes that intersect
    box1 = BRepPrimAPI_MakeBox(gp_Pnt(0, 0, 0), gp_Pnt(20, 20, 20)).Shape()
    box2 = BRepPrimAPI_MakeBox(gp_Pnt(10, 10, 10), gp_Pnt(30, 30, 30)).Shape()
    
    # Method 1: Check if boxes intersect using minimal distance
    dss = BRepExtrema_DistShapeShape(box1, box2)
    dss.Perform()
    
    if dss.IsDone():
        min_distance = dss.Value()
        print(f"Minimal distance between boxes: {min_distance}")
        if min_distance == 0.0:
            print("Boxes intersect (distance = 0)")
        else:
            print(f"Boxes do not intersect (distance = {min_distance})")
    
    # Method 2: Compute intersection shape
    common = BRepAlgoAPI_Common(box1, box2)
    if common.IsDone():
        intersection = common.Shape()
        if not intersection.IsNull():
            print("Intersection shape computed successfully")
            
            # Count faces in intersection
            explorer = TopExp_Explorer()
            explorer.Init(intersection, TopAbs_FACE)
            intersection_faces = []
            while explorer.More():
                face = TopoDS.Face_s(explorer.Current())
                intersection_faces.append(face)
                explorer.Next()
            
            print(f"Intersection contains {len(intersection_faces)} faces")
            return box1, box2, intersection_faces
        else:
            print("Intersection shape is Null")
            return box1, box2, []
    else:
        print("Intersection computation failed")
        return box1, box2, []


if __name__ == "__main__":
    print("=== Shape Overlap Detection ===")
    print("Detecting overlapping faces between two intersecting boxes")
    print("-" * 50)
    
    box1, box2, intersection_faces = detect_shape_overlap()
    
    # Display boxes with transparency
    show_object(box1, color=blue_color(), alpha=0.3)
    show_object(box2, color=green_color(), alpha=0.3)
    
    # Display intersection faces in red
    for face in intersection_faces:
        show_object(face, color=red_color())
    
    print("\n=== Display Legend ===")
    print("Blue: Box 1 (transparent)")
    print("Green: Box 2 (transparent)")
    print("Red: Intersection faces")
    
    show_all()