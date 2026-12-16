# Xiaomi Pad 8 Pro · Ubuntu 双系统实测与修复

小米平板 8 Pro 国行版（piano）上运行 HyperOS 与 Ubuntu 的实机记录。收录 UEFI 启动后内置麦克风消失、键盘背光不亮的排查与修复方法，以及可复算的跑分数据。

**适用范围**　Ubuntu 26.04 ARM64、GNOME、PipeWire、WirePlumber。测试使用 [UEFI-ChromaOS](https://github.com/Project-ChromaOS/UEFI-ChromaOS) 与 [xiaomipad-8pro-mainline v1.6.7](https://github.com/yzddmr6/xiaomipad-8pro-mainline/releases/tag/v1.6.7)。本仓库为独立使用记录，未提供刷机镜像、自动分区或一键安装功能。

| 要解决的问题 | 从这里开始 |
| --- | --- |
| 安装方案、分区合并与隐藏启动滚屏 | [双系统与启动说明](docs/dual-boot.md) |
| 系统设置里没有麦克风 | [内置麦克风](#内置麦克风) |
| 外屏有画面，显示器耳机口无声 | [DisplayPort 音频与 UEFI 启动](docs/displayport.md) |
| 键盘可以打字，背光不亮 | [键盘背光](#键盘背光) |
| GPU 频率低、CPU 与安卓差多少 | [性能记录与数据来源](docs/benchmarks.md) |

## 内置麦克风

**症状**　内核已有 MultiMedia3 Capture，GNOME 声音设置只列出立体声输出。WirePlumber 使用了 stereo-fallback。

实机 ALSA 驱动名为 `sm8750`。UCM 按声卡长名查找 `Xiaomi-Pad8Pro-piano-piano.conf`，而移植包提供的是 `Xiaomi-Pad-8-Pro.conf`。找到正确的 HiFi 配置后，扬声器和两路内置数字麦克风都能被识别。

### 先检查

以下命令在仓库根目录执行。使用 Ubuntu 图形桌面登录的普通用户，麦克风工具不要加 sudo。需要 Python 3、alsa-utils、WirePlumber 和 PipeWire 命令行工具。

```bash
cat /proc/asound/cards
cat /proc/asound/pcm
wpctl status -n
python3 tools/piano_mic.py check
```

如果默认输入已经是内置 HiFi 麦克风，先跳过安装。若没有录音 PCM，或声卡型号不匹配，请检查内核和设备树。这个工具只针对上述名称不匹配问题。

### 应用与撤销

```bash
python3 tools/piano_mic.py install
# 等待几秒，再查看默认输入
python3 tools/piano_mic.py check
wpctl status
```

工具在当前用户的 `~/.local/share/piano-ucm2` 中建立配置链接，在 `~/.config/systemd/user/wireplumber.service.d/65-piano-mic.conf` 中指定加载路径。只重启当前用户的 WirePlumber，音视频会话可能短暂中断。系统 UCM 文件保持原样。若上游已修复长名映射，不必再安装。

在“设置 → 声音 → 输入”中选择 **Internal microphones**。可选的电平检测会打开内置麦克风约 3 秒，在本地输出两路峰值，不写录音文件，不发送音频。

```bash
python3 tools/mic-level.py
```

原机验证时，GNOME 已识别并选中输入设备，48 kHz 双声道都有随环境变化的信号。单个应用仍可能需要单独授予麦克风权限。

撤销时运行 `python3 tools/piano_mic.py remove`。工具移除自己创建且未被编辑的服务配置，保留不再加载的链接目录。

## 键盘背光

适用于有 `nanosic::kbd_backlight` 节点的键盘盖。按一下 Shift 唤醒键盘后检查。

```bash
sh tools/keyboard-light.sh --check
sudo sh tools/keyboard-light.sh --restore
```

恢复命令只在当前亮度为 0 时写入约 60% 的亮度。非零值保持不变。实机曾从 0/100 恢复到 60/100，键帽确认点亮。认证服务报错是另一项问题，本工具不会更换键盘驱动。

如需每次开机自动恢复，先确认上面的命令有效，且没有装过同类服务。若希望保持背光关闭，跳过此步。

```bash
sudo install -m 755 tools/keyboard-light.sh /usr/local/sbin/piano-cover-light
sudo install -m 644 systemd/piano-cover-light.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now piano-cover-light.service
```

撤销开机恢复

```bash
sudo systemctl disable --now piano-cover-light.service
sudo rm -- /etc/systemd/system/piano-cover-light.service /usr/local/sbin/piano-cover-light
sudo systemctl daemon-reload
```

## 测试与限制

```bash
python3 -m unittest discover -s tests -v
python3 tools/summary.py
```

公开工具由实机排障流程整理而来。已验证配置匹配和用户态修复方法，测试未覆盖所有系统版本。暂未确认挂起后 Wi-Fi 能否稳定恢复，也没有验证扬声器保护。首次外放请保持较低音量。

感谢 [Project ChromaOS](https://github.com/Project-ChromaOS) 与 [小米平板 8 Pro 主线 Linux 移植项目](https://github.com/yzddmr6/xiaomipad-8pro-mainline)。设备固件、第三方程序和个人备份均未随仓库发布。
