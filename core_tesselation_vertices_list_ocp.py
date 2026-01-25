#!/usr/bin/env python3
"""Tessellation vertices list demo ported to OCP architecture."""

from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.Poly import Poly_Triangulation, Poly_Triangle
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt, gp_Vec, gp_XYZ
from OCP.TopoDS import TopoDS

# Check if numpy is available
try:
    import numpy as np
    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

# Create the shape
box_s = BRepPrimAPI_MakeBox(10, 20, 30).Shape()

# Compute the tessellation using incremental mesh
mesh = BRepMesh_IncrementalMesh(box_s, 0.1)
mesh.Perform()

# Collect vertices and normals
vertices_list = []
normals_list = []

# Explore faces to get triangulations
explorer = TopExp_Explorer(box_s, TopAbs_FACE)
while explorer.More():
    shape = explorer.Current()
    
    # Convert shape to face
    face = TopoDS.Face_s(shape)
    
    # Get triangulation for the face
    location = TopLoc_Location()
    triangulation = BRep_Tool.Triangulation_s(face, location)
    
    if triangulation:
        num_triangles = triangulation.NbTriangles()
        
        # For each triangle, get vertices and compute face normal
        for i in range(1, num_triangles + 1):
            triangle = triangulation.Triangle(i)
            
            # Get vertex indices (1-based indexing in Poly_Triangle)
            n1, n2, n3 = triangle.Value(1), triangle.Value(2), triangle.Value(3)
            
            # Get vertex coordinates
            p1 = triangulation.Node(n1).Transformed(location.Transformation())
            p2 = triangulation.Node(n2).Transformed(location.Transformation())
            p3 = triangulation.Node(n3).Transformed(location.Transformation())
            
            # Add vertices to list
            vertices_list.extend([p1.X(), p1.Y(), p1.Z()])
            vertices_list.extend([p2.X(), p2.Y(), p2.Z()])
            vertices_list.extend([p3.X(), p3.Y(), p3.Z()])
            
            # Compute face normal (cross product)
            v1 = gp_Vec(p1, p2)
            v2 = gp_Vec(p1, p3)
            normal = v1.Crossed(v2)
            
            # Normalize if not zero
            if normal.Magnitude() > 1e-10:
                normal.Normalize()
            else:
                normal = gp_Vec(0, 0, 1)  # Default normal
            
            # Add normal for each vertex (same normal for all vertices of the triangle)
            for _ in range(3):
                normals_list.extend([normal.X(), normal.Y(), normal.Z()])
    
    explorer.Next()

# Convert to tuples
vertices_position = tuple(vertices_list)
normals = tuple(normals_list)

# Validation
number_of_triangles = len(vertices_position) // 9  # 3 vertices per triangle, 3 coordinates per vertex
number_of_vertices = len(vertices_position)

print(f"Number of triangles: {number_of_triangles}")
print(f"Number of vertices: {number_of_vertices}")

# Validate counts
if number_of_vertices % 3 != 0:
    raise AssertionError(f"wrong number of vertices returned by the teselator: {number_of_vertices}")
if number_of_triangles * 9 != number_of_vertices:
    raise AssertionError(f"wrong number of triangles returned by the teselator: triangles={number_of_triangles}, vertices={number_of_vertices}")

# Validate normals
number_of_normals = len(normals)
if not number_of_normals == number_of_vertices:
    raise AssertionError(f"wrong number of normals returned by the tessellator: normals={number_of_normals}, vertices={number_of_vertices}")

print("Tessellation successful!")

# If HAVE_NUMPY, reshape the tuple to ndarray
if HAVE_NUMPY:
    vertices = np.array(vertices_position).reshape(int(number_of_vertices / 3), 3)
    normals_array = np.array(normals).reshape(int(number_of_normals / 3), 3)
    print(f"\nReshaped vertices shape: {vertices.shape}")
    print(f"Reshaped normals shape: {normals_array.shape}")
    print(f"First 5 vertices:\n{vertices[:5]}")
    print(f"First 5 normals:\n{normals_array[:5]}")
else:
    print("\nNumPy is not available, using tuples only")

print("\nNote: This implementation uses:")
print("  - BRepMesh_IncrementalMesh for mesh generation")
print("  - BRep_Tool.Triangulation_s() to get triangulation for each face")
print("  - Poly_Triangulation to access vertices and triangles")
print("  - Manual face normal computation (cross product of triangle edges)")