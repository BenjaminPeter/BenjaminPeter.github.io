"""Refit ascertainment panels for the public AEA samples matched to Human Origins."""
import argparse
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon

from rerun import PREFIX, ROOT, load_data, save_fit

PANELS = {"French":1,"Han":2,"Papuan":3,"San":4}


def samples(path):
    with path.open() as stream:
        return [row.split()[0] for row in stream if row.strip()]


def packed_dosages(stem, individual_index):
    geno = stem.with_suffix(".geno")
    with geno.open("rb") as stream:
        header=stream.read(48).split(b"\0",1)[0].split()
    assert header[0]==b"GENO"
    n_indiv,n_snps=map(int,header[1:3])
    width=max(48,(n_indiv+3)//4)
    assert geno.stat().st_size==(n_snps+1)*width
    assert len(samples(stem.with_suffix(".ind")))==n_indiv
    with stem.with_suffix(".snp").open() as stream:
        assert sum(1 for row in stream if row.strip())==n_snps
    mmap=np.memmap(geno,dtype="uint8",mode="r",offset=width,shape=(n_snps,width))
    dosages=np.empty((n_snps,len(individual_index)),dtype=np.float32)
    shifts=6-2*(individual_index%4)
    for start in range(0,n_snps,2048):
        end=min(start+2048,n_snps)
        raw=(mmap[start:end,individual_index//4]>>shifts)&3
        dosages[start:end]=np.where(raw==3,np.nan,raw)
    return dosages.T


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel",choices=PANELS)
    parser.add_argument("--archives",type=Path,required=True,help="Extracted EuropeFullyPublic directory")
    parser.add_argument("--mesh",type=Path,required=True)
    args=parser.parse_args()
    ind_files=[args.archives/f"panel{i}/vdata.ind" for i in PANELS.values()]
    common=set.intersection(*(set(samples(path)) for path in ind_files))
    _,meta,coords=load_data()
    match=meta.wasDerivedFrom.eq("Lazaridis et al 2014") & meta.originalID.isin(common)
    rows=np.flatnonzero(match)
    assert len(rows)==1287 and meta.originalID.iloc[rows].is_unique
    stem=args.archives/f"panel{PANELS[args.panel]}/vdata"
    index={name:i for i,name in enumerate(samples(stem.with_suffix(".ind")))}
    raw=packed_dosages(stem,np.array([index[name] for name in meta.originalID.iloc[rows]]))
    observed=np.isfinite(raw).sum(axis=0)
    sums=np.nansum(raw,axis=0)
    variants=np.flatnonzero((observed >= len(rows)*.99)&(sums>0)&(sums<2*observed))
    n_raw=raw.shape[1]
    raw=raw[:,variants]
    missing=float(np.isnan(raw).mean())
    means=sums[variants]/observed[variants]
    dosage=np.where(np.isnan(raw),means,raw)
    del raw
    boundary=Polygon(np.loadtxt(PREFIX.with_suffix(".outer")))
    save_fit("HO-"+args.panel,rows,variants,dosage,coords[rows],
             args.mesh/"grid_500.shp",boundary,3.,15000,
             {"missing_fraction_preimputation":missing,"total_Human_Origins_variants":n_raw,
              "distinct_coordinates":len(np.unique(coords[rows],axis=0)),
              "genotype_source":"Lazaridis EuropeFullyPublic panel-specific packed EIGENSTRAT"})


if __name__=="__main__":
    main()
