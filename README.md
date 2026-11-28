# BridgeRefine previous experiment results

This repository archives the BridgeRefine experiment results produced before
the `bridgerefine_codex_rtx_5060_laptop.md` reliability-gated refiner revision.
The archived results are retained for traceability and must not be presented as
results from the newer RGM, Haar-wavelet and PDA protocol.

## Contents

- `experiment-results-2026-11-08/`: browsable experiment results, training
  logs, audits, metrics, statistics and reproduction scripts.
- `BridgeRefine_previous_experiment_results_20261108.zip`: the same snapshot as
  a single downloadable archive.
- `experiment-results-2026-11-08/STATUS.md`: experiment-by-experiment status
  and interpretation.
- `experiment-results-2026-11-08/results/`: E01-E17 numerical results.
- `experiment-results-2026-11-08/cv_strict/`: strict five-fold summaries.
- `experiment-results-2026-11-08/reproduction/`: compatibility files used for
  the Official SelfRDB runs on Windows.

## Main recorded findings

- Official SelfRDB prior plus refiner, three-seed mean SSIM: `0.8368`.
- Conditional GAN prior plus refiner, three-seed mean SSIM: `0.8348`.
- Official SelfRDB versus strong CT-only, seed 42: `+0.01056` SSIM,
  16/18 patients improved, Wilcoxon `p=0.000145`.
- Strict five-fold mean SSIM over 180 patients:
  - local bridge prior plus refiner: `0.8059`;
  - deterministic regressor prior plus refiner: `0.8125`;
  - CT-only: `0.7978`.

All image-quality summaries use the patient as the statistical unit after
averaging slices within each patient.

## Excluded large artifacts

Per-slice prediction arrays, model checkpoints, raw CT/MRI caches and source
images are intentionally excluded from this compact results repository.
Checkpoint paths and provenance are recorded in the experiment audit files.

## Archive checksum

```text
6cf0f14769dc7bade23a0397d1e8731744f690ba5cc4d1add31726b08dd5e177  BridgeRefine_previous_experiment_results_20261108.zip
```

See `experiment-results-2026-11-08/SHA256SUMS.txt` for the checksums of files
inside the original archive.
