"""OCP version of core_geometry_curvature.py
Demonstrates surface curvature analysis using OCP."""

import numpy as np
from OCP.gp import gp_Pnt
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepPrimAPI import BRepPrimAPI_MakeTorus
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS

from final_ocp_display import show_object, show_all, rgb_color

def calculate_mean_curvature_at_point(face, u, v):
    surf_adaptor = BRepAdaptor_Surface(face)
    props = BRepLProp_SLProps(surf_adaptor, 2, 1e-6)
    props.SetParameters(u, v)
    if props.IsCurvatureDefined():
        return props.MeanCurvature()
    return 0.0

def curvature_to_color(curvature, min_curv, max_curv):
    if max_curv == min_curv:
        normalized = 0.5
    else:
        normalized = (curvature - min_curv) / (max_curv - min_curv)
        normalized = max(0.0, min(1.0, normalized))
    
    if normalized <= 0.25:
        t = normalized / 0.25
        r, g, b = 0.0, t, 1.0
    elif normalized <= 0.5:
        t = (normalized - 0.25) / 0.25
        r, g, b = 0.0, 1.0, 1.0 - t
    elif normalized <= 0.75:
        t = (normalized - 0.5) / 0.25
        r, g, b = t, 1.0, 0.0
    else:
        t = (normalized - 0.75) / 0.25
        r, g, b = 1.0, 1.0 - t, 0.0
    
    return Quantity_Color(r, g, b, Quantity_TOC_RGB)

def analyze_curvature_grid(face, grid_size=20):
    umin, umax, vmin, vmax = BRepTools.UVBounds_s(face)
    
    points = []
    curvatures = []
    
    u_vals = np.linspace(umin, umax, grid_size)
    v_vals = np.linspace(vmin, vmax, grid_size)
    
    for u in u_vals:
        for v in v_vals:
            curvature = calculate_mean_curvature_at_point(face, u, v)
            points.append((u, v))
            curvatures.append(curvature)
    
    if curvatures:
        min_curv = min(curvatures)
        max_curv = max(curvatures)
    else:
        min_curv = max_curv = 0.0
    
    return points, curvatures, min_curv, max_curv

def visualize_curvature_at_points(shape):
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    
    while explorer.More():
        face_shape = explorer.Current()
        face = TopoDS.Face_s(face_shape)
        
        points, curvatures, min_curv, max_curv = analyze_curvature_grid(face, 15)
        
        print(f"Face analyzed:")
        print(f"  Min curvature: {min_curv:.6f}")
        print(f"  Max curvature: {max_curv:.6f}")
        print(f"  Number of points: {len(points)}")
        
        surface_adaptor = BRepAdaptor_Surface(face)
        props = BRepLProp_SLProps(surface_adaptor, 1, 1e-6)
        
        for (u, v), curvature in zip(points, curvatures):
            props.SetParameters(u, v)
            if props.IsNormalDefined():
                point_3d = props.Value()
                color = curvature_to_color(curvature, min_curv, max_curv)
                
                vertex = BRepBuilderAPI_MakeVertex(point_3d).Vertex()
                show_object(vertex, options={'color': color})
        
        explorer.Next()

def calculate_curvature_at_specific_point(shape, u_param=0.5, v_param=0.5):
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    
    if explorer.More():
        face_shape = explorer.Current()
        face = TopoDS.Face_s(face_shape)
        
        umin, umax, vmin, vmax = BRepTools.UVBounds_s(face)
        
        u = umin + u_param * (umax - umin)
        v = vmin + v_param * (vmax - vmin)
        
        mean_curvature = calculate_mean_curvature_at_point(face, u, v)
        
        surf_adaptor = BRepAdaptor_Surface(face)
        props = BRepLProp_SLProps(surf_adaptor, 2, 1e-6)
        props.SetParameters(u, v)
        
        if props.IsNormalDefined():
            point_3d = props.Value()
            normal = props.Normal()
            
            print(f"\nAnalysis at point (u={u:.3f}, v={v:.3f}):")
            print(f"  3D position: ({point_3d.X():.3f}, {point_3d.Y():.3f}, {point_3d.Z():.3f})")
            print(f"  Mean curvature: {mean_curvature:.6f}")
            print(f"  Normal: ({normal.X():.3f}, {normal.Y():.3f}, {normal.Z():.3f})")
            
            if props.IsCurvatureDefined():
                gaussian_curv = props.GaussianCurvature()
                min_curv = props.MinCurvature()
                max_curv = props.MaxCurvature()
                
                print(f"  Gaussian curvature: {gaussian_curv:.6f}")
                print(f"  Minimum curvature: {min_curv:.6f}")
                print(f"  Maximum curvature: {max_curv:.6f}")
            
            marker = BRepBuilderAPI_MakeVertex(point_3d).Vertex()
            show_object(marker, options={'color': (1, 0, 1)})
            
            return mean_curvature, point_3d
    
    return None, None

torus = BRepPrimAPI_MakeTorus(80, 15).Shape()
show_object(torus)
calculate_curvature_at_specific_point(torus, 0.3, 0.7)
visualize_curvature_at_points(torus)

show_all()