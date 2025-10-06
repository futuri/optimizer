import math

def arc_length(x1, y1, x2, y2, cx, cy):
    v1x, v1y = x1 - cx, y1 - cy
    v2x, v2y = x2 - cx, y2 - cy
    
    dot = v1x * v2x + v1y * v2y
    len1 = math.hypot(v1x, v1y)
    len2 = math.hypot(v2x, v2y)
    angle = math.acos(dot / (len1 * len2))
    
    return len1 * angle  # radio * ángulo

# datos:
length = arc_length(600, 250, 300, 450, 300, 250)
print(length)