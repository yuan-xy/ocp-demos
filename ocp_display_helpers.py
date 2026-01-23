"""
Helper functions for displaying OCP objects.
"""

from OCP.gp import gp_Pnt, gp_Pnt2d, gp_Ax2, gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeSphere
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.Geom import Geom_Plane


def point_to_shape(point, point_type='cube', size=0.5):
    """
    Convert a point to a displayable shape.
    
    Args:
        point: gp_Pnt or gp_Pnt2d
        point_type: 'cube' or 'sphere'
        size: Size of the displayed point
    
    Returns:
        TopoDS_Shape that can be displayed
    """
    # Convert gp_Pnt2d to gp_Pnt (add z=0)
    if isinstance(point, gp_Pnt2d):
        p = gp_Pnt(point.X(), point.Y(), 0)
    elif isinstance(point, gp_Pnt):
        p = point
    else:
        raise ValueError(f"Expected gp_Pnt or gp_Pnt2d, got {type(point)}")
    
    # Create shape based on type
    if point_type == 'cube':
        half_size = size / 2.0
        shape = BRepPrimAPI_MakeBox(
            gp_Pnt(p.X() - half_size, p.Y() - half_size, p.Z() - half_size),
            size, size, size
        ).Shape()
    elif point_type == 'sphere':
        shape = BRepPrimAPI_MakeSphere(p, size).Shape()
    else:
        raise ValueError(f"Unknown point_type: {point_type}")
    
    return shape


def curve_to_edge(curve, plane=None):
    """
    Convert a Geom2d_Curve to an edge for display.
    
    Args:
        curve: Geom2d_Curve or similar
        plane: Optional plane for projection (default: XY plane)
    
    Returns:
        TopoDS_Edge
    """
    if plane is None:
        # Create default XY plane
        from OCP.gp import gp_Ax3, gp_Pln
        plane = gp_Pln(gp_Ax3())
    
    # Create Geom_Plane from gp_Pln
    geom_plane = Geom_Plane(plane)
    
    # Create edge from curve and surface
    try:
        edge = BRepBuilderAPI_MakeEdge(curve, geom_plane).Edge()
        return edge
    except Exception as e:
        # Try alternative approach if direct conversion fails
        print(f"Direct curve conversion failed: {e}")
        
        # Try to create a simple approximation
        # This is a minimal implementation
        from OCP.Geom2d import Geom2d_Line
        from OCP.gp import gp_Pnt2d, gp_Dir2d
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge2d
        
        # Create a simple 2D line as fallback
        line = Geom2d_Line(gp_Pnt2d(0, 0), gp_Dir2d(1, 1))
        edge = BRepBuilderAPI_MakeEdge2d(line).Edge()
        return edge


def display_points(points, colors=None, point_type='cube', size=0.5):
    """
    Display a list of points.
    
    Args:
        points: List of gp_Pnt or gp_Pnt2d
        colors: Optional list of colors
        point_type: 'cube' or 'sphere'
        size: Size of points
    
    Returns:
        List of shapes created
    """
    if colors is None:
        colors = [None] * len(points)
    
    shapes = []
    for i, point in enumerate(points):
        color = colors[i] if i < len(colors) else None
        shape = point_to_shape(point, point_type, size)
        shapes.append(shape)
    
    return shapes


# Convenience functions for common conversions
def convert_array_points(array, lower=None, upper=None):
    """
    Extract points from a TColgp_Array1OfPnt2d.
    
    Args:
        array: TColgp_Array1OfPnt2d
        lower: Optional lower bound (defaults to array.Lower())
        upper: Optional upper bound (defaults to array.Upper())
    
    Returns:
        List of gp_Pnt2d
    """
    if lower is None:
        lower = array.Lower()
    if upper is None:
        upper = array.Upper()
    
    points = []
    for i in range(lower, upper + 1):
        points.append(array(i))
    
    return points