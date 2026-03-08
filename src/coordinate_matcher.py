from shapely.geometry import Point

def buffer_point(point, radius_m=1.0):
    return point.buffer(radius_m)
