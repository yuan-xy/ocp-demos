import math
from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakeWire,
)
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.GeomFill import GeomFill_SimpleBound, GeomFill_ConstrainedFilling
from OCP.GeomAbs import GeomAbs_C2
from OCP.BRepAdaptor import BRepAdaptor_CompCurve

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

try:
    from PIL import Image
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

def f_x2_y2(x, y):
    return x * x - y * y

def f_cosxsinxcosysiny(x, y):
    return 5 * math.cos(x) * math.sin(x) * math.sin(y) * math.cos(y)

def heightmap_from_equation(f, x_min=-1, x_max=1, y_min=-1, y_max=1):
    n = 100
    step_x = (x_max - x_min) / n
    x_ = [x_min + i * step_x for i in range(n)]
    step_y = (y_max - y_min) / n
    y_ = [y_min + i * step_y for i in range(n)]
    
    array = TColgp_Array2OfPnt(1, len(x_), 1, len(y_))
    i = 1
    for x in x_:
        j = 1
        for y in y_:
            z = f(x, y)
            array.SetValue(i, j, gp_Pnt(x, y, z))
            j += 1
        i += 1
    
    bspl_surface = GeomAPI_PointsToBSplineSurface(
        array, 3, 8, GeomAbs_C2, 0.001
    ).Surface()
    face = BRepBuilderAPI_MakeFace(bspl_surface, 1e-6).Face()
    show_object(face, color=blue_color())

def boundary_curve_from_2_points(p1, p2):
    e0 = BRepBuilderAPI_MakeEdge(p1, p2).Edge()
    w0 = BRepBuilderAPI_MakeWire(e0).Wire()
    adap = BRepAdaptor_CompCurve(w0)
    boundary = GeomFill_SimpleBound(adap, 1e-6, 1e-6)
    return boundary

def heightmap_from_image():
    if not HAVE_PIL:
        print("PIL not available.")
        return
    try:
        heightmap = Image.open("assets/mountain_heightmap.jpg")
    except FileNotFoundError:
        print("Image file not found.")
        return
    width = heightmap.size[0]
    height = heightmap.size[1]
    for i in range(1, width):
        for j in range(1, height):
            height_value = heightmap.getpixel((i - 1, j - 1))[0]
            v1 = gp_Pnt(i, j, float(height_value) / 10)
            height_value = heightmap.getpixel((i, j - 1))[0]
            v2 = gp_Pnt(i + 1, j, float(height_value) / 10)
            height_value = heightmap.getpixel((i, j))[0]
            v3 = gp_Pnt(i + 1, j + 1, float(height_value) / 10)
            height_value = heightmap.getpixel((i - 1, j))[0]
            v4 = gp_Pnt(i, j + 1, float(height_value) / 10)
            
            b1 = boundary_curve_from_2_points(v1, v2)
            b2 = boundary_curve_from_2_points(v2, v3)
            b3 = boundary_curve_from_2_points(v3, v4)
            b4 = boundary_curve_from_2_points(v4, v1)
            
            bConstrainedFilling = GeomFill_ConstrainedFilling(8, 2)
            bConstrainedFilling.Init(b1, b2, b3, b4, False)
            srf1 = bConstrainedFilling.Surface()
            patch = BRepBuilderAPI_MakeFace()
            bounds = True
            toldegen = 1e-6
            patch.Init(srf1, bounds, toldegen)
            patch.Build()
            show_object(patch.Face(), color=green_color())

if __name__ == "__main__":
    heightmap_from_equation(f_x2_y2)
    heightmap_from_equation(f_cosxsinxcosysiny, 0, math.pi, 0, math.pi)
    if HAVE_PIL:
        heightmap_from_image()
    show_all()
