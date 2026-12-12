# NeighGate · 2026-12-12

**基于邻域匹配门控精炼的两阶段脑部 CT 到 MRI 合成方法**

*NeighGate: Two-Stage Brain CT-to-MRI Synthesis with Neighborhood-Matched Gated Refinement*

[中文初稿](manuscript/The_Visual_Computer_NeighGate_ZH.docx) · [English manuscript](manuscript/The_Visual_Computer_NeighGate.docx) · [作者原稿表 1](tables/manuscript_table1.csv) · [作者原稿表 2](tables/manuscript_table2.csv)

## 内部测试结果

| 第一阶段先验 | 原始 SSIM | 同条件拼接 SSIM | NeighGate SSIM | NeighGate 相对原始先验的 PSNR 增量 |
|---|---:|---:|---:|---:|
| GAN | 0.77827 | 0.79464 | 0.79560 | +0.718 dB |
| BBDM | 0.77062 | 0.79862 | 0.79834 | +1.704 dB |
| SelfRDB | 0.77983 | 0.80004 | 0.80002 | +1.091 dB |

对每种先验分别训练 NeighGate 和同条件拼接模型。三个先验下，18 位内部测试患者经门控精炼后的 SSIM 和 PSNR 均提高，MAE 均降低。相对拼接，三组 SSIM 均值差的绝对值均小于 0.001。LPIPS 在 BBDM 和 SelfRDB 上优于原始先验，GAN 上平均值略高。[全精度测试均值和标准差](tables/test_means.csv) · [患者配对差值、95% 区间、改善人数和双侧检验](tables/test_paired.csv)

## 实验记录

| 内容 | 文件 | 覆盖范围 |
|---|---|---|
| 常规输入 | [验证汇总](tables/val_means.csv)、[验证配对](tables/val_paired.csv)、[测试汇总](tables/test_means.csv)、[测试配对](tables/test_paired.csv) | 每个划分含 3 种先验 × 3 种方法，指标为 SSIM、PSNR、MAE、LPIPS |
| 常规评估明细 | [验证集](native/val/)、[内部测试集](native/test/) | 每个组合含逐切片 CSV、逐患者 CSV 和评估报告。先在患者内平均切片，再给患者等权重 |
| 人工错位评估 | [完整汇总](tables/shift_summary.csv)、[配对比较](tables/paired_shifts.csv)、[逐模型及逐患者结果](translations/val/) | 3 种先验 × 2 种精炼方法 × 4 档平移，包含未扰动基准。各模型目录提供评估脚本输出的逐患者与汇总结果 |
| 精炼器训练 | [6 次训练的最佳轮次、停止轮次和检查点哈希](training/runs.csv)、[逐轮记录和完整运行配置](training/)、[门控系数](training/gate_coefficients.csv) | 每种先验分别保存门控和拼接模型；配置中的路径相对于原实验工作区 |
| 数据与采样协议 | [患者划分核对](protocol/split_checks.csv)、[实验编号](protocol/experiment_ids.csv)、[输入缓存配置](protocol/data_manifest_reference_bbdm.json)、[参考 BBDM 采样记录](protocol/reference_bbdm/)、[本次追加错位实验配置](protocol/shift_request.json) | BBDM 主结果使用配置中的 `reference_bbdm` 先验和 200 步采样。GPU、随机种子、缓存哈希随记录提供 |
| 病例图 | [图 1](figures/figure1.png)、[图中切片](figures/figure1_panels.csv)、[图 1c 灰度测量](figures/figure1c_contrast.csv) | 沿用开发验证病例，图中方法名更新为 NeighGate |

训练、验证、内部测试分别为 144、18、18 位患者，对应 27,309、3,473、3,415 张切片。原测试划分曾被早期开发参考，本版据此报告内部测试结果。人工错位评估在验证集进行。预测质量的优选方向为 SSIM、PSNR 升高和 MAE、LPIPS 降低。

先验平移取 0、2、4、6 个输入像素，同一患者内逐切片轮换四个轴向方向，固定 CT 与参考 MRI。配对文件中 `raw` 为门控减拼接的指标差，`loss_from_clean` 为两个模型各自相对其零偏移基准的退化量之差，负值表示门控下降较少。6 像素时，SSIM 退化量之差在 BBDM、SelfRDB、GAN 上分别为 −0.00231、−0.00104、+0.00245。区间以患者为单位做 10,000 次配对自助重采样。

各方法用同一套患者和切片代号配对。验证集沿用 12 月 5 日发布的代号，内部测试采用另一组代号。切片代号与解剖顺序无关。原实验编号保留在配置和评估报告中，`gate` 对应 NeighGate，`concat` 对应同条件拼接，`prior` 对应第一阶段输出。先前已归档的 SelfRDB 专项逐层平移与局部边界资料仍可在[上期发布](../bridgerefine-full-method-20261205/)中查阅。

病例图使用 SynthRAD2023 v0.1（Adrian Thummerer、Erik van der Bijl、Matteo Maspero，2023）。图中源 CT 和参考 MRI 经预处理、裁切、放大和标注，另两列为模型输出。复用病例图请保留来源署名和非商业使用条件。[数据来源](https://doi.org/10.5281/zenodo.7260705) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)

本目录的 [SHA-256 清单](SHA256SUMS)可用于核对稿件、数据表、配置和病例图。公开明细使用匿名代号，原始扫描、缓存数组及模型权重另行管理。
