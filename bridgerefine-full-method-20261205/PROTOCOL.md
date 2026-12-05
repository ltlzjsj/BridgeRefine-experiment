# BridgeRefine validation results and protocol

[中文说明](README.md) · [Table 1](tables/table1_native.csv) · [Table 2](tables/table2_translations.csv) · [Figure 1](figures/figure1.png)

The complete algorithm increased patient-mean SSIM from 0.76627 for its frozen SelfRDB input to 0.78685 (paired difference 0.02058, 95% interval 0.01662 to 0.02415). With a six-pixel translation of the prior, SSIM fell to 0.77666. **The same patients informed model selection.** These estimates describe development validation. Independent generalization, diagnostic accuracy and the separate contribution of the gate remain unestablished.

## Data and partition

The 180 paired brain cases are from the public SynthRAD2023 Task 1 training release. The study reverses the challenge direction, predicting T1-weighted MRI from CT. Preprocessing included MRI bias-field correction, intensity enhancement, resizing axial slices to 128 × 128 and scaling to [−1, 1]. The training, validation and study test partitions contained 144, 18 and 18 patients (27,309, 3,473 and 3,415 slices). The study test partition informed earlier development and contributes no scores to this release.

To reproduce the partition from the public task, pass the 180 brain case directory names into the following function. We checked all three sets against the stored study partition. Compare the returned hashes to [split_checks.csv](training/split_checks.csv).

```python
import hashlib
import random

def partition(case_names):
    names = sorted(case_names)
    assert len(names) == len(set(names)) == 180
    random.Random(42).shuffle(names)
    parts = dict(test=names[:18], val=names[18:36], train=names[36:])
    hashes = {
        k: hashlib.sha256(("\n".join(sorted(v)) + "\n").encode("utf-8")).hexdigest()
        for k, v in parts.items()
    }
    return parts, hashes
```

The public score tables use study codes. The pair `(patient, slice)` identifies a slice across methods and conditions. Within-patient slice codes are shuffled. The same 3,473 slices are used in each of ten method–condition combinations. The 34,730 rows represent repeated evaluations. They contain no source case names or filenames. [Cache checks](training/validation_cache_checks.csv) identify the exact validation arrays by shape, type and SHA-256 of the NPY file.

## Models and training

Table 1 covers adapted pix2pix predictions, frozen SelfRDB predictions and the complete BridgeRefine output. The two direct predictions were scored on the same reference slices. SelfRDB supplied the exact inputs to both refiners. The estimates are specific to these implementations and training runs.

At each of four scales the BridgeRefine gate uses CT features, prior features and their absolute difference. Let D be the maximum cosine similarity between the CT feature and the prior at the center or its four axial neighbors, minus the similarity at the center. The prior weight is sigmoid(h − softplus(a) × D), with learned logit h and scalar a. See [selected coefficients](training/gate_coefficients.csv), ordered from finest to coarsest. Concat projects the two concatenated feature maps. Each refiner was trained separately.

Both refiners used seed 42, AdamW, cosine annealing to 0.000001, a 150-epoch budget and patience of 25. The losses were L1, SSIM loss, a two-level Haar detail loss and an AlexNet perceptual loss. Prior degradation began after eight warm-up epochs with probability 0.20 and included blur, local corruption or shifts up to four pixels per axis. [Run settings](training/runs.json) give the effective weights, parameter counts, hardware and hashes of the selected checkpoints.

Selection maximized patient-mean 0.05 × PSNR + SSIM − 1.5 × LPIPS. BridgeRefine was selected at epoch 59 and stopped at 84. Concat was selected at 62 and stopped at 87. The epoch logs include training loss components, validation scores, learning rate, active degradation probability and elapsed seconds. Validation during training used mixed precision. Use the selected checkpoints' separate full-precision evaluation for the manuscript values.

## Metrics and uncertainty

- PSNR is 10 log₁₀(4 / max(MSE, 10⁻¹²)) in dB. SSIM uses an 11 × 11 Gaussian window with σ = 1.5, zero padding, range 2 and constants derived from 0.01 and 0.03. Higher is better for both.
- MAE is on [−1, 1] in normalized intensity units. LPIPS uses AlexNet with the grayscale slice copied into three channels. Lower is better for both.
- Whole-slice scores include background. Each patient contributes the mean over their slices. Tables report the unweighted mean and sample standard deviation (`_sd`) of the 18 patient means.
- Paired differences use the candidate minus the reference for each patient. The 95% percentile interval uses 10,000 paired resamples of 18 patients with replacement, NumPy `default_rng(42)` and the 2.5th and 97.5th percentiles. `improved` counts strict improvements. Intervals are descriptive, pointwise and conditional on the selected runs. They exclude training-seed variation and model-selection uncertainty.

## File guide

| Files | Content |
|---|---|
| [tables/](tables/) | Native and translated results. `paired_native` compares BridgeRefine with each direct prediction. `paired_translations` compares shifted BridgeRefine with its own native output. |
| [data/](data/) | Four image metrics per slice and per patient. Each filename gives the method and, for slice tables, translation magnitude. |
| [figures/](figures/) | Three native 64 × 64 crops per image column, a panel key and the local contrast measurement for panel c. |
| [training/](training/) | Epoch logs, selected checkpoint metadata, learned gate coefficients, partition and validation array checks. |
| [supplement/](supplement/) | All scores for the Concat comparator, boundary comparisons and native SelfRDB measurements. |

For Table 2, only the prior was translated. In validation loader order, directions cycle (+x, −x, +y, −y) within each patient, with replicated borders. Each slice received one direction per distance. `dx` and `dy` retain the signed displacements in model-input pixels. The gate statistics use the finest resolution. `gate_mean` in Table 2 averages the spatial means of the 3,473 slices equally. `gate_between_slice_sd` is their sample SD. `gate_mean_spatial_sd` averages within-slice population SDs.

[Paired comparisons with Concat](supplement/paired_vs_Concat.csv) include absolute metric differences (`raw`) and differences in deterioration from each system's native value (`loss_from_clean`). Negative deterioration differences favor BridgeRefine for every metric. On native inputs the SSIM difference was 0.00009 (−0.00083 to 0.00100). LPIPS was worse by 0.00126 (0.00032 to 0.00208). At six pixels SSIM was higher by 0.00113 (0.00002 to 0.00221). These comparisons involve two complete refiners with different parameter counts.

## Local measurements

The [boundary comparison](supplement/boundary_patients.csv) covers native inputs, a smooth local shift peaking at four pixels and a prior contrast factor of 0.75 about zero. The local shift tapers to zero at radius 48 pixels. The alternate `ssim_01_reflect` uses [0, 1] and OpenCV reflected padding. Its values cannot be pooled with Table 1 SSIM.

Edges were extracted with 3 × 3 Gaussian smoothing (σ = 0.8) and Canny (40, 80, L2 gradient) on the normalized 8-bit slice, then restricted to the central 64 × 64 region. Edge distance averages the two directional mean nearest-edge distances in pixels. Empty reference windows were skipped and empty predicted windows received the diagonal distance. `edge_slices` counts included slices. In [paired boundaries](supplement/paired_boundaries.csv), `change_from_clean` subtracts the native between-method difference and **retains** the metric sign. Smaller edge distances and larger SSIM values favor BridgeRefine.

For the native review, three positions per patient were selected by rounding (n − 1) × 0.45, 0.60 and 0.75 to the nearest zero-based slice index, with half ties rounded up. Normalized cross-correlation searched ±4 pixels in both axes around a central 64 × 64 reference window. The best translation was zero in 53 of 54 windows. The ventricular edge table records signed horizontal prior-minus-reference differences at selected boundaries. Local contrast is disk mean minus annulus mean on [0, 1], with coordinates in the full 128 × 128 slice. Adjacent slice offsets are relative to the selected example. These are exploratory image measurements without independent radiologist review.

## Source images and reuse

Adrian Thummerer, Erik van der Bijl and Matteo Maspero (2023), [SynthRAD2023 Grand Challenge dataset](https://doi.org/10.5281/zenodo.7260705), v0.1, Zenodo. The source images are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See also the [challenge rules](https://synthrad2023.grand-challenge.org/Rules/).

For Figure 1 we processed, resized, cropped, enlarged and labeled the source CT and reference MRI. The right two columns show model-generated images. The white bar in panel c spans ten input pixels. Retain the source attribution and noncommercial restriction when reusing the image panels. The full volumes, predictions, caches, training weights and identifier crosswalk are outside this release.

## Verification

Run `python verify_results.py` with Python and NumPy. It verifies SHA-256 hashes and recomputes patient-level summaries and paired intervals from the released measurements. It does not run image inference or training.
