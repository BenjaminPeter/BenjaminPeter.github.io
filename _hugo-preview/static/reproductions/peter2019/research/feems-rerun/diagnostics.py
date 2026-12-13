"""Compute PCA, fit comparisons and panel FST from saved FEEMS runs."""
import argparse
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import haversine_distances

from panels import panel_inputs
from rerun import PANELS, ROOT, SEED, load_data, prepare_genotypes


PRIMARY = ("AEA", "AEA-coarse", *PANELS[1:], "AFR-exclusions")
PUBLISHED = {"AEA":.071, "WEA":.010, "CEA":.042, "SEA":.037, "AFR":.055, "SAKS":.025, "SAB":.014}
PREDICTORS = ("geographic_km", "FEEMS", "constant_FEEMS", "PC2", "PC10", "PC100")
GROUPS = {
    "Slavic": ["Balto-Slavic","East Slavic","South Slavic","West Slavic"],
    "Germanic": ["North Germanic","Western Germanic"],
    "Caucasus": ["Abkhasians","Armenic","Circassian","Kartvelian","Nakh-Daghestanian"],
    "KhoeSan": ["Khoe","Kxa","Tuu"],
    "Bantu": ["Bantu"],
    "Indo-Aryan": ["Central Indo-Aryan","Eastern Indo-Aryan","NW-Indo-Aryan"],
    "Dravidian": ["Dravidian"],
    "Austroasiatic": ["Austroasiatic"],
    "Niger-Congo": ["Atlantic-Congo","Bantu","Dogon"],
    "Afro-Asiatic": ["Afro-Asiatic","Afr-Asiatic"],
    "Nilo-Saharan": ["Nilotic","Central Sudanic","Mande"],
}
LANGUAGE_CONTRASTS = [
    ("WEA", ("Slavic", "Germanic")),
    ("WEA", ("Slavic", "Caucasus")),
    ("SA", ("KhoeSan", "Bantu")),
    ("CEA", ("Indo-Aryan", "Dravidian", "Austroasiatic")),
    ("AFR", ("Niger-Congo", "Afro-Asiatic")),
    ("AFR", ("Nilo-Saharan", "Niger-Congo")),
]


def haversine(xy):
    return 6371.0088*haversine_distances(np.deg2rad(xy[:,::-1]))


def wc_fst(raw, labels):
    """Apply the multi-population Weir–Cockerham 1984 variance components."""
    groups = [raw[labels == group] for group in np.unique(labels)]
    sample_count = np.stack([np.isfinite(x).sum(axis=0) for x in groups])
    dosage_sum = np.stack([np.nansum(x,axis=0,dtype=np.float64) for x in groups])
    heterozygotes = np.stack([(x == 1).sum(axis=0) for x in groups])
    total = sample_count.sum(axis=0)
    n_groups = (sample_count > 0).sum(axis=0)
    with np.errstate(divide="ignore",invalid="ignore"):
        p = np.divide(dosage_sum,2*sample_count,out=np.zeros_like(dosage_sum),where=sample_count>0)
        nbar = total/n_groups
        nc = (total-(sample_count**2).sum(axis=0)/total)/(n_groups-1)
        pbar = dosage_sum.sum(axis=0)/(2*total)
        hbar = heterozygotes.sum(axis=0)/total
        s2 = (sample_count*(p-pbar)**2).sum(axis=0)/(nbar*(n_groups-1))
        common = pbar*(1-pbar)-s2*(n_groups-1)/n_groups
        a = nbar/nc*(s2-(common-hbar/4)/(nbar-1))
        b = nbar/(nbar-1)*(common-(2*nbar-1)*hbar/(4*nbar))
        c = hbar/2
        denom = a+b+c
        keep = (n_groups>1)&(nbar>1)&(nc>0)&np.isfinite(a)&np.isfinite(denom)&(denom>0)
    return float(a[keep].sum()/denom[keep].sum()), int(keep.sum())


def principal_components(dosages):
    p = dosages.mean(axis=0,dtype=np.float64)/2
    standardized = (dosages - 2*p) / np.sqrt(2*p*(1-p))
    model = PCA(n_components=min(100,len(dosages)-1),svd_solver="randomized",
                random_state=SEED,iterated_power=7,n_oversamples=30)
    return model.fit_transform(standardized), model.explained_variance_ratio_


def population_dosage_distances(dosages, names, coords):
    """Return equally weighted population-pair means of squared dosage differences."""
    groups, inverse = np.unique(names, return_inverse=True)
    means = np.stack([dosages[inverse==i].mean(axis=0,dtype=np.float64) for i in range(len(groups))])
    seconds = np.array([np.square(dosages[inverse==i],dtype=np.float64).mean() for i in range(len(groups))])
    distances = np.maximum(0,seconds[:,None]+seconds[None,:]-2*means@means.T/dosages.shape[1])
    coord = np.stack([np.median(coords[inverse==i],axis=0) for i in range(len(groups))])
    return groups, inverse, coord, distances


def correlations_and_bins(data):
    observed = data.observed.to_numpy()
    assert data.shape[0] == len(observed)
    fits = {}
    for predictor in PREDICTORS:
        x = data[predictor].to_numpy()
        b0,b1 = np.linalg.lstsq(np.column_stack([np.ones(len(x)),x]),observed,rcond=None)[0]
        y = b0+b1*x
        fits[predictor] = np.corrcoef(x,observed)[0,1]**2
        data[predictor+"_abs_error"] = np.abs(observed-y)
    idx = np.array_split(np.argsort(observed,kind="stable"),10)
    bins = [dict(bin=i, pairs=len(group), observed_median=np.median(observed[group]),
                 FEEMS=np.median(data.FEEMS_abs_error.iloc[group]), PC10=np.median(data.PC10_abs_error.iloc[group]))
            for i,group in enumerate(idx,1) if len(group)]
    return fits,bins


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aea-only",action="store_true",help="Refresh AEA rows in existing diagnostic CSVs")
    parser.add_argument("--use-pairs",action="store_true",help="Reuse ready PCA and pair-distance outputs")
    args=parser.parse_args()
    bed, meta, coords = load_data()
    output = ROOT / "results/summaries"
    output.mkdir(exist_ok=True)
    pair_r2, all_bins, summaries, language_pairs, population_residuals = [], [], [], [], []
    panel_info = {}
    panel_order = ("AEA",) if args.aea_only else (*PRIMARY,"WEA-Europe","SA")
    for panel in panel_order:
        fit_path = ROOT/"results"/panel/"fit.npz"
        fitted = np.load(fit_path) if fit_path.exists() else None
        if fitted is not None:
            rows, columns = fitted["rows"], fitted["columns"]
        elif panel in ("WEA-Europe","SA"):
            rows, columns, _, _ = panel_inputs(panel,bed,meta,coords)
        else:
            print("Pending",panel,flush=True)
            continue
        print("Summarizing",panel,flush=True)
        raw,dosages,columns,_ = prepare_genotypes(bed,rows,columns)
        members = meta.iloc[rows]
        cache = output/f"{panel}-pairs.csv.gz"
        reuse = args.use_pairs and cache.exists()
        if not reuse:
            scores, ev = principal_components(dosages)
        if not reuse and panel != "AEA-coarse":
            pca = members[["abbrev","color"]].reset_index(drop=True)
            for i in range(2):
                pca[f"PC{i+1}"] = scores[:,i]
                pca[f"variance_PC{i+1}"] = ev[i]
            pca.to_csv(output/f"{panel}-pca.csv",index=False)
        if panel in PANELS or panel == "SA":
            groups, inverse, group_coords, group_dists = population_dosage_distances(
                dosages, members.abbrev.to_numpy(), coords[rows])
            group_lang = pd.DataFrame({"abbrev":members.abbrev,"language":members.language}).drop_duplicates("abbrev").set_index("abbrev").language
            panel_info[panel] = groups,group_coords,group_dists,group_lang
        if fitted is None:
            continue
        assigned, observed = fitted["assigned"], fitted["observed"]
        demes = fitted["grid"][observed]
        i,j = np.tril_indices(len(demes),-1)
        constant_file = fit_path.with_name("constant.npz")
        null = np.load(constant_file)["fitted"] if constant_file.exists() else fitted["null"]
        data = pd.DataFrame(dict(deme_a=observed[i],deme_b=observed[j],
                                 observed=fitted["empirical"][i,j],FEEMS=fitted["fitted"][i,j],
                                 constant_FEEMS=null[i,j],
                                 geographic_km=haversine(demes)[i,j]))
        assert len(data)==len(demes)*(len(demes)-1)//2 and data.observed.min() >= -1e-10
        if reuse:
            cached = pd.read_csv(cache)
            assert np.array_equal(cached[["deme_a","deme_b"]],data[["deme_a","deme_b"]])
            data[["PC2","PC10","PC100"]] = cached[["PC2","PC10","PC100"]]
        else:
            medians = np.stack([np.median(scores[assigned==node],axis=0) for node in observed])
            for k in (2,10,100):
                data[f"PC{k}"] = squareform(pdist(medians[:,:k]))[i,j]
        r2,bins = correlations_and_bins(data)
        data.to_csv(output/f"{panel}-pairs.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        pair_r2.append(dict(panel=panel,pairs=len(data),pc_dimensions=min(100,len(rows)-1),**r2))
        all_bins.extend(dict(panel=panel,**row) for row in bins)
        fst,n_variants = wc_fst(raw,members.abbrev.to_numpy())
        summary = pd.read_json(ROOT/"results"/panel/"run.json",typ="series").to_dict()
        edge_xy = fitted["grid"][fitted["edges"]]
        edge_km = 6371.0088*2*np.arcsin(np.sqrt(
            np.sin(np.deg2rad(edge_xy[:,0,1]-edge_xy[:,1,1])/2)**2+
            np.cos(np.deg2rad(edge_xy[:,0,1]))*np.cos(np.deg2rad(edge_xy[:,1,1]))*
            np.sin(np.deg2rad(edge_xy[:,0,0]-edge_xy[:,1,0])/2)**2))
        summaries.append(dict(**summary,populations=members.abbrev.nunique(),
                              WC_FST=fst,FST_variants=n_variants,published_FST=PUBLISHED.get(panel),
                              median_edge_km=np.median(edge_km)))
        if panel not in PANELS:
            continue
        # Assign each population to its modal fitted deme. Compare that deme's
        # residuals against the other occupied demes. Co-located populations share values.
        display = members.drop_duplicates("abbrev").set_index("abbrev")
        for abbreviation in display.index:
            belonging = members.abbrev.eq(abbreviation).to_numpy()
            node = np.bincount(assigned[belonging]).argmax()
            obs_index = np.flatnonzero(observed == node).item()
            other = np.arange(len(observed)) != obs_index
            emp,fitted_dist = fitted["empirical"][obs_index,other], fitted["fitted"][obs_index,other]
            group = display.loc[abbreviation]
            population_residuals.append(dict(panel=panel,population=abbreviation,language=group.language,
                popId=group.popId,samples=int(belonging.sum()),longitude=demes[obs_index,0],latitude=demes[obs_index,1],
                median_distance=np.median(emp),scaled_MAE=np.median(np.abs(emp-fitted_dist))/np.median(emp)))
    for letter,(panel,labels) in zip("abcdef",LANGUAGE_CONTRASTS,strict=True):
        if panel not in panel_info:
            continue
        names,xy,distances,languages = panel_info[panel]
        lookup = {original: group for group in labels for original in GROUPS[group]}
        group = np.array([lookup.get(languages.loc[pop],"") for pop in names])
        distances_km = haversine(xy)
        for i,j in combinations(range(len(names)),2):
            if group[i] and group[j]:
                label = " / ".join(sorted([group[i],group[j]]))
                language_pairs.append(dict(letter=letter,panel=panel,group=label,
                    pop_a=names[i],pop_b=names[j],distance_km=distances_km[i,j],squared_dosage_difference=distances[i,j]))
    for filename, values in (("fit-r2.csv",pair_r2),("distance-bins.csv",all_bins),("panel-summary.csv",summaries),
                             ("language-pairs.csv",language_pairs),("population-residuals.csv",population_residuals)):
        if not values:
            continue
        table = pd.DataFrame(values)
        if args.aea_only and (output/filename).exists():
            previous = pd.read_csv(output/filename)
            identity = "name" if filename == "panel-summary.csv" else "panel"
            table = pd.concat([table, previous.loc[~previous[identity].eq("AEA")]], ignore_index=True)
        table.to_csv(output/filename,index=False)


if __name__ == "__main__":
    main()
