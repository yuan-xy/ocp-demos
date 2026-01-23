from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepTools import BRepTools_History
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopTools import TopTools_ListOfShape

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

box = BRepPrimAPI_MakeBox(100, 100, 100).Shape()
cylinder = BRepPrimAPI_MakeCylinder(
    gp_Ax2(gp_Pnt(50, 50, 0), gp_Dir(0, 0, 1)), 50, 150
).Shape()

fuse = BRepAlgoAPI_Fuse(box, cylinder)
fuse.Build()
merged_shape = fuse.Shape()

history = BRepTools_History()
history.Merge(fuse.History())

def iter_type(shp, type=TopAbs_FACE):
    exp = TopExp_Explorer(shp, type)
    while exp.More():
        yield exp.Current()
        exp.Next()

def iter_list_of_shape(list_of_shape):
    # In OCP, TopTools_ListOfShape might be iterable
    for shape in list_of_shape:
        yield shape

print("History of the merge operation:")
for fi, face in enumerate(iter_type(box)):
    for i in range(history.Generated(face).Size()):
        print(
            f"Generated from box face no {fi}: {list(iter_list_of_shape(history.Generated(face)))}"
        )
for fi, face in enumerate(iter_type(cylinder)):
    for i in range(history.Generated(face).Size()):
        print(
            f"Generated from cylinder face no {fi}: {list(iter_list_of_shape(history.Generated(face)))}"
        )

show_object(box, color=red_color())
show_object(cylinder, color=green_color())
show_object(merged_shape, color=blue_color())
show_all()