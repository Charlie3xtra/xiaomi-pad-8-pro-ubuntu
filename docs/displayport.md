# 小米平板 8 Pro 的 DisplayPort 音频

Ubuntu 26.04、Visor UEFI、7.4.0-rc2-piano113，外接 Q24T09。原来 DP-1 能显示画面，声卡只列出 MultiMedia1 扬声器与 MultiMedia3 麦克风。显示器的耳机口需要额外的数字音频通路。

实测在独立启动项下用 MultiMedia2 听到了声音。随后改用 UCM，重启 WirePlumber 后默认输出仍是 DisplayPort 0，Firefox 播放时 PCM 1 处于 RUNNING，双声道、48 kHz、S16_LE。扬声器和内置麦克风仍在设备列表中。合并启动项后的冷启动、热插拔和休眠恢复尚待验证。

## 源码与实机配置

两份补丁是开发参考，分别在对应的上游源码根目录用 `git apply --check` 检查。不要将本机的 DTB 或分区镜像写到其他机器。

- [内核补丁](../patches/piano-dp-kernel.patch) 对应 [linux-sm8750](https://github.com/yzddmr6/linux-sm8750/tree/e87020348141086978e542fcd9661fbf4359e82a)。在桌面声卡上连接 q6apmbedai 的 DISPLAY_PORT_RX_0、q6apm 和 mdss_dp0。实机使用从 ESP 原版 DTB 副本加入等价节点的版本，未全量编译内核。若桌面构建步骤覆盖 sound 节点，须在最终 DTB 中复核 model、dp-dai-link 和原有两条通路。
- [音频补丁](../patches/piano-dp-audio.patch) 对应 [xiaomipad-8pro-mainline 1.6.7](https://github.com/yzddmr6/xiaomipad-8pro-mainline/tree/v1.6.7) 的 device/audio。沿用项目锁定的 AudioReach 模板和 SM8550-HDK 的 DP 结构，保留扬声器增益限制。只在构建副本中应用。原版和新增端点在 alsatplg 编译时均可能报 undefined widget，需在目标内核上核实绑定。

实机使用独立的声卡名 Piano-DP-Test，保留原版音频文件。以下在已应用音频补丁的集成仓库中生成拓扑文件。

```bash
mkdir -p build/dp-ar
tar xf third_party/audioreach-topology/source.tar -C build/dp-ar
m4 -I device/audio -I build/dp-ar device/audio/Xiaomi-Pad-8-Pro.m4 > build/dp.conf
alsatplg -c build/dp.conf -o build/Piano-DP-Test-tplg.bin
```

配套文件如下。声卡名决定内核查找的固件路径，仅复制 DTB 可能导致整个声卡无法注册。

1. 拓扑文件放在 `/usr/lib/firmware/qcom/sm8750/Piano-DP-Test-tplg.bin`。
2. 在 `/usr/share/alsa/ucm2/Qualcomm/sm8750/Piano-DP-Test/` 放补丁版 HiFi.conf 和原声卡主配置的副本。副本改名 Piano-DP-Test.conf，内部 HiFi 路径也换成新目录。在 UCM 的 conf.d/sm8750 下为新主配置建立同名链接。
3. 检查 `systemctl --user cat wireplumber` 中 ALSA_CONFIG_UCM2 指向的目录。在该用户配置树的 conf.d/sm8750 下，让 Xiaomi-Pad8Pro-piano-piano.conf 指向新主配置。仓库的 piano_mic.py 只处理原版声卡，不能用它覆盖此映射。
4. 在 Visor 中用独立启动项验证后，只修改原 Ubuntu 条目的 dtb 参数指向已验证的 DTB，保留原内核、initrd、根分区和 Android 条目。备份原配置到菜单扫描目录之外，再移除临时条目。内核更新后需重新核对兼容性。

## 确认声音去向

```bash
cat /proc/asound/pcm
amixer -c PianoDPTest cget "iface=CARD,name=DP0 Jack"
amixer -c PianoDPTest cget "name=DISPLAY_PORT_RX_0 Audio Mixer MultiMedia2"
systemctl --user restart wireplumber
wpctl status
```

接好显示器时 DP0 Jack 应为 on。若混音开关关闭，可用 `amixer -c PianoDPTest cset "name=DISPLAY_PORT_RX_0 Audio Mixer MultiMedia2" on` 临时验证。选择 DisplayPort 0，先调低耳机音量。播放时查看 `/proc/asound/PianoDPTest/pcm1p/sub0/status`。空闲时显示 closed 属正常现象。

## 恢复

先恢复 ESP 中原 Ubuntu 配置和原 DTB 引用，将用户声卡长名链接指回 Xiaomi-Pad-8-Pro.conf，再重启。确认原版声卡恢复后才移除独立的测试文件。不要删除 Android 启动项。
