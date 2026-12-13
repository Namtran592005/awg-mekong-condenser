"""
cadlib.py - Thư viện hình học 3D tối giản + xuất STL (ASCII).
Không cần thư viện ngoài - chỉ dùng math.

Hệ tọa độ: mm, z hướng lên, y là chiều dòng khí.
"""
import math


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _unit(p):
    L = math.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2) or 1.0
    return (p[0] / L, p[1] / L, p[2] / L)


class Mesh:
    """Lưới tam giác - ghép các hình khối nguyên thủy."""

    def __init__(self):
        self.tris = []

    # ---------------------------------------------------------------- cơ bản
    def tri(self, a, b, c):
        self.tris.append((tuple(a), tuple(b), tuple(c)))

    def quad(self, a, b, c, d):
        self.tri(a, b, c)
        self.tri(a, c, d)

    def box(self, x, y, z, dx, dy, dz):
        p = [(x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z),
             (x, y, z + dz), (x + dx, y, z + dz),
             (x + dx, y + dy, z + dz), (x, y + dy, z + dz)]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for f in faces:
            self.quad(p[f[0]], p[f[1]], p[f[2]], p[f[3]])

    def prism(self, bottom, top):
        """Lăng trụ: hai đáy đa giác lồi cùng số đỉnh."""
        n = len(bottom)
        for i in range(n):
            j = (i + 1) % n
            self.quad(bottom[i], bottom[j], top[j], top[i])
        for i in range(1, n - 1):
            self.tri(bottom[0], bottom[i], bottom[i + 1])
            self.tri(top[0], top[i + 1], top[i])

    # ------------------------------------------------------------- tròn xoay
    def _frame(self, p0, p1):
        d = _sub(p1, p0)
        L = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        u = (d[0] / L, d[1] / L, d[2] / L)
        ref = (0, 0, 1) if abs(u[2]) < 0.9 else (1, 0, 0)
        v = _unit(_cross(u, ref))
        w = _cross(u, v)
        return u, v, w, L

    def cylinder(self, p0, p1, r, n=20, caps=True):
        u, v, w, L = self._frame(p0, p1)
        ring0, ring1 = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            off = (v[0] * ca + w[0] * sa,
                   v[1] * ca + w[1] * sa,
                   v[2] * ca + w[2] * sa)
            ring0.append((p0[0] + r * off[0], p0[1] + r * off[1], p0[2] + r * off[2]))
            ring1.append((p1[0] + r * off[0], p1[1] + r * off[1], p1[2] + r * off[2]))
        for i in range(n):
            j = (i + 1) % n
            self.quad(ring0[i], ring0[j], ring1[j], ring1[i])
        if caps:
            c0, c1 = tuple(p0), tuple(p1)
            for i in range(n):
                j = (i + 1) % n
                self.tri(c0, ring0[j], ring0[i])
                self.tri(c1, ring1[i], ring1[j])

    def ring(self, p0, p1, ri, ro, n=40):
        """Ống rỗng (annulus) từ p0 tới p1."""
        u, v, w, L = self._frame(p0, p1)

        def pt(p, r, i):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            return (p[0] + r * (v[0] * ca + w[0] * sa),
                    p[1] + r * (v[1] * ca + w[1] * sa),
                    p[2] + r * (v[2] * ca + w[2] * sa))

        for i in range(n):
            j = (i + 1) % n
            self.quad(pt(p0, ro, i), pt(p0, ro, j), pt(p1, ro, j), pt(p1, ro, i))
            self.quad(pt(p1, ri, i), pt(p1, ri, j), pt(p0, ri, j), pt(p0, ri, i))
            self.quad(pt(p0, ri, j), pt(p0, ro, j), pt(p0, ro, i), pt(p0, ri, i))
            self.quad(pt(p1, ri, i), pt(p1, ro, i), pt(p1, ro, j), pt(p1, ri, j))

    # ------------------------------------------------------------------ xuất
    def bounds(self):
        xs = [v[0] for t in self.tris for v in t]
        ys = [v[1] for t in self.tris for v in t]
        zs = [v[2] for t in self.tris for v in t]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def save_stl(self, path, name="awg"):
        with open(path, "w", encoding="ascii") as f:
            f.write(f"solid {name}\n")
            for a, b, c in self.tris:
                nrm = _unit(_cross(_sub(b, a), _sub(c, a)))
                f.write(f" facet normal {nrm[0]:.6e} {nrm[1]:.6e} {nrm[2]:.6e}\n")
                f.write("  outer loop\n")
                for v in (a, b, c):
                    f.write(f"   vertex {v[0]:.6e} {v[1]:.6e} {v[2]:.6e}\n")
                f.write("  endloop\n endfacet\n")
            f.write(f"endsolid {name}\n")
