"""Panel dimensions in inches. Keys retain the original plotting order.
See the generated panel_map.csv for the S23 manuscript figure numbers.
"""
LEFT, W, TOP = 0.66, 12.01, 1.85
HEAD = 0.44
GB = 6.20
CAP_Y, CAP_H = 6.30, 0.62


def box(x, y, w, h):
    return {"x": round(x, 3), "y": round(y, 3), "w": round(w, 3), "h": round(h, 3)}


def g(x, w, y0=TOP, y1=GB):
    return box(x, y0 + HEAD, w, y1 - y0 - HEAD)


P = {
    "f2a": g(LEFT, 4.95), "f2b": g(LEFT + 4.95 + 0.4, 3.45), "f2c": g(LEFT + 4.95 + 0.4 + 3.45 + 0.4, 2.81),
    "f3a": g(LEFT, 5.55), "f3b": g(LEFT + 5.55 + 0.45, 6.01),
    "f4a": g(LEFT, 7.4, TOP, 3.95), "f4b": g(LEFT, 7.4, 4.05, GB), "f4c": g(LEFT + 7.4 + 0.45, 4.16),
    "f5a": g(LEFT, 7.25), "f5b": g(LEFT + 7.25 + 0.45, 4.31, TOP, 4.20),
    "f6a": g(LEFT, 6.05), "f6b": g(LEFT + 6.05 + 0.4, 5.56),
    "f7a": g(LEFT, 6.2, TOP, 4.30), "f7b": g(LEFT + 6.2 + 0.45, 5.36),
    "f8a": g(LEFT, 5.2), "f8b": g(LEFT + 5.2 + 0.45, 6.36),
    "f9b": g(LEFT + 5.4 + 0.45, 6.16, TOP, 4.25), "f9c": g(LEFT + 5.4 + 0.45, 6.16, 4.35, GB),
    "f10b": g(LEFT, 6.75, 3.60, GB), "f10c": g(LEFT + 6.75 + 0.45, 4.81, 3.60, GB),
    "f11a": g(LEFT, 7.0), "f11b": g(LEFT + 7.0 + 0.45, 4.56),
}


def size(key):
    return P[key]["w"], P[key]["h"]
