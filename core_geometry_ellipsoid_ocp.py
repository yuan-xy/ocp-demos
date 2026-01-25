from OCP.gp import gp_Pnt, gp_XYZ, gp_Mat, gp_GTrsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.IFSelect import IFSelect_ReturnStatus

from final_ocp_display import show_object, show_all, black_color, blue_color


orig = gp_Pnt(0.0, 0.0, 0.0)
sphere = BRepPrimAPI_MakeSphere(orig, 50.0).Solid()

# be careful that the following scale numbers are "not too big",
# otherwise boolean operations can be buggy
a1 = 17.1
a2 = 7.1
a3 = 13.5
gTrsf = gp_GTrsf(gp_Mat(a1, 0, 0, 0, a2, 0, 0, 0, a3), gp_XYZ(0.0, 112.2, 0.0))
ellipsoid = BRepBuilderAPI_GTransform(sphere, gTrsf).Shape()

# Export ellipsoid to STEP file
writer = STEPControl_Writer()
writer.Transfer(ellipsoid, STEPControl_AsIs)
writer.Write("ellipsoid.step")
print("Exported ellipsoid to ellipsoid.step")

# then perform a boolean intersection with a box
box = BRepPrimAPI_MakeBox(
    gp_Pnt(-1000, -1000, -1000), gp_Pnt(1000, 112.2, 1000)
).Shape()
common = BRepAlgoAPI_Common(box, ellipsoid).Shape()
if common.IsNull():
    raise AssertionError("common result is Null.")

show_object(box, color=black_color(), alpha=0.2)
show_object(ellipsoid, color=blue_color(), alpha=0.9)
show_object(common, color=black_color(), alpha=0.2)

show_all()