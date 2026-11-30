# BridgeRefine v2 experiment results

Updated: 2026-11-30 Asia/Taipei

This directory contains result files only. Model checkpoints, prediction
arrays, raw CT/MRI images, image caches and source code are excluded.

## Main comparison

| Experiment | PSNR | SSIM | MAE | LPIPS |
|---|---:|---:|---:|---:|
| P1 GAN Concat | 20.1118 | 0.7957 | 0.0928 | 0.0920 |
| P1 GAN Ours | 20.2387 | 0.7942 | 0.0910 | 0.1037 |
| P2 BBDM Concat | 20.2231 | 0.7961 | 0.0909 | 0.1036 |
| P2 BBDM Ours | 20.3545 | 0.7929 | 0.0915 | 0.1103 |
| P3 SelfRDB Concat | 20.2488 | 0.8004 | 0.0892 | 0.0944 |
| P3 SelfRDB Ours | 20.4412 | 0.7994 | 0.0903 | 0.1070 |

Statistics are patient-level means over 18 patients and 3,415 test slices.
MAE is normalized image error and is dimensionless.

## Paired Wilcoxon results

### GAN prior

- PSNR: +0.1270, 18/18 patients improved, p=0.0000076 (`***`)
- SSIM: -0.00150, 4/18 improved, p=0.00475 (`**`)
- MAE: -0.00182, 17/18 improved, p=0.0000153 (`***`)
- LPIPS: +0.01168, 0/18 improved, p=0.0000076 (`***`)

### BBDM prior

- PSNR: +0.1315, 12/18 patients improved, p=0.0342 (`*`)
- SSIM: -0.00325, 6/18 improved, p=0.1187 (`ns`)
- MAE: +0.00058, 9/18 improved, p=0.8317 (`ns`)
- LPIPS: +0.00676, 2/18 improved, p=0.0000381 (`***`)

### Official SelfRDB prior

- PSNR: +0.1925, 18/18 patients improved, p=0.0000076 (`***`)
- SSIM: -0.000999, 4/18 improved, p=0.0665 (`ns`)
- MAE: +0.00106, 3/18 improved, p=0.000534 (`***`)
- LPIPS: +0.01264, 0/18 improved, p=0.0000076 (`***`)

## Ablation

| Experiment | PSNR | SSIM | MAE | LPIPS |
|---|---:|---:|---:|---:|
| A0 Prior Only | 19.1946 | 0.7798 | 0.1001 | 0.0846 |
| A1 No Bypass | 19.9224 | 0.7896 | 0.0931 | 0.1018 |
| A2 Base Concat | 20.2488 | 0.8004 | 0.0892 | 0.0944 |
| A3 RGM No Diff | 20.3863 | 0.7989 | 0.0892 | 0.0957 |
| A4 RGM Only | 20.3343 | 0.8002 | 0.0898 | 0.0972 |
| A5 RGM + Wavelet, No PDA | 20.3817 | 0.8007 | 0.0883 | 0.1010 |
| A6 Full | 20.4412 | 0.7994 | 0.0903 | 0.1070 |

## Included files

- `tables/main_table.csv`
- `tables/ablation_table.csv`
- `tables/final_experiment_summary.json`
- `experiments/<id>/summary.json`
- `experiments/<id>/metrics_per_patient.csv`
- `experiments/<id>/metrics_per_slice.csv`
- `experiments/<id>/history.csv` for trainable experiments
- `paired_statistics/` for GAN, BBDM and Official SelfRDB comparisons

The Full model improves PSNR over the matched Concat baseline for all three
priors, but does not improve SSIM or LPIPS in this run.
