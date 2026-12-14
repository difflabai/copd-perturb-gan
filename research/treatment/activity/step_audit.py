"""Check whether paired steps can be recovered from INTAR-Step Figure 3.

Line candidates come from edge votes. Fit opaque, softly rendered strokes
in the two interiors. No per-person records leave this script. All reported
medians are used only for validation or masking printed horizontal bars.
"""

from hashlib import sha256

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.special import expit

from trials import cli, save

# x-centers of paired column endpoints, left and right.
PANELS = [(1311.5, 2227), (4420, 5331)]


def votes(a, p, crop=105, threshold=128, thickness=14.2):
    x0, x1 = PANELS[p]
    x = np.arange(int(x0 + crop), int(x1 - crop))
    low = 1450 if p == 0 else 930
    b = a[:3440, x] < threshold
    b[:low, :] = False
    b[3376:3406, :] = False
    # Pixel-center edge. A positive edge is entering a black line from above.
    g = np.diff(b.astype("i1"), axis=0)
    yi, xj = np.where(g != 0)
    sense = g[yi, xj].astype(float)
    yy = yi + 0.5
    xx = (x[xj] - (x0 + x1) / 2) / (x1 - x0)
    mask = (yy < 3373) | (yy > 3409)
    yy = yy[mask]
    xx = xx[mask]
    sense = sense[mask]
    # Signed edge votes for the center of a line of a given slope.
    slopes = np.arange(-1250, 1251, 2.0)
    h = np.zeros((len(slopes), 3600))
    for i, s in enumerate(slopes):
        offset = yy - s * xx + sense * 0.5 * thickness * np.hypot(1, s / (x1 - x0))
        h[i] = np.bincount(np.rint(offset).astype(int).clip(0, 3599), minlength=3600)
    score = ndi.gaussian_filter(h, (0.9, 1.3))
    peaks = (ndi.maximum_filter(score, size=(11, 7)) == score) & (score > 14)
    i, j = np.where(peaks)
    sortedpeaks = np.argsort(-score[i, j])
    out = []
    for idx in sortedpeaks[:600]:
        slope = slopes[i[idx]]
        mid = j[idx]
        w = 0.5 * thickness * np.hypot(1, slope / (x1 - x0))
        err = yy - mid - slope * xx + sense * w
        good = abs(err) < 4
        if good.sum() < 30:
            continue
        form = np.column_stack((np.ones(good.sum()), xx[good], -sense[good]))
        fit = np.linalg.lstsq(form, yy[good], rcond=None)[0]
        if abs(fit[2] - w) > 4:
            fit = [mid, slope, w]
        m, s, half = fit
        pred = m + s * ((x - (x0 + x1) / 2) / (x1 - x0))
        if pred.min() < low or pred.max() > 3408:
            continue
        smooth = [
            np.mean(b[np.rint(pred + f * half).astype(int), np.arange(len(x))])
            for f in [-0.67, 0, 0.67]
        ]
        outside = [
            np.mean(b[np.rint(pred + f * half).astype(int), np.arange(len(x))])
            for f in [-1.55, 1.55]
        ]
        if np.mean(smooth) < 0.60:
            continue
        out.append([m, s, half, score[i[idx], j[idx]], *smooth, *outside])
    return np.array(out)


class Mark:
    def __init__(self, a, p, margin=86, step=8, width=7.25, blur=2.45):
        x0, x1 = PANELS[p]
        x = np.arange(round(x0) + margin, round(x1) - margin, step)
        self.x = (x - (x0 + x1) / 2) / (x1 - x0)
        self.width = width
        self.blur = blur
        self.stride = x1 - x0
        self.step = step
        z = a[:, x] / 255.0
        self.z = z.flatten()
        self.ink = 1 - self.z
        use = np.ones_like(z, bool)
        use[: (1450 if p == 0 else 950), :] = False
        use[3369:, :] = False
        # Ignore bold median bars printed at each side.
        for i, v in enumerate([(3689, 4024), (4216, 3769)][p]):
            b = round(3391 - v * 0.1808)
            use[b - 18 : b + 18, self.x * (-1 if i == 0 else 1) > 0.24] = False
        self.use = use.flatten()
        self.patch = 25
        self.n = len(self.z)

    def brush(self, b):
        b = np.asarray(b).reshape(-1, 2)
        c = b[:, 0, None] + b[:, 1, None] * self.x
        ys = np.rint(c).astype(int)[:, :, None] + np.arange(-self.patch, self.patch + 1)
        ids = ys * len(self.x) + np.arange(len(self.x))[None, :, None]
        diff = ys - c[:, :, None]
        # approximate profile of a softly resampled stroke
        hw = self.width * np.hypot(1, b[:, 1] / self.stride)
        f = expit((hw[:, None, None] - np.abs(diff)) / self.blur)
        return ids, f, diff

    def forward(self, b):
        ids, f, _diff = self.brush(b)
        uid = ids.ravel()
        logprod = np.bincount(uid, np.log1p(-f).ravel(), minlength=self.n)
        return np.exp(logprod)

    def objective(self, b):
        ids, f, diff = self.brush(b)
        ix = ids.ravel()
        uid = slice(None)
        bg = np.exp(np.bincount(ix, np.log1p(-f).ravel(), minlength=self.n))
        residual = (self.z[uid] - bg) * self.use[uid]
        val = np.dot(residual, residual) - np.dot(
            self.ink[uid] * self.use[uid], self.ink[uid]
        )
        g = (2 * residual * bg)[ix].reshape(ids.shape) * f / self.blur
        slope = b[1::2]
        dh = self.width * slope / self.stride**2 / np.hypot(1, slope / self.stride)
        gm = (g * np.sign(diff)).sum(2)
        deriv = np.column_stack([gm.sum(1), gm @ self.x + g.sum((1, 2)) * dh])
        return val, deriv.ravel()

    def select(self, guesses, maximum):
        ids, f, _ = self.brush(guesses[:, :2])
        bg = np.ones(self.n)
        path = []
        remain = np.ones(len(ids), bool)
        for i in range(maximum):
            sub = bg[ids] * f
            gain = np.sum(
                self.use[ids] * sub * (2 * (bg[ids] - self.z[ids]) - sub), axis=(1, 2)
            )
            gain[~remain] = -np.inf
            j = gain.argmax()
            remain[j] = False
            path.append((j, gain[j] / len(self.x)))
            bg[ids[j]] *= 1 - f[j]
        return path

    def optimize(self, g, maxiter=250):
        start = g[:, [0, 1]].copy()
        start[:, 1] /= 4

        def calc(b):
            x = b.copy()
            x[1::2] *= 4
            cost, grad = self.objective(x)
            grad[1::2] *= 4
            return cost, grad

        res = minimize(
            calc,
            start.ravel(),
            jac=True,
            method="L-BFGS-B",
            options={"ftol": 1e-11, "maxiter": maxiter},
        )
        b = res.x.reshape(-1, 2)
        b[:, 1] *= 4
        return b

    def unique(self, b):
        bg = self.forward(b)
        ids, f, _ = self.brush(b)
        temp = bg[ids] / (1 - f)
        dif = self.use[ids] * ((temp - self.z[ids]) ** 2 - (bg[ids] - self.z[ids]) ** 2)
        return dif.sum(axis=(1, 2)) / len(self.x)


def cal(b):
    return (3391 - b[:, 0, None] - b[:, 1, None] * np.array([-0.5, 0.5])) / 0.1808


def residual_vote(m, s, smin=-1100, smax=980):
    # Objective from adding candidate strokes to the fitted image at each y.
    bg = m.forward(s)
    a = (2 * (bg - m.z) * bg * m.use).reshape(-1, len(m.x))
    b = (bg * bg * m.use).reshape(a.shape)
    kernel = expit((m.width - np.abs(np.arange(-25, 26))) / m.blur)
    alpha = ndi.convolve1d(a, kernel, axis=0) - ndi.convolve1d(b, kernel**2, axis=0)
    # Ignore the zone already masked out at the edges
    alpha[:1010] = -2
    alpha[3403:] = -3
    # Keep top peaks for additional fit. Use integer interpolation.
    slopes = np.arange(smin, smax + 1, 4)
    middle = np.arange(1150, 3376, 2)
    iq = np.arange(len(m.x))
    contrib = []
    for sl in slopes:
        y = middle[:, None] + np.rint(sl * m.x).astype(int)[None, :]
        gain = alpha[y.clip(0, len(alpha) - 1), iq].mean(1)
        contrib.append(gain)
    values = np.array(contrib)
    ii, jj = np.where(values == ndi.maximum_filter(values, (9, 7)))
    order = np.argsort(-values[ii, jj])[:50]
    return np.column_stack(
        (middle[jj[order]], slopes[ii[order]], values[ii[order], jj[order]])
    )


SHA = "d73acc7a4f784baaf8fe7c6d7606eddf3aed611b22aeac202753e32dbcfa040a"
REFERENCE = [(3689, 4024, 350.3), (4216, 3769, -402.1)]


def check(m, p, fit, variant, method):
    before, after = cal(fit).T
    values = np.array([np.median(before), np.median(after), np.median(after - before)])
    delta = values - REFERENCE[p]
    return {
        "arm": ["target", "encouragement"][p],
        "variant": variant,
        "fit": method,
        "lines": len(fit),
        "positive_lines": sum(m.unique(fit) > 0),
        "pre_error": round(delta[0], 1),
        "post_error": round(delta[1], 1),
        "change_error": round(delta[2], 1),
        "all_within_50": bool((np.abs(delta) <= 50).all()),
    }


def run(a):
    rows = []
    for p, n in enumerate([38, 35]):
        peaks = votes(a, p)
        for name, w in [("nominal", 7.25), ("narrow", 6.5), ("wide", 8.0)]:
            m = Mark(a, p, width=w)
            chosen = [j for j, _ in m.select(peaks, n)]
            b = m.optimize(peaks[chosen])
            rows.append(check(m, p, b, name, "fixed_n"))
            # Drop the weakest line, search the residual and refit. The objective
            # is an image match, never agreement with external statistics.
            r = m.optimize(np.delete(b, m.unique(b).argmin(), axis=0))
            rows.append(check(m, p, r, name, "one_less"))
            add = residual_vote(m, r)
            z = m.optimize(np.vstack([r, add[0, :2]]))
            rows.append(check(m, p, z, name, "residual_refit"))
    return rows


if __name__ == "__main__":
    args = cli(__doc__)
    file = args.folder / "steps-000.jpg"
    if sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check extraction with pdfimages -j")
    save("step_check", run(np.asarray(Image.open(file).convert("L"))), args.write)
