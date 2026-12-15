# BridgeRefine experiments

## NeighGate 门控精炼补充结果 · 2026-12-15

[结果总览](neighgate-results-20261215/) · [内部测试与验证集的门控和拼接配对汇总](neighgate-results-20261215/comparisons/gate_vs_concat_patient_average.csv) · [局部误差与单阶段对照](neighgate-results-20261215/validation/means.csv) · [人工平移分析](neighgate-results-20261215/shifts/validation_paired_ssim.csv) · [复核脚本](neighgate-results-20261215/verify.py)

补充 GAN、BBDM 和 SelfRDB 三种先验的门控评估、分中心描述、推理耗时及逐患者统计。分中心结果来自原 18 人验证集。12 月 12 日发布的权重摘要、实测数据和稿件保持原样。

## NeighGate 中英文初稿与最终实验 · 2026-12-12

[中文 Word 初稿](neighgate-results-20261212/manuscript/The_Visual_Computer_NeighGate_ZH.docx) · [English Word manuscript](neighgate-results-20261212/manuscript/The_Visual_Computer_NeighGate.docx) · [结果目录与数据说明](neighgate-results-20261212/)

本版使用论文新名称 NeighGate，报告 GAN、BBDM 和 SelfRDB 三种先验的内部测试、同条件拼接对照及验证集错位实验。[内部测试主表](neighgate-results-20261212/tables/test_means.csv) · [错位配对统计](neighgate-results-20261212/tables/paired_shifts.csv)

## 脑部 CT 到 MRI 合成 · 2026-12-05

[论文实验结果与中文说明](bridgerefine-full-method-20261205/) · [English results and protocol](bridgerefine-full-method-20261205/PROTOCOL.md)

本版采用冻结的 SelfRDB 先验和 BridgeRefine 两阶段精炼。主表、病例图和配对统计均基于参与模型选择的 18 位验证患者。早期目录保留原貌，各批次的模型、划分用途和指标计算方式可能不同。

## Earlier experiments

- [2026-11-30](bridgerefine-v2-results-20261130/)
- [2026-11-28](remote-experiment-results-20261128/)
- [2026-11-08](experiment-results-2026-11-08/)
