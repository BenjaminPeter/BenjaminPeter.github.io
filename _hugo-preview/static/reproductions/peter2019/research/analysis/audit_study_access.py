"""Verify local genotype files and annotate the 27 published Table S1 rows."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import tarfile


DATA = Path(__file__).resolve().parents[1] / "data"
DOWNLOADS = DATA / "downloads"
AEA = DOWNLOADS / "aea-public"
PREFIX = AEA / "c1global1nfd_public"
REICH_URL = "https://reich.hms.harvard.edu/sites/reich.hms.harvard.edu/files/inline-files/EuropeFullyPublic.tar_0.gz"
CARDONA_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE55nnn/GSE55586/suppl/GSE55586_CardonaMatrixProcessed.txt.gz"


def read_table(path, delimiter=",", **kwargs):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter, **kwargs))


def records(path):
    with path.open() as stream:
        return [line.split() for line in stream if line.strip()]


def checksum(path, algorithm):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def verify_plink(prefix):
    fam = records(prefix.with_suffix(".fam"))
    bim = records(prefix.with_suffix(".bim"))
    assert all(len(row) == 6 for row in fam)
    assert all(len(row) == 6 for row in bim)
    bed = prefix.with_suffix(".bed")
    with bed.open("rb") as stream:
        assert stream.read(3) == b"\x6c\x1b\x01", bed
    assert bed.stat().st_size == 3 + ((len(fam) + 3) // 4) * len(bim), bed
    return fam, len(bim)


def write_table(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    inventory = []

    def record(path, url, note):
        inventory.append(dict(file=path.relative_to(DATA.parent).as_posix(), bytes=path.stat().st_size,
                              sha256=checksum(path, "sha256"), source_url=url, verification=note))

    metadata = read_table(PREFIX.with_suffix(".indiv_meta"), " ", skipinitialspace=True)
    fam, n_markers = verify_plink(PREFIX)
    assert (len(metadata), len(fam), n_markers) == (4070, 4070, 19954)
    assert len({(row[0], row[1]) for row in fam}) == 4070
    assert len({row[1] for row in fam}) == 4070
    assert [row["IID"] for row in metadata] == [row[1] for row in fam]
    fid_mismatches = sum(row["FID"] != plink[0] for row, plink in zip(metadata, fam, strict=True))
    assert fid_mismatches == 10
    print("AEA individual IDs match in order. 10 family labels differ.")
    assert len(records(PREFIX.with_suffix(".coord"))) == 4070
    deposit = json.loads((AEA / "zenodo-record.json").read_text())
    for file in deposit["files"]:
        path = AEA / file["key"]
        assert path.stat().st_size == file["size"]
        assert "md5:" + checksum(path, "md5") == file["checksum"]
        record(path, file["links"]["self"], "Matches deposit byte count and MD5")

    counts = Counter(row["wasDerivedFrom"] for row in metadata)
    sample_ids = defaultdict(set)
    for row in metadata:
        sample_ids[row["wasDerivedFrom"]].add(row["originalID"])

    sources = read_table(DATA / "study-sources.tsv", "\t")
    by_code = {row["abbreviation"]: row for row in sources}
    published = read_table(DATA / "studies.csv")
    assert len(by_code) == len(published) == 27
    assert set(counts) == {row["public_aea_label"] for row in sources if row["public_aea_label"]}
    audits = []
    with (DATA / "ebc-sources.tsv").open() as stream:
        for code, remote_prefix in csv.reader(stream, delimiter="\t"):
            stem = DOWNLOADS / "ebc" / code
            fam, markers = verify_plink(stem)
            ids = sample_ids[by_code[code]["public_aea_label"]]
            matching = len(ids & {row[1] for row in fam})
            assert matching == len(ids) == counts[by_code[code]["public_aea_label"]]
            audits.append(dict(abbreviation=code, downloaded_individuals=len(fam),
                               downloaded_snps=markers, public_aea_matching_ids=matching))
            for ext in (".bed", ".bim", ".fam"):
                record(stem.with_suffix(ext), f"https://evolbio.ut.ee/{remote_prefix}{ext}",
                       f"PLINK dimensions validated, {matching} exact AEA ID matches")

    reich = DOWNLOADS / "originals/L14-EuropeFullyPublic.tar.gz"
    with tarfile.open(reich, "r|gz") as archive:
        names = {member.name for member in archive}
    for extension in ("geno", "snp", "ind"):
        assert f"EuropeFullyPublic/vdata.{extension}" in names
    record(reich, REICH_URL, "Readable tar archive including the three public vdata EIGENSTRAT files")
    cardona = DOWNLOADS / "originals/C14-processed.txt.gz"
    if cardona.is_file():
        with gzip.open(cardona, "rb") as stream:
            header = stream.readline().decode().rstrip().split("\t")
            geo_ids = {field.removesuffix(".GType") for field in header if field.endswith(".GType")}
            assert len(geo_ids) == 218
            cardona_ids = sample_ids[by_code["C14"]["public_aea_label"]]
            assert not geo_ids.intersection(cardona_ids)
            while stream.read(32 * 1024**2):
                pass
        record(cardona, CARDONA_URL, "Gzip CRC verified and genotype matrix tabular header inspected")
        by_code["C14"]["access_status"] = "Source release downloaded"
        by_code["C14"]["evidence"] = ("The GEO matrix contains genotype calls in 218 labeled columns. "
                                      "The labels have no exact matches with the 192 public AEA original IDs. "
                                      "A sample crosswalk is needed to verify coverage of the Biocentre release.")

    assert len(counts) == 21 and sum(counts.values()) == 4070
    annotated = []
    for study in published:
        source = by_code[study["abbreviation"]]
        annotated.append({**study, "public_aea_individuals": counts[source["public_aea_label"]],
                          "status": source["access_status"], "evidence": source["evidence"],
                          "source_label": source["source_label"], "source_url": source["source_url"]})
    write_table(DATA / "studies-access.csv", annotated)
    write_table(DATA / "verified-downloads.csv", inventory)
    write_table(DATA / "ebc-id-matches.csv", audits)
    print(f"{len(annotated)} studies, {len(counts)} in the 4,070-person public AEA subset")
    print(f"{len(audits)} Estonian Biocentre releases and {len(inventory)} verified files")


if __name__ == "__main__":
    main()
