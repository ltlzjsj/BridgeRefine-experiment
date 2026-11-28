# Remote experiment result artifacts

Uploaded: 2026-11-28 Asia/Taipei

This directory contains the result files available from the earlier remote
BridgeRefine experiments. It intentionally excludes model checkpoints,
prediction arrays, raw patient images, training caches and source code.

## Included

- `final_paper/`: final tables, result figures, JSON summaries and result notes
- `handoff_v2/`: patient metrics, paired statistics, efficiency records and
  figure source data
- `paper_data_pack/`: tables and structured results from the paper handoff
- `supplement_results/`: supplementary metrics, manifests and experiment logs
- `final_paper_light/`: compact final tables and result figures

The previously uploaded `experiment-results-2026-11-08/` remains the detailed
E01-E17 numerical result export.

## Excluded

- `.pt`, `.ckpt` and other model weights
- `.npy` prediction arrays and image caches
- raw CT/MRI files and per-patient slice images
- `.py`, `.ps1` and other experiment code
- TIFF source images where a PDF/PNG/SVG result version is available
