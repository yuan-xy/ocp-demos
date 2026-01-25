#!/usr/bin/env python3
"""Parallel slicer demo ported to OCP architecture."""

import time
import sys
import multiprocessing

from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.gp import gp_Pln, gp_Dir, gp_Pnt, gp_Pnt2d
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace

# For bounding box calculation
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Vec, gp_Trsf

# Import our OCP display module
from final_ocp_display import show_object, show_all, get_display


def drange(start, stop, step):
    """mimic numpy arange method for float lists"""
    float_list = []
    r = start
    while r < stop - step:
        float_list.append(r)
        r += step
    return float_list


def get_brep():
    """Read cylinder head model from brep file."""
    cylinder_head = TopoDS_Shape()
    builder = BRep_Builder()
    # Use relative path from todo directory
    BRepTools.Read_s(cylinder_head, "assets/models/cylinder_head.brep", builder)
    return cylinder_head


def get_aligned_boundingbox(shape):
    """
    Calculate axis-aligned bounding box for shape.
    
    Returns:
        center: gp_Pnt - center of bounding box
        dimensions: [dx, dy, dz] - dimensions of bounding box
        box_shape: TopoDS_Shape - box shape representation
    """
    # Create bounding box
    bbox = Bnd_Box()
    BRepBndLib.Add_s(shape, bbox)
    
    # Get min and max corners
    xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()
    
    # Calculate center
    center = gp_Pnt(
        (xmin + xmax) / 2.0,
        (ymin + ymax) / 2.0,
        (zmin + zmax) / 2.0
    )
    
    # Calculate dimensions
    dx = xmax - xmin
    dy = ymax - ymin
    dz = zmax - zmin
    
    # Create box shape for visualization
    box = BRepPrimAPI_MakeBox(
        gp_Pnt(xmin, ymin, zmin),
        gp_Pnt(xmax, ymax, zmax)
    ).Shape()
    
    return center, [dx, dy, dz], box


def vectorized_slicer(li):
    """Slice shape at multiple z positions."""
    z_values, shape = li
    _slices = []
    for z in z_values:
        # Create horizontal plane at z
        plane = gp_Pln(gp_Pnt(0.0, 0.0, z), gp_Dir(0.0, 0.0, 1.0))
        face = BRepBuilderAPI_MakeFace(plane).Shape()
        
        # Compute intersection
        section = BRepAlgoAPI_Section(shape, face)
        section.Build()
        
        if section.IsDone():
            _slices.append(section.Shape())
    
    return _slices


def run(n_procs, compare_by_number_of_processors=False):
    """Main function to run parallel slicing."""
    shape = get_brep()
    center, [dx, dy, dz], box_shp = get_aligned_boundingbox(shape)
    z_min = center.Z() - dz / 2
    z_max = center.Z() + dz / 2
    
    init_time = time.time()  # for total time computation
    
    def get_z_coords_for_n_procs(n_slices, n_procs):
        """Generate z coordinates divided among processors."""
        z_slices = drange(z_min, z_max, dz / n_slices)
        
        slices = []
        n = len(z_slices) // n_procs
        print("number of slices:", len(z_slices))
        
        _str_slices = []
        for i in range(1, n_procs + 1):
            if i == 1:
                slices.append(z_slices[: i * n])
                _str_slices.append(":" + str(i * n) + " ")
            elif i == n_procs:
                # does a little extra work if the number of slices
                # isn't divisible by n_procs
                slices.append(z_slices[(i - 1) * n :])
                _str_slices.append(str((i - 1) * n) + ": ")
                print("last slice", len(z_slices[(i - 1) * n :]))
            else:
                slices.append(z_slices[(i - 1) * n : i * n])
                _str_slices.append(" %s:%s " % ((i - 1) * n, i * n))
        print(
            "the z-index array is sliced over %s processors like this: \n %s"
            % (n_procs, _str_slices)
        )
        return slices
    
    def arguments(n_slices, n_procs):
        """Prepare arguments for parallel processing."""
        _tmp = []
        slices = get_z_coords_for_n_procs(n_slices, n_procs)
        for i in slices:
            _tmp.append([i, shape])
        return _tmp
    
    n_slice = 10  # Reduced for faster testing
    
    if not compare_by_number_of_processors:
        _results = []
        if n_procs > 1:
            P = multiprocessing.Pool(n_procs)
            _results = P.map(vectorized_slicer, arguments(n_slice, n_procs))
            P.close()
            P.join()
        else:
            # Single process
            _results = vectorized_slicer([drange(z_min, z_max, dz / n_slice), shape])
            _results = [_results]  # Wrap to match multi-process format
    
    else:
        # run a few tests from 1 to 9 processors
        for i in range(1, 9):
            tA = time.time()
            _results = []
            if i == 1:
                _results = vectorized_slicer(
                    [drange(z_min, z_max, dz / n_slice), shape]
                )
                _results = [_results]
            else:
                P = multiprocessing.Pool(n_procs)
                _results = P.map(vectorized_slicer, arguments(n_slice, i))
                P.close()
                P.join()
            print("slicing took %s seconds for %s processors" % (time.time() - tA, i))
        sys.exit()
    
    print("\n\n\n done slicing on %i cores \n\n\n" % n_procs)
    
    # Display result using our OCP display module
    print("Displaying original shape...")
    show_object(shape, color=(0.8, 0.8, 0.8), alpha=0.8)
    
    # Display slices with different colors
    colors = [
        (1.0, 0.0, 0.0),  # red
        (0.0, 1.0, 0.0),  # green
        (0.0, 0.0, 1.0),  # blue
        (1.0, 1.0, 0.0),  # yellow
        (1.0, 0.0, 1.0),  # magenta
        (0.0, 1.0, 1.0),  # cyan
    ]
    
    slice_count = 0
    for n, result_shp in enumerate(_results):
        print(f"Displaying results from process {n}...")
        for slice_shp in result_shp:
            if slice_shp:
                color_idx = slice_count % len(colors)
                show_object(slice_shp, color=colors[color_idx], alpha=0.9)
                slice_count += 1
    
    # Also display bounding box
    show_object(box_shp, color=(0.5, 0.5, 0.5), alpha=0.3)
    
    total_time = time.time() - init_time
    print("%s necessary to perform slice with %s processor(s)." % (total_time, n_procs))
    
    # Show all objects
    print("\nDisplaying all objects...")
    show_all()


if __name__ == "__main__":
    # use compare_by_number_of_processors=True to see speed up
    # per number of processor added
    # For testing, use single core
    nprocs = 1
    print(f"Testing with {nprocs} CPU core")
    
    run(nprocs, compare_by_number_of_processors=False)