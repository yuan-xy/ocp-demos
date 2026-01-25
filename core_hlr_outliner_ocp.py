#!/usr/bin/env python3
"""HLR outliner demo ported to OCP architecture."""

from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

# Import our OCP display module
from final_ocp_display import show_object, show_all

# Read cylinder head model from brep file
cylinder_head = TopoDS_Shape()
builder = BRep_Builder()
BRepTools.Read_s(cylinder_head, "assets/models/cylinder_head.brep", builder)
print("Cylinder head model loaded")

# Create HLR algorithm and add shape
myAlgo = HLRBRep_Algo()
myAlgo.Add(cylinder_head)
myAlgo.Update()
print("HLR algorithm initialized")

# Extract outline from HLR results
aHLRToShape = HLRBRep_HLRToShape(myAlgo)
o = aHLRToShape.OutLineVCompound3d()
print("HLR outline extracted")

# Display original shape (semi-transparent) and outline
print("Displaying shapes...")
show_object(cylinder_head, color=(0.8, 0.8, 0.8), alpha=0.3)
show_object(o, color=(0.0, 0.0, 1.0), alpha=1.0)

# Show all objects
print("\nDisplaying all objects...")
show_all()