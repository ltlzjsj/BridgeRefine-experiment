"""Verify this release and reproduce its paired statistics using Python and NumPy."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
METRICS = ("ssim", "psnr", "mae", "lpips")
PATIENTS = [f"V{i:02}" for i in range(1, 19)]
SHIFTS = (0, 2, 4, 6)
DRAW = np.random.default_rng(42).integers(18, size=(10000, 18))


def read(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(a, b):
    np.testing.assert_allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float),
                               rtol=0, atol=1e-10, equal_nan=False)


def paired(delta, higher):
    lo, hi = np.quantile(delta[DRAW].mean(axis=1), [0.025, 0.975])
    return dict(patients=18, mean_delta=float(delta.mean()), ci95_low=float(lo),
                ci95_high=float(hi), improved=int((delta > 0 if higher else delta < 0).sum()))


def contrast_rows(values):
    for ref in ("SelfRDB", "pix2pix", "BridgeRefine", "Concat"):
        shifts = SHIFTS if ref == "Concat" else SHIFTS[1:] if ref == "BridgeRefine" else (0,)
        for shift in shifts:
            ref_shift = shift if ref == "Concat" else 0
            for j, metric in enumerate(METRICS):
                higher = metric in ("ssim", "psnr")
                diff = values["BridgeRefine", shift][:, j] - values[ref, ref_shift][:, j]
                endpoints = {"raw": diff}
                if ref == "Concat" and shift:
                    clean = values["BridgeRefine", 0][:, j] - values[ref, 0][:, j]
                    endpoints["loss_from_clean"] = (clean - diff) if higher else (diff - clean)
                for endpoint, delta in endpoints.items():
                    yield dict(candidate="BridgeRefine", shift_px=shift, reference=ref,
                               reference_shift_px=ref_shift, endpoint=endpoint, metric=metric,
                               **paired(delta, higher and endpoint == "raw"))


def audit_checksums():
    entries = (ROOT / "SHA256SUMS").read_text().splitlines()
    for line in entries:
        expected, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if ROOT not in path.parents or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Checksum failed for {name}")
    print(f"Verified {len(entries)} checksums")


def patient_arrays():
    values = {}
    common = None
    for model in ("pix2pix", "SelfRDB", "BridgeRefine", "Concat"):
        folder = "supplement" if model == "Concat" else "data"
        rows = read(f"{folder}/{model}_patients.csv")
        for shift in SHIFTS if model in ("BridgeRefine", "Concat") else (0,):
            slices = read(f"{folder}/{model}_{shift}px_slices.csv")
            keys = [(r["patient"], r["slice"]) for r in slices]
            assert len(set(keys)) == len(keys) == 3473
            if common is None:
                common = keys
            assert keys == common and set(k[0] for k in keys) == set(PATIENTS)
            array = np.array([[float(r[k]) for k in METRICS] for r in slices])
            assert np.isfinite(array).all()
            sub = [r for r in rows if int(r["shift_px"]) == shift]
            assert [r["patient"] for r in sub] == PATIENTS
            result = np.array([[float(r[k]) for k in METRICS] for r in sub])
            for i, r in enumerate(sub):
                mask = np.array([k[0] == r["patient"] for k in keys])
                assert mask.sum() == int(r["slices"])
                check(result[i], array[mask].mean(0))
            values[model, shift] = result
            if shift:
                disp = [(int(r["dx"]), int(r["dy"])) for r in slices]
                assert set(disp) == {(shift, 0), (-shift, 0), (0, shift), (0, -shift)}
                if model == "Concat":
                    other = read(f"data/BridgeRefine_{shift}px_slices.csv")
                    assert disp == [(int(r["dx"]), int(r["dy"])) for r in other]
            if model == "BridgeRefine":
                g = np.array([float(r["gate_mean"]) for r in slices])
                h = np.array([float(r["gate_spatial_sd"]) for r in slices])
                assert np.all((g >= 0) & (g <= 1)) and np.all(h >= 0)
                tab = next(r for r in read("tables/table2_translations.csv")
                           if int(r["shift_px"]) == shift)
                check([g.mean(), g.std(ddof=1), h.mean()],
                      [tab["gate_mean"], tab["gate_between_slice_sd"], tab["gate_mean_spatial_sd"]])
    return values


def audit_tables(values):
    for name, count in [("tables/table1_native.csv", 3), ("tables/table2_translations.csv", 4),
                        ("supplement/Concat_summary.csv", 4)]:
        rows = read(name)
        assert len(rows) == count
        for r in rows:
            assert int(r["patients"]) == 18 and int(r["slices"]) == 3473
            v = values[r["method"], int(r["shift_px"])]
            for j, metric in enumerate(METRICS):
                check([r[metric], r[metric + "_sd"]], [v[:, j].mean(), v[:, j].std(ddof=1)])
    rows = read("tables/paired_native.csv") + read("tables/paired_translations.csv")
    rows += read("supplement/paired_vs_Concat.csv")
    expected = list(contrast_rows(values))
    assert len(rows) == len(expected) == 48
    for r, e in zip(rows, expected):
        for k, v in e.items():
            if isinstance(v, str):
                assert r[k] == v
            else:
                check(r[k], v)
    print("Verified 34,730 slice scores, 180 patient means and 48 paired intervals")


def audit_supplement():
    rows = read("supplement/boundary_patients.csv")
    index = {(r["method"], r["condition"], r["patient"]): r for r in rows}
    assert len(rows) == len(index) == 108
    def diff(condition, metric):
        return np.array([float(index["BridgeRefine", condition, p][metric]) -
                         float(index["Concat", condition, p][metric]) for p in PATIENTS])
    rows = read("supplement/paired_boundaries.csv")
    assert len(rows) == 10
    for r in rows:
        d = diff(r["condition"], r["metric"])
        if r["endpoint"] == "change_from_clean":
            d -= diff("clean", r["metric"])
        res = paired(d, r["metric"] == "ssim_01_reflect")
        for k in ("patients", "mean_delta", "ci95_low", "ci95_high"):
            check(r[k], res[k])
    for model, cfg in json.loads((ROOT / "training/runs.json").read_text()).items():
        epochs = read(f"training/{model}_history.csv")
        assert [int(r["epoch"]) for r in epochs] == list(range(1, cfg["last_epoch"] + 1))
        best = max(epochs, key=lambda r: float(r["val_composite_score"]))
        assert int(best["epoch"]) == cfg["selected_epoch"]
    review = read("supplement/native_central_translation.csv")
    assert len(review) == 54 and sum(r["dx"] == r["dy"] == "0" for r in review) == 53
    print("Verified 10 boundary intervals, training selections and native review counts")


if __name__ == "__main__":
    audit_checksums()
    audit_tables(patient_arrays())
    audit_supplement()
