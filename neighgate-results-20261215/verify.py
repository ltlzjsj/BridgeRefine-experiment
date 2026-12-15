"""Check the NeighGate supplement using only public CSVs and NumPy."""
import csv
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "neighgate-results-20261212"
PRIORS = ("GAN", "BBDM", "SelfRDB")
COMMON = ("ssim", "psnr", "mae", "lpips")
HIGH = ("ssim", "psnr", "interior_ssim")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index(rows):
    by_id = {r["patient_id"]: r for r in rows}
    assert len(by_id) == len(rows) == 18
    return by_id


def differences(a, b, metric):
    assert a.keys() == b.keys()
    return np.array([float(a[i][metric]) - float(b[i][metric]) for i in sorted(a)])


def interval(d, seed):
    assert d.shape == (18,) and np.isfinite(d).all()
    sample = np.random.default_rng(seed).integers(0, 18, (10000, 18))
    return np.quantile(d[sample].mean(axis=1), [.025, .975])


def summarize(d, key):
    low, high = interval(d, 20261215)
    return dict(patients=18, mean_delta=d.mean(), ci95_low=low, ci95_high=high,
                improved=int(np.sum(d > 0 if key in HIGH else d < 0)))


def summaries():
    meta = read(BASE / "training/runs.csv")
    tags = {r["prior"]: r["experiment"] for r in meta if r["method"] == "gate"}
    means = read(HERE / "validation/means.csv")
    metrics = tuple(k for k in means[0] if k not in ("model", "profile", "epoch"))
    data = read(HERE / "validation/per_patient.csv")
    patients = {r["model"]: index([p for p in data if p["model"] == r["model"]]) for r in means}
    assert len(patients) == 6 and len(data) == 108 and len(metrics) == 13
    for row in means:
        a = patients[row["model"]]
        for key in metrics:
            assert abs(np.mean([float(x[key]) for x in a.values()]) - float(row[key])) < 1e-10
    # The archived comparison uses S4 minus NeighGate, with the original seed.
    source = read(HERE / "validation/s4_vs_gate.csv")
    assert len(source) == 39
    for row in source:
        k = row["metric"]
        d = differences(patients[row["candidate"]], patients[row["baseline"]], k)
        lo, hi = interval(d, 42)
        assert abs(d.mean() - float(row["mean_delta"])) < 1e-10
        assert abs(lo - float(row["ci95_low"])) < 1e-10
        assert abs(hi - float(row["ci95_high"])) < 1e-10
        assert int(row["improved"]) == np.sum(d > 0 if k in HIGH else d < 0)
    # For the summaries below, positive differences mean larger gated values.
    ct, pooled = [], []
    for split in ("val", "test"):
        per_prior = {}
        for prior in PRIORS:
            folder = BASE / "native" / split / prior
            gate = index(read(folder / "gate/metrics_per_patient.csv"))
            concat = index(read(folder / "concat/metrics_per_patient.csv"))
            per_prior[prior] = {k: differences(gate, concat, k) for k in COMMON}
            if split == "val":
                group = patients[tags[prior]]
                for k in COMMON:
                    assert np.max(np.abs(differences(group, gate, k))) < 1e-10
                for control in ("C0_v3_ct_only", "S2_v4_single_matched"):
                    for k in metrics:
                        d = differences(group, patients[control], k)
                        ct.append(dict(prior=prior, candidate=tags[prior], baseline=control,
                                       metric=k, **summarize(d, k)))
        for k in COMMON:
            # Average the three outcomes within each person before resampling.
            d = np.mean([per_prior[p][k] for p in PRIORS], axis=0)
            pooled.append(dict(split=split, candidate="gate", baseline="concat",
                               metric=k, **summarize(d, k)))
    return {"gate_vs_ct_only_val.csv": ct, "gate_vs_concat_patient_average.csv": pooled}


def check_translations():
    rows = read(HERE / "shifts/validation_paired_ssim.csv")
    assert len(rows) == 36
    conditions = ["clean"] + [f"balanced_shift_{n}px" for n in (2, 4, 6)]
    kept, effects = {}, []
    for prior in PRIORS:
        samples = []
        for method in ("gate", "concat"):
            data = read(BASE / "translations/val" / prior / method / "stress_patients.csv")
            arrays = []
            for condition in conditions:
                a = index([r for r in data if r["condition"] == condition])
                arrays.append([float(a[i]["ssim"]) for i in sorted(a)])
            samples.append(np.array(arrays).T)
        diff = samples[0] - samples[1]
        kept[prior] = diff[:, 1:] - diff[:, :1]
        effects.extend([(prior, diff[:, 1:]), (prior, kept[prior])])
    for a, b in (("BBDM", "GAN"), ("SelfRDB", "GAN"), ("BBDM", "SelfRDB")):
        effects.append((a + " 减 " + b, kept[a] - kept[b]))
    for j, (label, matrix) in enumerate(effects):
        for i, d in enumerate([*matrix.T, matrix.mean(axis=1)]):
            name, _, shift, n, count, avg, low, high = rows[4*j+i].values()
            assert name == label and shift == ("2", "4", "6", "2/4/6 等权平均")[i]
            assert int(n) == 18 and int(count) == (d > 0).sum()
            target = [d.mean(), *interval(d, 20261212)]
            np.testing.assert_allclose([float(avg), float(low), float(high)], target, rtol=0, atol=5.1e-9)


if __name__ == "__main__":
    for filename, expected in summaries().items():
        recorded = read(HERE / "comparisons" / filename)
        assert len(recorded) == len(expected)
        for row, ref in zip(recorded, expected):
            for k, v in ref.items():
                if isinstance(v, str):
                    assert v == row[k]
                else:
                    assert abs(float(row[k]) - v) < 1e-10
    check_translations()
    print("OK: patient means, paired differences and bootstrap intervals, including shifts.")
