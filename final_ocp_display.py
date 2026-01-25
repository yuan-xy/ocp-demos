"""
OCP Display Module using VTK integration.
Provides a proper way to display OCP objects with color support.
"""

import sys
from typing import Optional, List, Union, Tuple
import vtk

# OCP imports
from OCP.IVtkOCC import IVtkOCC_Shape, IVtkOCC_ShapeMesher
from OCP.IVtkVTK import IVtkVTK_ShapeData, IVtkVTK_View
from OCP.Quantity import Quantity_Color, Quantity_NOC_RED, Quantity_NOC_GREEN, Quantity_NOC_BLUE, Quantity_TOC_RGB
from OCP.Quantity import Quantity_NOC_YELLOW, Quantity_NOC_CYAN, Quantity_NOC_MAGENTA, Quantity_NOC_BLACK
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS_Vertex

# Global display instance
_global_display = None

def init_display(window_title: str = "OCP Viewer", width: int = 800, height: int = 600):
    """
    Initialize the global display instance.
    
    Args:
        window_title: Window title
        width: Window width
        height: Window height
    """
    global _global_display
    if _global_display is None:
        _global_display = OCPDisplay(window_title, width, height)
        _global_display._setup_vtk_window()
    return _global_display

def get_display():
    """Get the global display instance, initializing if necessary."""
    if _global_display is None:
        init_display()
    return _global_display


class OCPDisplay:
    """
    Main class for displaying OCP objects using VTK.
    """
    
    def __init__(self, window_title: str = "OCP Viewer", width: int = 800, height: int = 600):
        """
        Initialize the display.
        
        Args:
            window_title: Title of the display window
            width: Window width
            height: Window height
        """
        self.window_title = window_title
        self.width = width
        self.height = height
        
        # VTK components
        self.renderer = vtk.vtkRenderer()
        self.render_window = vtk.vtkRenderWindow()
        self.interactor = vtk.vtkRenderWindowInteractor()
        
        # Color mapping for convenience
        self.color_map = {
            'red': Quantity_NOC_RED,
            'green': Quantity_NOC_GREEN,
            'blue': Quantity_NOC_BLUE,
            'yellow': Quantity_NOC_YELLOW,
            'cyan': Quantity_NOC_CYAN,
            'magenta': Quantity_NOC_MAGENTA,
        }
    
    def _setup_vtk_window(self):
        """Set up the VTK display window."""
        # Configure renderer
        self.renderer.SetBackground(1.0, 1.0, 1.0)
        
        # Create render window
        self.render_window.AddRenderer(self.renderer)
        self.render_window.SetSize(self.width, self.height)
        self.render_window.SetWindowName(self.window_title)
        
        # Create interactor
        self.interactor.SetRenderWindow(self.render_window)
        
        # Set up view
        view = IVtkVTK_View(self.renderer)
    
    def add_shape(self, shape, color: Optional[Union[Quantity_Color, str, Tuple]] = None):
        """
        Add an OCP shape to the display.
        
        Args:
            shape: TopoDS_Shape or other OCP shape
            color: Optional color. Can be:
                   - Quantity_Color object
                   - String color name ('red', 'green', etc.)
                   - RGB tuple (r, g, b) where each value is 0-1
        """
        # Convert to IVtkOCC_Shape
        ivtk_shape = IVtkOCC_Shape(shape)
        
        # Create shape data
        shape_data = IVtkVTK_ShapeData()
        
        # Build mesh
        mesher = IVtkOCC_ShapeMesher()
        mesher.Build(ivtk_shape, shape_data)
        
        # Get VTK poly data
        poly_data = shape_data.getVtkPolyData()
        
        # Create mapper and actor
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputData(poly_data)
        
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        
        # Set color if provided
        if color is not None:
            self._apply_color_to_actor(actor, color)
        
        # Special handling for vertices
        if isinstance(shape, TopoDS_Vertex):
            prop = actor.GetProperty()
            prop.SetRepresentationToPoints()
            prop.SetPointSize(10)
            # breakpoint()
            if color is None:
                prop.SetColor(0, 0, 0)  # Black for better contrast
            elif isinstance(color, tuple) and len(color) == 4:
                # RGBA tuple, ensure opacity is set
                prop.SetOpacity(color[3])
        
        # Add actor to renderer
        self.renderer.AddActor(actor)
        
        return actor
    
    def _apply_color_to_actor(self, actor: vtk.vtkActor, color: Union[Quantity_Color, str, Tuple]):
        """
        Apply color to a VTK actor.
        
        Args:
            actor: VTK actor
            color: Color specification
        """
        prop = actor.GetProperty()
        
        if isinstance(color, Quantity_Color):
            # Convert Quantity_Color to RGB
            r, g, b = color.Red(), color.Green(), color.Blue()
            prop.SetColor(r, g, b)
            
        elif isinstance(color, str):
            # Color name
            if color.lower() in self.color_map:
                qcolor = Quantity_Color(self.color_map[color.lower()])
                r, g, b = qcolor.Red(), qcolor.Green(), qcolor.Blue()
                prop.SetColor(r, g, b)
            else:
                # Try to parse as hex or use default
                print(f"Warning: Unknown color name '{color}'. Using default red.")
                prop.SetColor(1.0, 0.0, 0.0)
                
        elif isinstance(color, tuple) and len(color) == 3:
            # RGB tuple (0-1)
            prop.SetColor(color[0], color[1], color[2])
            
        elif isinstance(color, tuple) and len(color) == 4:
            # RGBA tuple (0-1)
            prop.SetColor(color[0], color[1], color[2])
            prop.SetOpacity(color[3])
    
    def show(self):
        """Display the window and start the interaction."""
        if not self.render_window.GetRenderers().GetNumberOfItems():
            print("Warning: No shapes added to display.")
            return
        
        # Check for test mode
        import os
        if os.environ.get('OCP_TEST_MODE') == '1':
            print("Test mode: Skipping window display.")
            return
        
        # Fit view to all actors
        self.renderer.ResetCamera()
        
        # Render and start interaction
        self.render_window.Render()
        self.interactor.Start()
    
    def clear(self):
        """Clear all shapes from the display."""
        self.renderer.RemoveAllViewProps()


# Convenience functions
def show_ocp(shape, color: Optional[Union[Quantity_Color, str, Tuple]] = None, 
             window_title: str = "OCP Viewer", width: int = 800, height: int = 600):
    """
    Display an OCP shape.
    
    Args:
        shape: OCP shape to display
        color: Optional color (Quantity_Color, string, or RGB tuple)
        window_title: Window title
        width: Window width
        height: Window height
    """
    display = OCPDisplay(window_title, width, height)
    display._setup_vtk_window()
    display.add_shape(shape, color)
    display.show()


def show_ocp_multi(shapes: List, colors: Optional[List] = None,
                   window_title: str = "OCP Viewer", width: int = 800, height: int = 600):
    """
    Display multiple OCP shapes.
    
    Args:
        shapes: List of OCP shapes
        colors: Optional list of colors (same length as shapes)
        window_title: Window title
        width: Window width
        height: Window height
    """
    if colors is None:
        colors = [None] * len(shapes)
    
    display = OCPDisplay(window_title, width, height)
    display._setup_vtk_window()
    
    for i, shape in enumerate(shapes):
        color = colors[i] if i < len(colors) else None
        display.add_shape(shape, color)
    
    display.show()


# Color helper functions
def red_color() -> Quantity_Color:
    """Create a red color."""
    return Quantity_Color(Quantity_NOC_RED)

def green_color() -> Quantity_Color:
    """Create a green color."""
    return Quantity_Color(Quantity_NOC_GREEN)

def blue_color() -> Quantity_Color:
    """Create a blue color."""
    return Quantity_Color(Quantity_NOC_BLUE)

def yellow_color() -> Quantity_Color:
    """Create a yellow color."""
    return Quantity_Color(Quantity_NOC_YELLOW)

def cyan_color() -> Quantity_Color:
    """Create a cyan color."""
    return Quantity_Color(Quantity_NOC_CYAN)

def magenta_color() -> Quantity_Color:
    """Create a magenta color."""
    return Quantity_Color(Quantity_NOC_MAGENTA)

def black_color() -> Quantity_Color:
    """Create a black color."""
    return Quantity_Color(Quantity_NOC_BLACK)

def rgb_color(r: float, g: float, b: float) -> Quantity_Color:
    """
    Create a color from RGB values (0-1).
    
    Args:
        r: Red component (0-1)
        g: Green component (0-1)
        b: Blue component (0-1)
    """
    return Quantity_Color(r, g, b, Quantity_TOC_RGB)


def show_all():
    """Display all objects added via show_object in a single window."""
    display = get_display()
    display.show()


def _combine_color_and_alpha(color, alpha: float):
    """
    Combine color and alpha into an RGBA tuple.
    
    Args:
        color: Color specification (Quantity_Color, str, RGB tuple, RGBA tuple, or None)
        alpha: Alpha value (0.0-1.0)
    
    Returns:
        RGBA tuple (r, g, b, a) or original color if no transformation needed
    """
    if color is None:
        # Default to red with alpha
        return (1.0, 0.0, 0.0, alpha)
    
    # Module-level color map for string colors
    color_map = {
        'red': (1.0, 0.0, 0.0),
        'green': (0.0, 1.0, 0.0),
        'blue': (0.0, 0.0, 1.0),
        'yellow': (1.0, 1.0, 0.0),
        'cyan': (0.0, 1.0, 1.0),
        'magenta': (1.0, 0.0, 1.0),
    }
    
    if isinstance(color, Quantity_Color):
        r, g, b = color.Red(), color.Green(), color.Blue()
        return (r, g, b, alpha)
    
    elif isinstance(color, str):
        if color.lower() in color_map:
            r, g, b = color_map[color.lower()]
            return (r, g, b, alpha)
        else:
            # Unknown color name, default to red
            print(f"Warning: Unknown color name '{color}'. Using default red.")
            return (1.0, 0.0, 0.0, alpha)
    
    elif isinstance(color, tuple):
        if len(color) == 3:
            # RGB tuple
            return (color[0], color[1], color[2], alpha)
        elif len(color) == 4:
            # RGBA tuple, replace alpha
            return (color[0], color[1], color[2], alpha)
        else:
            raise ValueError(f"Invalid color tuple length: {len(color)}. Expected 3 or 4.")
    
    else:
        # Unknown color type, return as-is (will be handled by add_shape)
        return color


# For backward compatibility with pythonocc-core style
def show_object(obj, name: Optional[str] = None, options: Optional[dict] = None, color=None, alpha: float = 1.0):
    """
    Add an object to the global display.
    
    Args:
        obj: OCP object to display
        name: Optional name (ignored, kept for compatibility)
        options: Optional dictionary with 'color' key
        color: Optional color (Quantity_Color, string, or RGB tuple)
        alpha: Transparency value (0.0 = fully transparent, 1.0 = fully opaque)
    """
    # Validate alpha
    if not 0.0 <= alpha <= 1.0:
        raise ValueError(f"alpha must be between 0.0 and 1.0, got {alpha}")
    
    color_param = color
    if color_param is None and options and 'color' in options:
        color_param = options['color']
    
    # If alpha is not 1.0, we need to combine color and alpha into RGBA tuple
    if alpha < 1.0 or (isinstance(color_param, tuple) and len(color_param) == 4):
        color_param = _combine_color_and_alpha(color_param, alpha)
    
    display = get_display()
    display.add_shape(obj, color_param)