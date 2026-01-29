#!/usr/bin/env python

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, magenta_color, cyan_color

from OCP.gp import gp_QuaternionSLerp, gp_Quaternion, gp_Vec, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge


def as_pnt(a_gp_Vec):
    return gp_Pnt(a_gp_Vec.XYZ())


def rotate():
    origin = gp_Vec(0, 0, 0)
    origin_pt = as_pnt(origin)

    vX = gp_Vec(12, 0, 0)
    vY = gp_Vec(0, 12, 0)
    v45 = gp_Vec(1, 1, 1).Normalized() * 12
    q1 = gp_Quaternion(vX, vY)

    p1 = as_pnt(origin + vX)
    p2 = as_pnt(origin + vY)
    p3 = as_pnt(origin + (q1 * vY))
    p4 = as_pnt(origin + (q1 * v45))

    # RED edges (original vectors)
    e1 = BRepBuilderAPI_MakeEdge(origin_pt, p1).Edge()
    e2 = BRepBuilderAPI_MakeEdge(origin_pt, p2).Edge()
    e3 = BRepBuilderAPI_MakeEdge(origin_pt, as_pnt(v45)).Edge()
    
    # GREEN edges (transformed vectors)
    e4 = BRepBuilderAPI_MakeEdge(origin_pt, p3).Edge()
    e5 = BRepBuilderAPI_MakeEdge(origin_pt, p4).Edge()

    # Show original vectors in red
    show_object(e1, color=red_color())
    show_object(e2, color=red_color())
    show_object(e3, color=red_color())
    
    # Show transformed vectors in green
    show_object(e4, color=green_color())
    show_object(e5, color=green_color())


def frange(start, end=None, inc=None):
    """A range function, that does accept float increments..."""
    if end is None:
        end = start + 0.0
        start = 0.0

    if inc is None:
        inc = 1.0

    L = []
    while True:
        next_ = start + len(L) * inc
        if inc > 0 and next_ >= end:
            break
        elif inc < 0 and next_ <= end:
            break
        L.append(next_)

    return L


def interpolate():
    origin = gp_Vec()
    vX = gp_Vec(12, 0, 0)
    vY = gp_Vec(0, 12, 0)
    v45 = gp_Vec(1, 1, 1).Normalized() * 12

    q = gp_Quaternion()
    interp = gp_QuaternionSLerp(gp_Quaternion(vX, vX), gp_Quaternion(vX, vY))

    for i in frange(0, 1.0, 0.01):
        interp.Interpolate(i, q)
        # displace the edges a little from the origin
        v = gp_Vec(0, -24 * i, 0)
        q_v_ = q * v45
        p = gp_Pnt((q_v_ + v).XYZ())
        v__as_pnt = gp_Pnt((origin + v).XYZ())
        e = BRepBuilderAPI_MakeEdge(v__as_pnt, p).Edge()
        show_object(e, color=yellow_color())


if __name__ == "__main__":
    rotate()
    interpolate()
    show_all()