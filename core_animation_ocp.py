#!/usr/bin/env python3
"""Animation demo ported to OCP architecture."""

import time
from math import pi

from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir, gp_Trsf
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.TopLoc import TopLoc_Location

# Import our OCP display module
from final_ocp_display import show_object, show_all, get_display


def build_shape():
    """Create and display a cube."""
    boxshp = BRepPrimAPI_MakeBox(50.0, 50.0, 50.0).Shape()
    return boxshp


def rotating_cube_1_axis():
    """Rotate cube around a single axis (simplified animation)."""
    print("Starting single-axis rotation demo...")
    
    # Create cube
    boxshp = build_shape()
    
    # Create transform for rotation
    ax1 = gp_Ax1(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(0.0, 0.0, 1.0))  # Z-axis
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    
    # Simple animation with 5 steps
    n_steps = 5
    print(f"Showing {n_steps} rotation steps...")
    
    for step in range(n_steps + 1):
        # Calculate rotation angle for this step
        angle = (2 * pi / n_steps) * step
        
        # Create transform
        aCubeTrsf = gp_Trsf()
        aCubeTrsf.SetRotation(ax1, angle)
        
        # Apply transform
        transformed_shape = BRepBuilderAPI_Transform(boxshp, aCubeTrsf).Shape()
        
        # Get display and clear previous
        display = get_display()
        display.clear()
        
        # Display at this angle
        color_intensity = 0.2 + (step / n_steps) * 0.8
        show_object(transformed_shape, color=(color_intensity, 0.0, 1.0 - color_intensity), alpha=0.8)
        
        # Small delay (not real-time, just for demonstration)
        if step < n_steps:
            time.sleep(0.5)
            print(f"  Step {step + 1}/{n_steps} completed")
    
    print("Animation demo completed.")
    print("Note: Original version performed 200 rotations with real-time updates.")
    
    # Show final position
    show_all()


def rotating_cube_2_axis():
    """Rotate cube around two axes (simplified animation)."""
    print("Starting two-axis rotation demo...")
    
    # Create cube
    boxshp = build_shape()
    
    # Create transforms for rotation around two axes
    ax1 = gp_Ax1(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(0.0, 0.0, 1.0))  # Z-axis
    ax2 = gp_Ax1(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(0.0, 1.0, 0.0))  # Y-axis
    
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    
    # Simple animation with 5 steps
    n_steps = 5
    print(f"Showing {n_steps} rotation steps around two axes...")
    
    for step in range(n_steps + 1):
        # Calculate rotation angles for this step
        angle = (2 * pi / n_steps) * step
        
        # Create transforms for each axis
        a_cube_trsf = gp_Trsf()
        a_cube_trsf2 = gp_Trsf()
        
        a_cube_trsf.SetRotation(ax1, angle)
        a_cube_trsf2.SetRotation(ax2, angle)
        
        # Combine transforms
        combined_trsf = a_cube_trsf * a_cube_trsf2
        
        # Apply combined transform
        transformed_shape = BRepBuilderAPI_Transform(boxshp, combined_trsf).Shape()
        
        # Get display and clear previous
        display = get_display()
        display.clear()
        
        # Display at this angle (cycling colors)
        hue = step / n_steps
        r = 1.0 - hue
        g = hue
        b = 0.5 + hue * 0.5
        
        show_object(transformed_shape, color=(r, g, b), alpha=0.8)
        
        # Small delay
        if step < n_steps:
            time.sleep(0.5)
            print(f"  Step {step + 1}/{n_steps} completed")
    
    print("Two-axis animation demo completed.")
    print("Note: Original version performed 200 rotations with real-time updates.")
    
    # Show final position
    show_all()


if __name__ == "__main__":
    print("OCP Animation Demo")
    print("=" * 50)
    
    # Run single-axis rotation demo
    rotating_cube_1_axis()
    
    print("\n" + "=" * 50 + "\n")
    
    # Clear previous display
    display = get_display()
    display.clear()
    
    # Run two-axis rotation demo
    rotating_cube_2_axis()