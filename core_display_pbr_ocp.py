#!/usr/bin/env python3
"""PBR display demo ported to OCP architecture."""

import sys

from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.gp import gp_Vec, gp_Pnt, gp_Dir
from OCP.Quantity import Quantity_Color, Quantity_NOC_WHITE, Quantity_NOC_CORAL2

# Import our OCP display module
from final_ocp_display import show_object, show_all

# First create geometry
# For now, create a simple bottle shape (simplified)
# In the original, this is imported from core_classic_occ_bottle
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
bottle = BRepPrimAPI_MakeSphere(gp_Pnt(0, 0, 0), 15).Shape()

# Create table
table = BRepPrimAPI_MakeBox(100, 100, 10).Shape()
# Translate the table
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
trsf = gp_Trsf()
trsf.SetTranslation(gp_Vec(-50, -50, -10))
table = BRepBuilderAPI_Transform(table, trsf).Shape()

# Create glass (cone with inner cone cut out)
glass_out = BRepPrimAPI_MakeCone(7, 9, 25).Shape()
# Create inner cone (slightly smaller)
glass_in_trsf = gp_Trsf()
glass_in_trsf.SetTranslation(gp_Vec(0.0, 0.0, 0.2))
glass_in = BRepBuilderAPI_Transform(
    BRepPrimAPI_MakeCone(7, 9, 25).Shape(),
    glass_in_trsf
).Shape()
glass = BRepAlgoAPI_Cut(glass_out, glass_in).Shape()
# Translate the glass
glass_trsf = gp_Trsf()
glass_trsf.SetTranslation(gp_Vec(-30, -30, 0))
glass = BRepBuilderAPI_Transform(glass, glass_trsf).Shape()

# Display objects with basic colors
# Note: Full PBR support not yet implemented in OCP display module
print("Displaying objects with basic colors...")
print("Note: PBR materials and advanced lighting not yet supported in OCP display")

# Display bottle with metallic color (simulated)
show_object(bottle, color=(0.8, 0.8, 0.9), alpha=1.0)  # Metallic-like color

# Display table with coral color
show_object(table, color=Quantity_NOC_CORAL2, alpha=1.0)

# Display glass with transparency
show_object(glass, color=(0.9, 0.9, 1.0), alpha=0.6)  # Semi-transparent glass-like

print("\nAll objects added. Use show_all() to display them.")
print("Note: This is a simplified version. Original PBR features include:")
print("  - PBR materials with metallic/roughness parameters")
print("  - Multiple light sources (ambient, directional, spot)")
print("  - Different shading models (PBR, PBR_FACET, VERTEX)")
print("  - Interactive menu for switching shading models")

# For now, we'll just show everything
if __name__ == "__main__":
    show_all()