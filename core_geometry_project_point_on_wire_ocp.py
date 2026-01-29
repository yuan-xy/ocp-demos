#!/usr/bin/env python

import os

from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.BRepAdaptor import BRepAdaptor_CompCurve
from OCP.ShapeAnalysis import ShapeAnalysis_Curve
from OCP.TopoDS import TopoDS_Shape, TopoDS_Wire, TopoDS
from OCP.gp import gp_Pnt
from OCP.Approx import Approx_Curve3d
from OCP.GeomAbs import GeomAbs_C2
from OCP.GeomAPI import GeomAPI_ProjectPointOnCurve

# Read wire
wire_filename = os.path.join("..", "pythonocc-demos", "assets", "models", "wire.brep")
shp = TopoDS_Shape()
aBuilder = BRep_Builder()
BRepTools.Read_s(shp, wire_filename, aBuilder)
wire = TopoDS.Wire_s(shp)
if wire.IsNull():
    raise AssertionError("Wire is Null")

# discretize the wire and interpolate using a C2
wireAdaptor = BRepAdaptor_CompCurve(wire)
tol = 1e-7
max_segments = 200
max_degrees = 12
approx = Approx_Curve3d(wireAdaptor, tol, GeomAbs_C2, max_segments, max_degrees)
if approx.IsDone() and approx.HasResult():
    an_approximated_curve = approx.Curve()

# there are two ways to project a point on this curve,
# they both give the same restult

# 1st solution: using GeomAPI_ProjectPointOnCurve
point_to_project = gp_Pnt(1.0, 2.0, 3.0)
projection = GeomAPI_ProjectPointOnCurve(point_to_project, an_approximated_curve)
# get the results of the projection
projected_point = projection.NearestPoint()
# the number of possible results
nb_results = projection.NbPoints()
print("NbResults : %i" % nb_results)
print("Distance :", projection.LowerDistance())

# 2nd solution : using ShapeAnalysis_Curve().Project
tolerance = 1e-7
proj = gp_Pnt()
param = 0.0
distance = ShapeAnalysis_Curve().Project(
    an_approximated_curve, point_to_project, tolerance, proj, param
)
print("Project distance :", distance)
print("Projected point :", proj)
print("Parameter :", param)