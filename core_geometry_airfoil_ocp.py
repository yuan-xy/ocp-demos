"""OCP version of core_geometry_airfoil.py
Demonstrates airfoil creation from UIUC database data using OCP."""

import ssl
import urllib.request as urllib2

from OCP.gp import gp_Pnt, gp_Vec, gp_Pnt2d, gp_Pln, gp_Dir
from OCP.TColgp import TColgp_Array1OfPnt2d
from OCP.Geom2dAPI import Geom2dAPI_PointsToBSpline
from OCP.GeomAPI import GeomAPI
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism

from final_ocp_display import show_object, show_all

def point2d_list_to_TColgp_Array1OfPnt2d(li):
    pts = TColgp_Array1OfPnt2d(0, len(li) - 1)
    for n, i in enumerate(li):
        pts.SetValue(n, i)
    return pts


class UiucAirfoil:
    def __init__(self, chord, span, profile):
        self.chord = chord
        self.span = span
        self.profile = profile
        self.shape = self.make_shape()

    def make_shape(self):
        foil_dat_url = "http://m-selig.ae.illinois.edu/ads/coord_seligFmt/%s.dat" % self.profile
        ssl._create_default_https_context = ssl._create_unverified_context
        print("Connecting to UIUC airfoil database")
        print(foil_dat_url)
        f = urllib2.urlopen(foil_dat_url)
        print("Building airfoil geometry")
        
        plan = gp_Pln(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(0.0, 0.0, 1.0))
        section_pts_2d = []

        for line in f.readlines()[1:]:
            data = line.split()
            if len(data) == 2:
                section_pts_2d.append(
                    gp_Pnt2d(float(data[0]) * self.chord, float(data[1]) * self.chord)
                )

        spline_2d = Geom2dAPI_PointsToBSpline(
            point2d_list_to_TColgp_Array1OfPnt2d(section_pts_2d),
            len(section_pts_2d) - 1,
            len(section_pts_2d),
        )
        spline = GeomAPI.To3d_s(spline_2d.Curve(), plan)

        edge1 = BRepBuilderAPI_MakeEdge(spline).Edge()
        
        try:
            edge2 = BRepBuilderAPI_MakeEdge(
                gp_Pnt(section_pts_2d[0].X(), section_pts_2d[0].Y(), 0.0),
                gp_Pnt(section_pts_2d[-1].X(), section_pts_2d[-1].Y(), 0.0)
            ).Edge()
            wire = BRepBuilderAPI_MakeWire(edge1, edge2).Wire()
            face = BRepBuilderAPI_MakeFace(wire)
        except (AssertionError, RuntimeError):
            wire = BRepBuilderAPI_MakeWire(edge1).Wire()
            face = BRepBuilderAPI_MakeFace(wire)

        return BRepPrimAPI_MakePrism(
            face.Face(), gp_Vec(gp_Pnt(0.0, 0.0, 0.0), gp_Pnt(0.0, 0.0, self.span))
        ).Shape()


airfoil = UiucAirfoil(50.0, 200.0, "b737a")
show_object(airfoil.shape)
show_all()