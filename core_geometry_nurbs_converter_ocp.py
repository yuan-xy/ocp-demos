from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from OCP.BRepBuilderAPI import BRepBuilderAPI_NurbsConvert
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.GeomAbs import GeomAbs_BSplineSurface

from final_ocp_display import show_object, show_all, red_color, green_color


def explore_nurbs_conversion():
    base_shape = BRepPrimAPI_MakeTorus(30, 10).Shape()
    
    # conversion to a nurbs representation
    nurbs_converter = BRepBuilderAPI_NurbsConvert(base_shape, True)
    converted_shape = nurbs_converter.Shape()
    
    # Display both shapes for comparison
    show_object(base_shape, color=red_color(), alpha=0.3)
    show_object(converted_shape, color=green_color(), alpha=0.3)
    
    # now, all edges should be BSpline curves and surfaces BSpline surfaces
    explorer = TopExp_Explorer()
    explorer.Init(converted_shape, TopAbs_FACE)
    
    fc_idx = 1
    while explorer.More():
        face = TopoDS.Face_s(explorer.Current())
        print(f"=== Face {fc_idx} ===")
        
        surf = BRepAdaptor_Surface(face, True)
        surf_type = surf.GetType()
        
        # check each of the is a BSpline surface
        if not surf_type == GeomAbs_BSplineSurface:
            print(f"Warning: Face {fc_idx} was not converted to a GeomAbs_BSplineSurface")
        else:
            # get the nurbs
            bsrf = surf.BSpline()
            print(f"UDegree: {bsrf.UDegree()}")
            print(f"VDegree: {bsrf.VDegree()}")
            
            # uknots array
            uknots = bsrf.UKnots()
            print("Uknots:", end="")
            for i in range(bsrf.NbUKnots()):
                print(f" {uknots(i+1)}", end="")
            
            # vknots array
            vknots = bsrf.VKnots()
            print("\nVknots:", end="")
            for i in range(bsrf.NbVKnots()):
                print(f" {vknots(i+1)}", end="")
            print("\n")
            
            # weights, a 2d array
            weights = bsrf.Weights()
            if weights is not None:
                print("Weights:", end="")
                for i in range(bsrf.NbUKnots()):
                    for j in range(bsrf.NbVKnots()):
                        print(f" {weights(i+1, j+1)}", end="")
                print()
            
            # control points (aka poles), as a 2d array
            poles = bsrf.Poles()
            if poles is not None:
                print("Poles (control points):", end="")
                for i in range(bsrf.NbUPoles()):
                    for j in range(bsrf.NbVPoles()):
                        p = poles(i+1, j+1)
                        print(f" ({p.X():.2f}, {p.Y():.2f}, {p.Z():.2f})", end="")
                print()
        
        fc_idx += 1
        explorer.Next()
    
    print(f"\nTotal faces analyzed: {fc_idx-1}")
    print("Red: Original torus")
    print("Green: NURBS-converted torus")
    
    return base_shape, converted_shape


if __name__ == "__main__":
    base_shape, converted_shape = explore_nurbs_conversion()
    show_all()