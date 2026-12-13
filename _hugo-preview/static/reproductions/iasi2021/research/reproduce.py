"""Reconstruct analytical and archived-data panels for Iasi et al. (2021)."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import gamma

MEAN = 1500
SEED = 2102021
DURATIONS = [1, 20, 40, 60, 80, 100, 400, 1000, 1500, 2000, 2500]
SIZES = [100, 1000, 10000, 100000]
CURVE_DURATIONS = [1, 100, 200, 400, 800, 1000, 1500, 2000, 2500]


def decay(distance, mean, duration):
    if duration == 0:
        return np.exp(-mean * distance)
    k = (4 * mean / duration) ** 2
    return np.exp(-k * np.log1p(mean * distance / k))


def tidy(path, header, rows):
    with path.open("w") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def render(fig, path, number, note):
    fig.text(.5, .012, note, ha="center", fontsize=8)
    fig.tight_layout(rect=(0, .032, 1, 1))
    for ext in ["png", "pdf"]:
        fig.savefig(path / f"{number}.{ext}", dpi=160)
    plt.close(fig)


def figure_one(out):
    fig, ax = plt.subplots(2, 2, figsize=(10, 7))
    ax[0, 0].plot([0, 2550, 4800], [0, 1, 1], color="0.3")
    ax[0, 0].plot([0, 2550], [2, 1], color="0.3")
    ax[0, 0].plot([0, 4800], [3, 1], color="0.3")
    for x in np.linspace(850, 2100, 9):
        donor = 3 - 2*x/4800
        recipient = 2 - x/2550
        ax[0, 0].annotate("", xy=(x, recipient), xytext=(x, donor),
                          arrowprops={"arrowstyle": "->", "color": "#267e83"})
    ax[0, 0].set(xlim=(4900, 0), ylim=(-.3, 3.3), yticks=[0, 2, 3],
                 yticklabels=["African", "Non-African", "Neandertal"],
                 xlabel="Illustrative time before sampling", title="A · Introgression schematic")
    for y, endpoints in enumerate([[(.15, .72)], [(.15, .34), (.39, .57), (.68, .82)]]):
        ax[0, 1].hlines(y, 0, 1, color=".8", lw=6)
        for left, right in endpoints:
            ax[0, 1].hlines(y, left, right, color="#267e83", lw=8)
            ax[0, 1].scatter(np.linspace(left + .02, right - .02, 3), [y] * 3,
                             color="#133941", s=14, zorder=3)
    ax[0, 1].set(ylim=(-.45, 1.45), yticks=[0, 1], yticklabels=["Recent", "Older"],
                 xticks=[], title="B · Tracts and linked variants")
    times = np.arange(1,3101)
    distances = np.linspace(0, .005, 201)
    rows = []
    for d, color in zip(CURVE_DURATIONS, plt.cm.viridis(np.linspace(.03, .86, 9))):
        k = (4 * MEAN / d) ** 2
        density = gamma.pdf(times, k, scale=MEAN/k)
        # The draft R code thresholds discrete densities and rescales to 3%.
        density[density < 1e-6] = 0
        density *= .03 / density.sum()
        ax[1, 0].plot(times, density, color=color)
        outside = (times < MEAN - d / 2) | (times > MEAN + d / 2)
        ax[1, 0].fill_between(times, np.where(outside, density, 0), color=color, alpha=.16)
        curve = decay(distances, MEAN, d)
        # The archived plot uses k+1, the tract-survival exponent.
        draft = curve / (1+MEAN*distances/k)
        ax[1, 1].plot(distances * 100, np.log(.0004 * draft), color=color, label=str(d))
        if d == 2500:
            ax[1, 1].plot(distances * 100, np.log(.0004 * curve), color=color, linestyle="--")
        rows.extend(zip([d] * len(curve), distances, curve, draft))
    ax[1, 0].axvline(2550, linestyle=":", color=".4")
    ax[1, 0].set(xlim=(0, 3050), ylim=(0, .0001), xlabel="Generations before sampling",
                 ylabel="Migration per generation", title="C · Gamma migration profile")
    ax[1, 1].set(xlim=(0,.5), ylim=(-14,-8), xlabel="Distance (cM)", ylabel="ln weighted LD",
                 title="D · Archived plot and equation 20")
    ax[1, 1].legend(title="Duration (gen.)", ncol=3, fontsize=7)
    tidy(out / "1.csv", ["duration", "distance_morgan", "normalized_ald", "normalized_archived_curve"], rows)
    render(fig, out, "1", "A–B redrawn. D uses the archived kernel. Dashed yellow gives Eq. 20 at 2,500 generations.")


def lrt(lengths):
    # y has mean one, improving conditioning and giving the null rate exactly one.
    y = lengths / lengths.mean()
    if np.mean(y*y) <= 2:
        return 0.0

    def neg_ll(par):
        u, q = par
        w = u * y
        z = w * q
        log = np.log1p(z)
        ratio = log / z
        delta = np.empty_like(z)
        small = z < .001
        s = z[small]
        delta[small] = .5 + s * (-2/3 + s * (.75 - .8*s))
        delta[~small] = (log[~small] - z[~small]/(1+z[~small])) / z[~small]**2
        cost = -np.log(u) - np.log1p(q) + np.mean(w*ratio + 2*log)
        du = -1/u + (1+2*q)*np.mean(y/(1+z))
        dq = -1/(1+q) + np.mean(2*w/(1+z) - w*w*delta)
        return cost, np.array([du, dq])

    fit = minimize(neg_ll, [1, .02], method="L-BFGS-B", jac=True,
                   bounds=[(.001, 50), (1e-9, 1)], options={"ftol": 5e-14, "gtol": 5e-9})
    if not fit.success and np.linalg.norm(fit.jac) > 1e-4:
        retry = minimize(lambda p: neg_ll(p)[0], fit.x, method="Powell",
                         bounds=[(.001, 50), (1e-9, 1)], options={"xtol": 1e-9, "ftol": 1e-12})
        if not retry.success:
            raise RuntimeError(retry.message)
        fit = min((fit, retry), key=lambda result: result.fun)
    return max(0.0, 2 * len(y) * (1 - fit.fun))


def figure_two(out, reps, max_segments):
    rng = np.random.default_rng(SEED)
    sizes = [n for n in SIZES if n <= max_segments]
    fig, axes = plt.subplots(len(sizes), 1, figsize=(10, 2.2*len(sizes) + .6),
                             sharex=True, squeeze=False)
    rows, metrics = [], {}
    cutoffs = dict(zip(SIZES, [2.03136, 2.44156, 2.61434, 2.70554]))
    for n, ax in zip(sizes, axes[:, 0]):
        cube = np.empty((2, len(DURATIONS), reps))
        for j, duration in enumerate(DURATIONS):
            k = (4 * MEAN / duration) ** 2
            shift = MEAN - duration / 2 - 50
            for rep in range(reps):
                rates = rng.gamma(k+1, MEAN/k, n)
                bad = rates <= shift
                # The authors' revision script uses shape k for replacement draws.
                while bad.any():
                    rates[bad] = rng.gamma(k, MEAN/k, bad.sum())
                    bad = rates <= shift
                for mode, rate in enumerate([rates, rates-shift]):
                    cube[mode, j, rep] = lrt(rng.exponential(1/rate))
                    rows.append([n, duration, rep+1, mode, cube[mode, j, rep]])
        for mode, color in enumerate(["#65388c", "#2a9283"]):
            positions = np.arange(len(DURATIONS)) + (mode-.5)*.38
            ax.boxplot(np.minimum(cube[mode], 10).T, positions=positions, widths=.33,
                       showfliers=False, patch_artist=True, manage_ticks=False,
                       boxprops={"facecolor": color, "alpha": .62},
                       medianprops={"color": "black"})
            ax.plot([], [], lw=6, color=color, label=["Present-day", "50 generations after end"][mode])
            if n == 10000:
                metrics[["present", "recent"][mode]] = {
                    str(d): float(np.mean(cube[mode, j] > cutoffs[n]))
                    for j, d in enumerate(DURATIONS)
                }
        ax.axhline(cutoffs[n], linestyle=":", color=".45")
        ax.set(ylim=(-.25, 10.5), ylabel=f"2Δ log L\n{n:,} tracts")
        print(f"Completed {n:,} tracts × {reps} replicates per duration", flush=True)
    axes[0, 0].legend(ncol=2, loc="upper left", fontsize=8)
    axes[-1, 0].set(xticks=range(len(DURATIONS)), xticklabels=DURATIONS, xlabel="Duration (generations)")
    tidy(out / "2.csv", ["segments", "duration", "replicate", "recent_sample", "twice_log_likelihood_ratio"], rows)
    (out / "2-checks.json").write_text(json.dumps({"replicates": reps, "seed": SEED, "paper_cutoffs": cutoffs,
                                                  "exceedance_at_10000": metrics}, indent=2))
    render(fig, out, "2", f"Independent rerun. {reps} replicates per configuration. Published cutoffs shown dotted.")


def figure_five(out):
    # Supplemental Table S3 supplies rounded coefficients for the actual CEU fits.
    rows = [(0,1682,.019,.000182,2.53e-5),(1,1682,.019,.000182,2.53e-5),
            (100,1683,.019,.000182,2.53e-5),(200,1685,.019,.000182,2.53e-5),
            (400,1691,.019,.000180,2.53e-5),(800,1717,.019,.000174,2.51e-5),
            (1000,1736,.020,.000170,2.50e-5),(1500,1800,.020,.000155,2.47e-5),
            (2000,1882,.021,.000138,2.44e-5),(2500,1978,.022,.000118,2.42e-5)]
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.4))
    x = np.linspace(.0005, .005, 350)
    plotted = []
    for (d, t, a, c, rss), color in zip(rows, plt.cm.viridis(np.linspace(.05, .9, len(rows)))):
        signal = a * decay(x, t, d)
        label = "Simple" if d == 0 else str(d)
        ax[0].plot(x, signal+c, color=color, label=label)
        ax[1].plot(x, np.log10(signal), color=color)
        plotted.extend(zip([d]*len(x), x, signal+c, signal))
    ax[0].set(xlabel="Distance (M)", ylabel="Weighted LD", title="A · Natural scale")
    ax[1].set(xlabel="Distance (M)", ylabel="log₁₀ fitted signal", title="B · Log scale, background omitted")
    ax[0].legend(title="Duration (gen.)", ncol=2, fontsize=7)
    tidy(out / "5.csv", ["duration", "distance_morgan", "predicted_ald", "predicted_signal"], plotted)
    tidy(out / "5-parameters.csv", ["duration", "mean", "amplitude", "background", "rss_published"], rows)
    render(fig, out, "5", "Predicted CEU curves from rounded published coefficients. Observed ALD bins unavailable.")


def check_theory(out):
    k = 6
    scale = MEAN/k
    x = .0009
    m = lambda t: gamma.pdf(t, k, scale=scale)
    d = quad(lambda t: np.exp(-x*t)*m(t), 0, 15000)[0]
    f = quad(lambda t: t*t*np.exp(-x*t)*m(t)/MEAN, 0, 15000)[0]
    expected = (1+x*scale)**(-k)
    lomax = (k+1)*scale*(1+x*scale)**(-k-2)
    assert np.isclose(d, expected, rtol=1e-10)
    assert np.isclose(f, lomax, rtol=1e-10)
    assert np.isclose(quad(lambda l: l*(k+1)*scale*(1+l*scale)**(-k-2), 0, np.inf)[0], 1/MEAN)
    discrete = np.array([.01, .015, .006])
    x_anc, y_anc, ld, r = 0, 0, 0, .005
    contributions = []
    for p in discrete:
        source = p*(1-p)*(1-x_anc)*(1-y_anc)
        contributions = [term*(1-r)*(1-p) for term in contributions] + [(1-r)*source]
        ld = (1-r)*((1-p)*ld+source)
        x_anc, y_anc = p+(1-p)*x_anc, p+(1-p)*y_anc
    assert np.isclose(ld, sum(contributions))
    k_long = (4*MEAN/2500)**2
    log_formula = np.log(.0004*decay(.005, MEAN, 2500))
    log_plot = log_formula - np.log1p(.005*MEAN/k_long)
    q = (1000/(4*MEAN))**2
    kl = np.log1p(q)-q/(1+q)
    alpha = 1+1/q
    calculated = quad(lambda y: (1+q)*(1+q*y)**(-alpha-1) *
                      (np.log1p(q)-(alpha+1)*np.log1p(q*y)+y), 0, np.inf)[0]
    assert np.isclose(kl, calculated, rtol=1e-10)
    (out / "theory-checks.json").write_text(json.dumps({
        "mean": MEAN, "shape": k, "distance_morgan": x, "ald_integral": d,
        "ald_closed_form": expected, "density_integral": f, "density_closed_form": lomax,
        "figure_1D_log_equation_20_at_half_cM": log_formula,
        "figure_1D_log_archived_kernel_at_half_cM": log_plot,
        "segment_kl_closed_form_at_duration_1000": kl,
        "segment_kl_quadrature_at_duration_1000": calculated,
        "two_locus_recursion": ld, "two_locus_sum_of_cohorts": sum(contributions)
    }, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--replicates", type=int, default=100)
    parser.add_argument("--max-segments", type=int, choices=SIZES, default=max(SIZES))
    parser.add_argument("--figures", nargs="+", choices=["1", "2", "5"], default=["1", "2", "5"])
    args = parser.parse_args()
    if args.replicates < 1:
        parser.error("--replicates must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    check_theory(args.out)
    for number in args.figures:
        if number == "2":
            figure_two(args.out, args.replicates, args.max_segments)
        else:
            {"1": figure_one, "5": figure_five}[number](args.out)


if __name__ == "__main__":
    main()
