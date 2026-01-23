from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BOPAlgo import BOPAlgo_Builder

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

my_box1 = BRepPrimAPI_MakeBox(10.0, 20.0, 30.0).Shape()
my_box2 = BRepPrimAPI_MakeBox(20.0, 1.0, 30.0).Shape()

show_object(my_box1, color=red_color())
show_object(my_box2, color=green_color())

builder = BOPAlgo_Builder()
builder.AddArgument(my_box1)
builder.AddArgument(my_box2)
builder.SetRunParallel(True)
builder.Perform()

if builder.HasErrors():
    raise AssertionError("Failed with error: " + builder.DumpErrorsToString())
result = builder.Shape()
show_object(result, color=blue_color())

show_all()