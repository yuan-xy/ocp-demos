from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeSolid
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeOffsetShape
from OCP.Geom import Geom_BezierCurve
from OCP.Law import Law_Linear
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.gp import gp_Circ, gp_Pnt, gp_Dir, gp_Ax2
from OCP.TopAbs import TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, magenta_color


def create_pipe_shell():
    """Create a pipe shell by sweeping a circular profile along a Bezier spine"""
    # Creation of points for the spine
    array = TColgp_Array1OfPnt(1, 5)
    array.SetValue(1, gp_Pnt(1, 4, 0))
    array.SetValue(2, gp_Pnt(2, 2, 0))
    array.SetValue(3, gp_Pnt(3, 3, 0))
    array.SetValue(4, gp_Pnt(4, 3, 0))
    array.SetValue(5, gp_Pnt(5, 5, 0))
    
    # Creation of a Bezier Curve as the spine
    bz_curv = Geom_BezierCurve(array)
    bz_curv_edge = BRepBuilderAPI_MakeEdge(bz_curv).Edge()
    bz_curv_wire = BRepBuilderAPI_MakeWire(bz_curv_edge).Wire()
    
    # Creation of profile to sweep along the spine
    circle = gp_Circ(gp_Ax2(gp_Pnt(0,0,0), gp_Dir(0,0,1), gp_Dir(1,0,0)), 1)
    circle.SetLocation(array(1))  # Set at first point of spine
    circle_edge = BRepBuilderAPI_MakeEdge(circle).Edge()
    circle_wire = BRepBuilderAPI_MakeWire(circle_edge).Wire()
    
    # Creation of the law to dictate the evolution of the profile
    brep1 = BRepOffsetAPI_MakePipeShell(bz_curv_wire)
    law_f = Law_Linear()
    law_f.Set(0, 0.5, 1, 1)  # Linear evolution from 0.5 to 1.0
    brep1.SetLaw(circle_wire, law_f, False, True)
    
    # Build the shape
    brep1.Build()
    # breakpoint()
    if not brep1.IsDone():
        raise RuntimeError("Failed to create pipe shell")
    
    return brep1.Shape(), bz_curv_wire, circle_wire


def convert_shell_to_solid(shell_shape):
    """Convert a shell to a solid if possible"""
    # Check if the shape is a shell
    explorer = TopExp_Explorer()
    explorer.Init(shell_shape, TopAbs_SHELL)
    if not explorer.More():
        print("Shape is not a shell, returning original shape")
        return shell_shape
    
    # Get the first shell
    shell = TopoDS.Shell_s(explorer.Current())
    
    # Try to make a solid from the shell
    solid_maker = BRepBuilderAPI_MakeSolid(shell)
    if solid_maker.IsDone():
        solid = solid_maker.Solid()
        print("Successfully converted shell to solid")
        return solid
    else:
        print("Failed to convert shell to solid, trying offset...")
        # Try to create a thick solid by offsetting
        try:
            offset_maker = BRepOffsetAPI_MakeOffsetShape()
            offset_maker.PerformBySimple(shell, 0.1)  # 0.1mm thickness
            if offset_maker.IsDone():
                offset_shape = offset_maker.Shape()
                print("Created solid with thickness using offset")
                return offset_shape
        except:
            pass
        
        print("All conversion attempts failed, returning original shell")
        return shell_shape


if __name__ == "__main__":
    # Create the pipe shell
    pipe_shape, spine_wire, profile_wire = create_pipe_shell()
    
    print("Created pipe shell using BRepOffsetAPI_MakePipeShell")
    print("Spine: Bezier curve through 5 control points")
    print("Profile: Circle with radius 1")
    print("Law: Linear evolution from radius 0.5 to 1.0")
    
    # Convert shell to solid
    solid_shape = convert_shell_to_solid(pipe_shape)
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    from OCP.Interface import Interface_Static
    from OCP.IFSelect import IFSelect_ReturnStatus
    writer = STEPControl_Writer()
    writer.Transfer(solid_shape, STEPControl_AsIs)
    writer.Write("solid_shape.step")
    print("Exported solid_shape to solid_shape.step")
    
    # Display the pipe shell in green with transparency
    # show_object(pipe_shape, color=green_color(), alpha=0.3)
    
    # Display the solid in magenta
    show_object(solid_shape, color=magenta_color(), alpha=0.7)
    
    # Display the spine wire in red
    show_object(spine_wire, color=red_color())
    
    # Display the profile wire in blue (at start location)
    show_object(profile_wire, color=blue_color())
    
    # Display control points as vertices
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    
    array = TColgp_Array1OfPnt(1, 5)
    array.SetValue(1, gp_Pnt(1, 4, 0))
    array.SetValue(2, gp_Pnt(2, 2, 0))
    array.SetValue(3, gp_Pnt(3, 3, 0))
    array.SetValue(4, gp_Pnt(4, 3, 0))
    array.SetValue(5, gp_Pnt(5, 5, 0))
    
    for i in range(1, 6):
        pnt = array(i)
        vertex = BRepBuilderAPI_MakeVertex(pnt).Vertex()
        show_object(vertex, color=red_color())
    
    # Show all objects in a single window
    show_all()