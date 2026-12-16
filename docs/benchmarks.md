# 性能实测与对照

[返回首页](../README.md) · [CPU 样本](../data/cpu-samples.csv) · [GPU 采样](../data/gpu-telemetry.csv)

在仓库根目录运行 `python3 tools/summary.py` 即可复算各组 CPU 中位数、GPU 最高频率及温度。只需 Python 标准库。

## GPU · 本机实测

Ubuntu 26.04 ARM64，Adreno 830，Mesa Turnip。桌面空闲时观察到 160 MHz，加载测试时可以升至 1,100 MHz。下表数据对应测试进程的完整存活时间，包含初始化或上传阶段。采样间隔约 0.25 秒，满频样本数不能直接当作 GPU 利用率。

| 数据标识 | 测试 | 结果 | 1,100 MHz 样本 | 芯片传感器峰值 |
| --- | --- | --- | ---: | ---: |
| vk6 | Geekbench 6.7.1 Preview Vulkan | [11,150 分](https://browser.geekbench.com/v6/compute/7017644) | 333 / 496 | 81.4 °C |
| fm2 | FurMark 2.11.0.4 Vulkan，1280 × 720，关闭抗锯齿 | 约 85 秒，平均约 32 FPS | 353 / 354 | 86.9 °C |
| fm1080 | FurMark Vulkan，1920 × 1080 | 外部温度监测中止，未计分 | 240 / 242 | 91.5 °C |

720p 是日志中确认的实际分辨率。1080p 未完成，不能作为成绩使用。温度取各 GPU 传感器的最高读数，不能代表外壳温度。测试时接有 USB 供电，未测量可靠的整机功耗。

三条同型号 Android 17 的 Geekbench 6.7.1 Vulkan 记录为 [24,406](https://browser.geekbench.com/v6/compute/7009444)、[24,432](https://browser.geekbench.com/v6/compute/6988031)、[25,458](https://browser.geekbench.com/v6/compute/6995112)。本机 Vulkan 得分约为这三个样本中位数的 **45.6%**。该比例只反映这组计算任务，不能换算成游戏帧率，也不能单凭它判定驱动损失。

## CPU · 公开样本

以下是 Geekbench Browser 上 56 条 Geekbench 6.7.1 记录，来源逐条列在 CSV 内。没有在这台平板上运行 CPU 跑分。两列分别计算中位数。

| 设备与系统 | 样本数 | 单核 | 多核 |
| --- | ---: | ---: | ---: |
| Xiaomi Pad 8 Pro · Ubuntu 26.04 Preview | 8 | 2,959.5 | 9,622 |
| Xiaomi Pad 8 Pro · Android 17 | 12 | 2,955.5 | 9,279.5 |
| MacBook Air M1 | 12 | 2,370.5 | 8,452.5 |
| MacBook Air M2 | 12 | 2,629.5 | 10,009 |
| MacBook Air M3 | 12 | 3,022.5 | 11,774.5 |

本组样本中，Ubuntu 单核接近 M3，多核接近 M2。公开记录可能包含同一设备的多次提交，温度、功耗模式和后台负载均未统一。这些数字只适合粗略对照，不能说明两种系统的续航或长时间编译表现。
