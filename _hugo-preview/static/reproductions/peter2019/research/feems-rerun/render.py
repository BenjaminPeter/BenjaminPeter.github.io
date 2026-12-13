"""Render the main and supplementary public-data FEEMS comparisons."""

import cartopy.crs as ccrs
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize, TwoSlopeNorm
import numpy as np
import pandas as pd
import shapefile
from shapely.geometry import shape

from rerun import ARCHIVE, PANELS, ROOT

RESULTS = ROOT / "results"
SUMMARIES = RESULTS / "summaries"
FIGURES = ROOT / "figures"
REGIONS = ("WEA","CEA","AFR","SEA","SAKS","SAB")
FIT_PANELS = ("AEA","WEA","CEA","SEA","AFR","SAKS")
MODELS = {"geographic_km":"Geography (km)","FEEMS":"FEEMS","PC2":"2 PCs","PC10":"10 PCs","PC100":"100 PCs"}
CRS = ccrs.PlateCarree()
MIGRATION = TwoSlopeNorm(vmin=-1.25,vcenter=0.0,vmax=1.25)
SENSITIVITY = Normalize(vmin=0,vmax=.8)
BLUE, RED = "#16708a","#a63d27"
LABELS = dict(WEA="Western Eurasia",CEA="Central/Eastern Eurasia",AFR="Africa",SEA="Southeast Asia",
              SAKS="Southern African KhoeSan",SAB="Southern African Bantu",SA="Combined southern Africa",
              AEA="Afro-Eurasia", **{"AEA-coarse":"Afro-Eurasia (coarse grid)","AFR-exclusions":"Africa with exclusions"})


def load(panel):
    return np.load(RESULTS/panel/"fit.npz")


def edge_log(weights):
    return np.log10(weights / np.exp(np.mean(np.log(weights))))


def coast_geometries():
    from shapely.ops import unary_union
    with shapefile.Reader(str(ARCHIVE/"ne_50m_admin_0_map_subunits.shp")) as map_file:
        from shapely import make_valid
        geometries = []
        for feature in map_file.iterShapes():
            bounds = feature.bbox
            if bounds[2]>=-42 and bounds[0]<=179 and bounds[3]>=-45 and bounds[1]<=84:
                geometries.append(make_valid(shape(feature.__geo_interface__)))
    merged = unary_union(geometries)
    return list(merged.geoms) if hasattr(merged,"geoms") else [merged]


def map_axis(ax, fit, mode="migration", samples=True, layers=None, width=1.1):
    grid, edges = fit["grid"], fit["edges"]
    segments = grid[edges]
    minx,miny = grid.min(axis=0)
    maxx,maxy = grid.max(axis=0)
    margin = max(1,.035*max(maxx-minx,maxy-miny))
    ax.set_extent([max(-179,minx-margin),min(179.7,maxx+margin),max(-85,miny-margin),min(85,maxy+margin)],crs=CRS)
    ax.set_facecolor("#f6f9f9")
    ax.add_geometries(COAST, CRS, facecolor="#f0ede6", edgecolor="#9d9d96", linewidth=.35, zorder=0)
    log_m = edge_log(fit["weights"])
    match mode:
        case "migration":
            vals,cmap,norm = log_m,"RdBu",MIGRATION
            size = width
        case "trough":
            assert all(np.array_equal(layer["edges"],edges) and np.array_equal(layer["grid"],grid) for layer in layers)
            all_log = np.stack([edge_log(layer["weights"]) for layer in layers])
            vals,cmap,norm = (all_log < -.25).sum(axis=0),"OrRd",Normalize(0,3)
            size = np.where(vals>0,width*1.7,.35)
        case "sensitivity":
            assert all(np.array_equal(layer["edges"],edges) and np.array_equal(layer["grid"],grid) for layer in layers)
            vals,cmap,norm = np.ptp(np.stack([edge_log(layer["weights"]) for layer in layers]),axis=0),"magma_r",SENSITIVITY
            size = width
        case "diversity":
            values = np.log10(fit["s2"]/np.median(fit["s2"]))
            vals,cmap,norm = values[edges].mean(axis=1),"PRGn",TwoSlopeNorm(vmin=-.8,vcenter=0,vmax=.8)
            size = width
    collection=LineCollection(segments,array=vals,cmap=cmap,norm=norm,
                              linewidths=size,transform=CRS,zorder=2,alpha=.92)
    ax.add_collection(collection)
    if samples:
        point = grid[fit["observed"]]
        ax.scatter(*point.T,s=4,c="#172f3d",alpha=.55,linewidth=0,transform=CRS,zorder=3)
    return collection


def pca_axis(ax,name):
    data=pd.read_csv(SUMMARIES/f"{name}-pca.csv")
    med=data.groupby(["abbrev","color"],sort=False)[["PC1","PC2"]].median().reset_index()
    ax.scatter(data.PC1,data.PC2,s=3,linewidth=0,c="#999f9e",alpha=.25)
    ax.scatter(med.PC1,med.PC2,s=15,c=med.color,linewidth=.3,edgecolor="#3f464b")
    ax.set_xlabel(f"PC1 ({data.variance_PC1.iloc[0]:.1%})")
    ax.set_ylabel(f"PC2 ({data.variance_PC2.iloc[0]:.1%})")
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(color="#e9eceb")


def save(fig,name):
    fig.savefig(FIGURES/f"{name}.png",dpi=180,facecolor="white")
    plt.close(fig)


def figures_1_2():
    fig=plt.figure(figsize=(12,6.2),layout="constrained")
    axs=[fig.add_subplot(1,2,1,projection=ccrs.Mollweide(central_longitude=60)),fig.add_subplot(1,2,2)]
    mesh=map_axis(axs[0],load("AEA"),width=1.35)
    axs[0].set_title("a   FEEMS migration weights")
    pca_axis(axs[1],"AEA")
    axs[1].set_title("b   Individual PCs and population medians")
    bar=fig.colorbar(mesh,ax=axs[0],orientation="horizontal",shrink=.82,pad=.04,extend="both")
    bar.set_label("log₁₀(edge weight / geometric mean)")
    fig.suptitle("Figure 1 · Public Afro-Eurasian panel (n = 4,070)")
    save(fig,"figure-1")

    map_panels = dict(b="WEA", e="CEA", g="AFR", h="SEA", k="SAKS", l="SAB")
    pc_panels = dict(c="WEA", d="WEA-Europe", f="CEA", i="SEA", j="AFR", m="SA")
    fig=plt.figure(figsize=(12,16),layout="constrained")
    map_axes=[]
    for index, letter in enumerate("bcdefghijklm",1):
        if letter in map_panels:
            panel=map_panels[letter]
            ax=fig.add_subplot(6,2,index,projection=CRS)
            fit=load(panel)
            mesh=map_axis(ax,fit)
            ax.set_title(f"{letter}   {LABELS[panel]} · FEEMS (n={len(fit['rows']):,})")
            map_axes.append(ax)
        else:
            panel=pc_panels[letter]
            ax=fig.add_subplot(6,2,index)
            pca_axis(ax,panel)
            ax.set_title(f"{letter}   {LABELS.get(panel,'Europe subset')} · PCA")
    fig.colorbar(mesh,ax=map_axes,orientation="horizontal",shrink=.62,pad=.01,extend="both",
                 label="a   log₁₀(relative edge weight)")
    fig.suptitle("Figure 2 · FEEMS and PCA on public regional subsets")
    save(fig,"figure-2")


def sensitivity_figures():
    def layers(panel):
        return [load(panel + suffix) for suffix in ("-lambda0.3","","-lambda30")]

    panel = "AEA-coarse"
    fig,axes=plt.subplots(2,1,figsize=(11,10),layout="constrained",subplot_kw={"projection":ccrs.Mollweide(central_longitude=60)})
    for ax,mode,title,label in zip(axes,("trough","sensitivity"),
            ("a   Stable low-weight edges","b   Sensitivity to smoothing"),
            ("Fits below −0.25 log₁₀ relative weight","Range in log₁₀ relative weight"),strict=True):
        mesh = map_axis(ax,load(panel),mode,layers=layers(panel))
        ax.set_title(title)
        fig.colorbar(mesh,ax=ax,orientation="horizontal",shrink=.65,pad=.025,label=label)
    fig.suptitle("Figure S2 · Public Afro-Eurasia, λ = 0.3 / 3 / 30")
    save(fig,"figure-s2")
    for mode,number,title,label in (
        ("trough",3,"Low migration weights across smoothing settings","Fits below −0.25 log₁₀ relative weight"),
        ("sensitivity",4,"Sensitivity to smoothing","Range in log₁₀ relative weight"),
    ):
        fig,axes=plt.subplots(3,2,figsize=(11,10),layout="constrained",subplot_kw={"projection":CRS})
        for ax,panel in zip(axes.flat,REGIONS,strict=True):
            mesh=map_axis(ax,load(panel),mode,layers=layers(panel))
            ax.set_title(LABELS[panel])
        fig.colorbar(mesh,ax=list(axes.flat),orientation="horizontal",shrink=.6,pad=.025,label=label)
        fig.suptitle(f"Figure S{number} · {title} (λ = 0.3 / 3 / 30)")
        save(fig,f"figure-s{number}")


def distance_figures():
    r2=pd.read_csv(SUMMARIES/"fit-r2.csv").set_index("panel")
    fig,axs=plt.subplots(6,5,figsize=(14,13),layout="constrained")
    for row,panel in zip(axs,FIT_PANELS,strict=True):
        data=pd.read_csv(SUMMARIES/f"{panel}-pairs.csv.gz")
        for ax,(key,label) in zip(row,MODELS.items(),strict=True):
            ax.hexbin(data[key],data.observed,gridsize=32,cmap="Greys",mincnt=1,bins="log",linewidths=0)
            a,b=np.polyfit(data[key],data.observed,1)
            x=np.array([data[key].min(),data[key].max()])
            ax.plot(x,a*x+b,c=RED,linestyle="--",linewidth=1)
            ax.text(.95,.06,f"R²={r2.loc[panel,key]:.2f}",ha="right",transform=ax.transAxes)
            ax.set_title(label)
            ax.tick_params(labelsize=7)
        row[0].set_ylabel(panel)
    fig.supylabel("Observed standardized genetic dissimilarity")
    fig.suptitle("Figure S5 · Matched FEEMS deme pairs")
    save(fig,"figure-s5")
    bins=pd.read_csv(SUMMARIES/"distance-bins.csv")
    fig,axs=plt.subplots(2,3,figsize=(11,6.6),layout="constrained")
    for panel,ax in zip(FIT_PANELS,axs.flat,strict=True):
        d=bins.loc[bins.panel.eq(panel)]
        ax.bar(d.bin-.2,d.FEEMS,.4,color=RED,label="FEEMS")
        ax.bar(d.bin+.2,d.PC10,.4,color=BLUE,label="PCA (10 PCs)")
        ax.set_xticks(range(1,11)); ax.set_title(panel)
        ax.set_axisbelow(True); ax.grid(axis="y",alpha=.25)
    axs[0,0].legend(frameon=False)
    fig.supxlabel("Observed genetic-distance bin")
    fig.supylabel("Median absolute calibrated residual")
    fig.suptitle("Figure S6 · Fit by genetic distance")
    save(fig,"figure-s6")


def language_and_residuals():
    pairs=pd.read_csv(SUMMARIES/"language-pairs.csv")
    comparisons=["Slavic / Germanic","Slavic / Caucasus","KhoeSan / Bantu",
                 "Indo-Aryan / Dravidian / Austroasiatic","Niger-Congo / Afro-Asiatic","Nilo-Saharan / Niger-Congo"]
    fig,axs=plt.subplots(3,2,figsize=(12,11),layout="constrained")
    for ax,letter,title in zip(axs.flat,"abcdef",comparisons,strict=True):
        subset=pairs.loc[pairs.letter.eq(letter)]
        ax.set_title(f"{letter}   {title}")
        for label,group in subset.groupby("group"):
            ax.scatter(group.distance_km,group.squared_dosage_difference,s=8,alpha=.35,label=label)
        if len(subset):
            ax.legend(fontsize=7,loc="best",frameon=True)
        else:
            ax.text(.5,.5,"No groups matched",ha="center",transform=ax.transAxes)
    fig.supxlabel("Geographic distance (km)")
    fig.supylabel("Mean squared dosage difference per SNP")
    fig.suptitle("Figure S7 · Pairwise distances by archived language group")
    save(fig,"figure-s7")

    labels={}
    import yaml
    filters=yaml.safe_load((ARCHIVE/"data.yaml").read_text())["filter"]
    palette={"Other":"#7d9196","Hunter-gatherer":"#bd7e16","Southern African Bantu":"#232d32","Recent migration":"#3e67b0"}
    for group,key in [("Hunter-gatherer","hg"),("Southern African Bantu","safrica_non_hg"),("Recent migration","recent_migrant")]:
        labels.update({i:group for i in filters[key]})
    residual=pd.read_csv(SUMMARIES/"population-residuals.csv")
    residual["Group"]=residual.popId.map(labels).fillna("Other")
    fig,axs=plt.subplots(2,3,figsize=(12,8),layout="constrained")
    for ax,panel in zip(axs.flat,FIT_PANELS,strict=True):
        d=residual.loc[residual.panel.eq(panel)]
        for name,g in d.groupby("Group"):
            ax.scatter(g.median_distance,g.scaled_MAE,s=20,c=palette[name],alpha=.73,label=name)
        ax.set_title(panel); ax.grid(alpha=.2)
    handles, legend_labels = [], []
    for label,color in palette.items():
        handles.append(plt.Line2D([],[],ls="",marker="o",color=color)); legend_labels.append(label)
    fig.legend(handles,legend_labels,loc="outside lower center",ncol=4,frameon=False)
    fig.supxlabel("Median observed genetic distance to other demes")
    fig.supylabel("Median absolute FEEMS residual / median distance")
    fig.suptitle("Figure S8 · Population summaries of deme-level fit residuals")
    save(fig,"figure-s8")


def africa_and_ascertainment():
    fig,axes=plt.subplots(1,2,figsize=(11,6),layout="constrained",subplot_kw={"projection":CRS})
    for ax,panel,title in zip(axes,("AFR","AFR-exclusions"),("All eligible samples","After regional exclusions"),strict=True):
        fit=load(panel); mesh=map_axis(ax,fit)
        ax.set_title(f"{title} (n={len(fit['rows'])})")
    fig.colorbar(mesh,ax=list(axes),orientation="horizontal",shrink=.65,pad=.02,extend="both",label="log₁₀(relative edge weight)")
    fig.suptitle("Figure S9 · African FEEMS inclusion sensitivity")
    save(fig,"figure-s9")
    asc=("HO-French","HO-Han","HO-Papuan","HO-San")
    if not all((RESULTS/p/"fit.npz").exists() for p in asc):
        return
    fig,axes=plt.subplots(2,4,figsize=(15,7),layout="constrained",subplot_kw={"projection":ccrs.Mollweide(central_longitude=60)})
    for i,mode in enumerate(("migration","diversity")):
        for ax,panel in zip(axes[i],asc,strict=True):
            d=load(panel)
            mesh=map_axis(ax,d,mode,width=.7)
            ax.set_title(f"{panel.removeprefix('HO-')} ({len(d['columns']):,} SNPs)")
        fig.colorbar(mesh,ax=list(axes[i]),orientation="horizontal",shrink=.48,pad=.02,extend="both",
            label="log₁₀(relative migration weight)" if i==0 else "log₁₀(relative within-deme variance parameter)")
    fig.suptitle("Figure S1 · Human Origins ascertainment fits")
    save(fig,"figure-s1")


def table2():
    d=pd.read_csv(SUMMARIES/"panel-summary.csv").set_index("name").loc[list(PANELS)]
    r=pd.read_csv(SUMMARIES/"fit-r2.csv").set_index("panel").loc[list(PANELS)]
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout="constrained")
    k=np.arange(len(d))
    axes[0].plot(k,d.published_FST,"o",c="#76898e",label="Published")
    axes[0].plot(k,d.WC_FST,"d",c=RED,label="Public rerun")
    axes[0].set_ylabel("Global Weir–Cockerham FST")
    axes[1].plot(k,r.constant_FEEMS,"o",c="#76898e",label="Constant FEEMS")
    axes[1].plot(k,r.FEEMS,"d",c=BLUE,label="Spatial FEEMS")
    axes[1].set_ylabel("In-sample deme-pair R²")
    for ax in axes:
        ax.set_xticks(k,d.index)
        ax.grid(axis="y",alpha=.2)
        ax.legend(frameon=False)
    fig.suptitle("Table S2 · Differentiation and FEEMS fit")
    save(fig,"table-s2")


if __name__=="__main__":
    FIGURES.mkdir(exist_ok=True)
    COAST=coast_geometries()
    figures_1_2()
    sensitivity_figures()
    distance_figures()
    language_and_residuals()
    africa_and_ascertainment()
    table2()
