"""Ideal-arithmetic Gaussian moment encoding and joint sensitivity."""

import math

from opendp._lib import import_optional_dependency


def _quadratic_min(a, b):
    """Minimize a*t**2 + b*t on [-1, 1], with a nonnegative."""
    t = max(-1.0, min(1.0, -b / (2 * a))) if a else (-1.0 if b >= 0 else 1.0)
    return a * t * t + b * t


def _replacement_squared(weights):
    """Upper bound for two independently unit-L2-bounded blocks.

    Let u,v be old/new squared row norms and t their inner product.
    The sum and Gram terms are respectively s*(u+v-2t) and
    g*(u²+v²-2t²). A cross block contributes b*(u_x*u_y+v_x*v_y
    -2*t_x*t_y). Setting all squared norms to one increases this
    objective at fixed inner products. The result is a box quadratic
    in two inner products; the box relaxes scalar-block geometry.
    A minimum of the quadratic occurs on an edge or at a stationary
    point. Singular interior minima also occur on an edge.
    """
    sx, sy, gx, gy, b = (
        weights.get(name, 0.0)
        for name in (
            "feature_sum", "target_sum", "feature_gram", "target_gram", "cross_product"
        )
    )
    candidates = [
        gx + sx * t + _quadratic_min(gy, sy + b * t) for t in (-1.0, 1.0)
    ] + [
        gy + sy * t + _quadratic_min(gx, sx + b * t) for t in (-1.0, 1.0)
    ]
    determinant = 4 * gx * gy - b * b
    if determinant > 0:
        x = (b * sy - 2 * gy * sx) / determinant
        y = (b * sx - 2 * gx * sy) / determinant
        if abs(x) <= 1 and abs(y) <= 1:
            candidates.append(
                gx * x * x + gy * y * y + b * x * y + sx * x + sy * y
            )
    return 2 * (sx + sy + gx + gy + b - min(candidates))


def make_encoding(moments, private, shapes, units, size, encoding):
    from . import NPMoments

    np = import_optional_dependency("numpy")
    weights = dict.fromkeys(private, 1.0)
    pca = "feature_gram" in private and set(private) <= {
        "feature_gram", "feature_sum", "count"
    }
    if encoding is None and pca and "feature_sum" in private:
        d = shapes["feature_sum"][0]
        weights["feature_sum"] = 1 / max(1.0, math.sqrt(d / 4))
    elif encoding is not None:
        if not set(encoding) <= set(private):
            raise ValueError("Encoding weights must refer to nonpublic requested moments")
        weights.update({name: float(value) for name, value in encoding.items()})
    if not all(0 < value < math.inf for value in weights.values()):
        raise ValueError("Encoding weights must be positive and finite")

    sensitivity2 = (
        sum(weights.values()) if size is None else _replacement_squared(weights)
    )
    # Specialize the default single-Gram workload. Under replacement,
    # u²+v²+(u-v)² <= 2, so adding the squared trace change does not
    # weaken the box bound above. Under addition with a private count,
    # encode count as a deficit, with 5% slack for trace amplification.
    # For energy u in [0,1] and sum precision s, the new squared norm is
    # (K-s)*u² + s*u + K*(1-u)². It is convex with both endpoints K.
    trace_scale = 1.0
    deficit_scale = None
    if encoding is None and pca:
        d = shapes["feature_gram"][0]
        if size is not None:
            trace_scale = math.sqrt(1 + d)
        elif "count" in private:
            k0 = 1 + weights.get("feature_sum", 0.0)
            sensitivity2 = k0 / 0.95
            trace_scale = math.sqrt(1 + d * (sensitivity2 - k0))
            deficit_scale = math.sqrt(sensitivity2)

    # Each symmetric block is svec-isometric. The trace direction is
    # modified in-place on the diagonal; no dense encoding matrix.
    layout = {}
    offset = 0
    for name in private:
        shape = shapes[name]
        symmetric = name in ("feature_gram", "target_gram")
        upper = np.triu_indices(shape[0]) if symmetric else None
        n = len(upper[0]) if symmetric else math.prod(shape)
        layout[name] = (slice(offset, offset + n), shape, upper)
        offset += n

    def encode(m):
        result = np.empty(offset)
        for name, (sl, shape, upper) in layout.items():
            raw = getattr(m, name)[0]
            if upper is not None:
                values = raw[upper].copy()
                diag = upper[0] == upper[1]
                values[~diag] *= math.sqrt(2)
                if name == "feature_gram":
                    values[diag] += (trace_scale - 1) * values[diag].mean()
            elif name == "count" and deficit_scale is not None:
                result[sl] = deficit_scale * (raw - np.trace(m.feature_gram[0]))
                continue
            else:
                values = np.asarray(raw).reshape(-1)
            result[sl] = math.sqrt(weights[name]) * values
        return result.tolist()

    def decode(encoded):
        result = {}
        encoded = np.asarray(encoded, dtype=float)
        deficit = None
        for name, (sl, shape, upper) in layout.items():
            if name == "count" and deficit_scale is not None:
                deficit = encoded[sl][0] / deficit_scale
                continue
            values = encoded[sl].copy() / math.sqrt(weights[name])
            if upper is not None:
                diag = upper[0] == upper[1]
                if name == "feature_gram":
                    values[diag] += (1 / trace_scale - 1) * values[diag].mean()
                values[~diag] /= math.sqrt(2)
                raw = np.empty(shape)
                raw[upper] = values
                raw[(upper[1], upper[0])] = values
            else:
                raw = values.reshape(shape)
            result[name] = raw[None] * units[name]
        if "count" in moments and size is not None:
            result["count"] = np.array([size])
        elif deficit is not None:
            energy = np.trace(result["feature_gram"][0]) / units["feature_gram"]
            result["count"] = np.array([energy + deficit])
        return NPMoments(**result)

    return encode, decode, math.sqrt(sensitivity2)
