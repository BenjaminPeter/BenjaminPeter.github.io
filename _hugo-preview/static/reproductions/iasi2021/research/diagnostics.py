"""Replot released intermediate data and evaluate a noiseless map diagnostic."""
import argparse
import re
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.stats import t
from reproduce import decay, plt, render, tidy

MAPS = ["Constant/Constant", "HapMap/HapMap", "HapMap/AA", "HapMap/Constant"]
COLORS = ["#633681", "#39a787", "#177d95", "#ceb341"]


def ald_fit(x, y, extended):
    """Profile away amplitude and background. Optimize time and inverse shape."""
    scale = np.max(np.abs(y))
    y = y / scale

    def residual(params, predict=False):
        rate = params[0]
        q = params[1] if extended else 0
        kernel = np.exp(-rate*x) if q == 0 else np.exp(-np.log1p(rate*x*q)/q)
        matrix = np.column_stack((kernel, np.ones(len(x))))
        coeff = np.linalg.lstsq(matrix, y, rcond=None)[0]
        prediction = matrix @ coeff
        return prediction*scale if predict else prediction-y

    if extended:
        candidates = [least_squares(residual, [rate, q], bounds=([1, 0], [5000, .5]),
                                    x_scale=[1000, .05], ftol=1e-10, gtol=1e-12)
                      for rate in [300, 1500] for q in [.01, .2]]
        fit = min(candidates, key=lambda result: result.cost)
        duration = 4*fit.x[0]*np.sqrt(fit.x[1])
    else:
        fit = minimize_scalar(lambda rate: np.sum(residual([rate])**2),
                              bounds=(1, 5000), method="bounded")
        fit.x = [fit.x]
        duration = 0
    prediction = residual(fit.x, predict=True)
    rss = np.sum((prediction-y*scale)**2)
    return float(fit.x[0]), float(duration), float(rss), prediction


def archived_data(author, out):
    rows = []
    for path in sorted((author/"Simulations/Fig_2_Results_corrected").glob("*.txt")):
        scenario = re.search(r"Fit-Fig_2_([ABCD])", path.name)[1]
        for line in path.read_text().splitlines():
            fields = line.split()
            if len(fields) not in [11, 12] or fields[4] != "no_error":
                continue
            extra_flag = fields[9] if len(fields) == 12 else ""
            ascertainment = int(path.stem[-1]) if len(fields) == 12 else int(fields[8])
            start, stop = map(float, fields[6:8])
            rate = float(fields[1])
            rows.append((scenario, extra_flag, float(fields[-2]), ascertainment,
                         stop-start, (stop+start)/2, rate, path.name))
    assert rows and {r[0] for r in rows} == set("ABCD")
    tidy(out/"archived-ald.csv",
         ["scenario", "unlabeled_archive_flag", "min_cM", "ascertainment_flag", "true_duration",
          "true_mean", "simple_fit", "archive_file"], rows)

    subset = [r for r in rows if r[3] == 0]
    y = np.array([r[6]-r[5] for r in subset])
    y /= np.std([r[6] for r in subset], ddof=1)
    x = np.array([[1, r[4] > 1, r[0] in "BD", r[0] in "CD", r[2] < .05] for r in subset])
    assert np.linalg.matrix_rank(x) == x.shape[1]

    for number, response in [("4", y), ("S3", abs(y))]:
        beta = np.linalg.lstsq(x, response, rcond=None)[0]
        df = len(x)-len(beta)
        cov = np.linalg.inv(x.T@x)*np.sum((response-x@beta)**2)/df
        transforms = np.eye(len(beta))
        transforms[:, 0] = 1
        est = transforms@beta
        half = t.ppf(.975, df)*np.sqrt(np.diag(transforms@cov@transforms.T))
        fig, ax = plt.subplots(figsize=(8, 4))
        labels = ["Baseline", "Extended flow", "Complex demography", "Variable map", "0.02 cM cutoff"]
        ax.errorbar(est, labels, xerr=half, fmt="o", color=COLORS[0])
        ax.axvline(0, linestyle=":", color=".5")
        ax.set(xlabel="Standardized signed error" if number=="4" else "Standardized absolute error",
               title="Archived simple-pulse fits · OLS contrasts")
        tidy(out/f"{number}.csv", ["contrast", "estimate", "lower_95", "upper_95"],
             zip(labels, est, est-half, est+half))
        render(fig, out, number, f"{len(x):,} earlier LES fits. OLS intervals. Published model uses additional factors and Bayesian GLM.")

    fig, ax = plt.subplots(figsize=(10, 4.5))
    values, labels = [], []
    for scenario in "ABCD":
        for min_cm in [.02, .05]:
            group = [v for r,v in zip(subset,y) if r[0]==scenario and r[2]==min_cm]
            values.append(group)
            labels.append(f"{scenario} / {min_cm:.2f}")
    ax.boxplot(values, tick_labels=labels, showfliers=False)
    ax.axhline(0, color=".5", ls=":")
    ax.set(xlabel="Archived scenario and cutoff (cM)", ylabel="Standardized signed error",
           title="Earlier simple-pulse fits across shared LES settings")
    render(fig, out, "S4", "Archived subset. A/B constant, C/D variable. A/C simple demography, B/D complex.")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    labels, values = [], []
    for scenario in "CD":
        for flag in [0, 1]:
            group = [r[6] for r in rows if (r[0], r[2], r[3]) == (scenario, .05, flag)]
            if group:
                values.append(group)
                labels.append(f"{scenario} / {flag}")
    ax.boxplot(values, tick_labels=labels, showfliers=False)
    ax.axhline(1500, color=".5", ls=":")
    ax.set(ylabel="Estimated mean time (generations)", xlabel="Archived scenario / ascertainment flag",
           title="Earlier variable-map ALD fits")
    render(fig, out, "S2", "Simple-pulse ALD estimates only. Final map assignments and other panels unavailable.")

    input_path = author/"Extended_Admixture_Pulse_inferrence/Example_ALD.txt"
    raw = np.loadtxt(input_path, usecols=(0,1))
    selected = (raw[:,0] >= .05) & (raw[:,0] <= .5) & np.isfinite(raw[:,1])
    cm, ld = raw[selected].T
    simple, extended = [ald_fit(cm/100, ld, ep) for ep in [False, True]]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(cm, ld, color=".7", s=7, label="Released simulation example")
    for fit, label, color in zip([simple, extended], ["Simple", "Extended"], COLORS):
        ax.plot(cm, fit[3], label=label, color=color)
    ax.legend()
    ax.set(xlabel="Distance (cM)", ylabel="Weighted LD", title="C · Independent fits to the authors’ example ALD")
    tidy(out/"3.csv", ["distance_cM", "weighted_ld", "simple", "extended"],
         zip(cm, ld, simple[3], extended[3]))
    tidy(out/"3-parameters.csv", ["model", "mean", "duration", "rss"],
         [(label, *fit[:3]) for fit,label in zip([simple, extended],["simple","extended"])])
    render(fig, out, "3", "One released simulated ALD example. The published A–B results and other C panels need additional inputs.")


def recent_map(author, out):
    maps = author/"Simulations/Recombination_Maps"
    hap = np.loadtxt(maps/"Scaled_HapMap.txt", skiprows=1, usecols=(1,3))
    aa = np.loadtxt(maps/"Scaled_Genetic_AAMap.txt", skiprows=1, usecols=(1,3))
    limit = min(hap[-1,0], aa[-1,0])
    loci = np.linspace(10e6, limit-20e6, 480)
    nominal = np.linspace(.0005, .019, 240)
    distance = nominal[:,None]

    def g(pos, genetic_map):
        return np.interp(pos, genetic_map[:,0], genetic_map[:,1])/100

    pairs = [distance, distance]
    for analysis_map in [aa, hap]:
        positions = g(loci, analysis_map)
        if analysis_map is hap:
            rate = (g(limit-10e6,hap)-g(10e6,hap))/(limit-20e6)
            endpoint = loci + distance/rate
        else:
            cumulative, index = np.unique(analysis_map[:,1]/100, return_index=True)
            endpoint = np.interp(positions+distance, cumulative, analysis_map[index,0])
        pairs.append(g(endpoint, hap)-g(loci,hap))

    experiments = [(0, 50, d) for d in [1,200,400,800,1000,1500]]
    experiments += [(1, s, 800) for s in [50,100,200,400,800,1000]]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    rssfig, rssax = plt.subplots(2, 1, figsize=(8, 6))
    rows = []
    for panel, delay, duration in experiments:
        mean = delay + duration/2
        for i, actual in enumerate(pairs):
            y = decay(actual, mean, duration).mean(axis=1)
            sp = ald_fit(nominal,y,False)
            ep = ald_fit(nominal,y,True)
            relative = (ep[2]-sp[2])/sp[2] if sp[2] > 1e-15 else np.nan
            rows.append([panel, delay, duration, mean, MAPS[i], *sp[:3], *ep[:3], relative])
    for panel, xlabel in enumerate(["True duration (generations)", "Sampling delay (generations)"]):
        axis_m, axis_d = axes[panel]
        subset = [r for r in rows if r[0]==panel and r[4]==MAPS[0]]
        x = [r[2] if panel==0 else r[1] for r in subset]
        axis_m.plot(x, [r[3] for r in subset], color=".2", ls=":", label="True")
        axis_d.plot(x, [r[2] for r in subset], color=".2", ls=":")
        for name, color in zip(MAPS,COLORS):
            if name=="HapMap/HapMap":
                continue  # Under exact distances noiseless output coincides with constant/constant.
            subset = [r for r in rows if r[0]==panel and r[4]==name]
            axis_m.plot(x, [r[8] for r in subset], marker="o", color=color,
                        label="Exact distance" if name==MAPS[0] else name)
            axis_m.plot(x, [r[5] for r in subset], linestyle="--", color=color, alpha=.55)
            axis_d.plot(x, [r[9] for r in subset], marker="o", color=color)
            rssax[panel].plot(x, [r[11] for r in subset], marker="o", color=color,
                              label="Exact distance" if name==MAPS[0] else name)
        axis_m.set(ylabel="Estimated mean (gen.)", xlabel=xlabel)
        axis_d.set(ylabel="Estimated duration (gen.)", xlabel=xlabel)
        rssax[panel].set(xlabel=xlabel, ylabel="(RSS EP − RSS SP) / RSS SP", ylim=(-1.07,.05))
    axes[0,0].legend(fontsize=8)
    rssax[0].legend(fontsize=8)
    tidy(out/"6.csv", ["design", "sampling_delay", "duration", "mean", "simulation_analysis_map",
                       "simple_mean", "simple_duration", "simple_rss", "extended_mean",
                       "extended_duration", "extended_rss", "normalized_rss"], rows)
    render(fig, out, "6", "Noiseless map diagnostic, no genotypes. Dashed means use a simple pulse. Exact-distance lines coincide.")
    render(rssfig, out, "S6", "Noiseless map diagnostic. A ratio near −1 can occur even where absolute RSS is negligible.")


def demography(out):
    fig, axs = plt.subplots(1,2,figsize=(9,4),sharey=True)
    for i, ax in enumerate(axs):
        split = [2550,3550][i]
        for x in [1,2,3]:
            start = split if x in [1,2] else 10000
            ax.plot([x,x],[0,start],lw=4,color=COLORS[x-1])
        ax.plot([1,2],[split,split],color=".3")
        ax.plot([1.5,1.5],[split,10000],color=".3")
        ax.plot([1.5,3],[10000,10000],color=".3")
        ax.annotate("", xy=(2,1500),xytext=(3,1500),
                    arrowprops={"arrowstyle":"->","color":"#217c6b"})
        if i:
            ax.plot([1,2],[3200,3200],color=".4",ls=":")
            ax.text(1.5,4550,"Earlier African structure",ha="center",fontsize=8)
        ax.set(xticks=[1,2,3],xticklabels=["YRI-like","CEU-like","Neandertal"],
               ylim=(10500,-100),title=["A · Simple setup","B · Archived complex setup"][i])
    axs[0].set_ylabel("Generations before sampling")
    render(fig,out,"S1","Schematic from archived YAML defaults and complex overrides. Widths are illustrative.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    archived_data(args.author,args.out)
    recent_map(args.author,args.out)
    demography(args.out)


if __name__ == "__main__":
    main()
