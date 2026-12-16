# 双系统、共享空间和静默启动

[返回首页](../README.md)

## 已验证的一套组合

| 项目 | 实机环境 |
| --- | --- |
| 平板 | 小米平板 8 Pro 国行版，piano，16 GB + 512 GB |
| Android | HyperOS 4.0.6.0.XPYCNXM，Android 17 |
| Linux | Ubuntu 26.04 LTS ARM64，7.4.0-rc2-piano113 |
| 启动 | Visor 菜单，音量键选择，电源键确认，超时默认进入 Android |

先在内存环境做基本引导验证，再使用独立 ESP 加载内核、initrd 和本机设备树。此机的引导选择器写入了 `boot_a`，原厂 `uefi_a` 和 `dtbo_a` 保持原样。其他固件和活动槽必须单独核查。Android 更新可能切槽或覆盖启动菜单，Ubuntu 更新内核后也要核对 ESP 中的内核、initrd、设备树和根分区模块是否匹配。

相关上游资料见 [UEFI-ChromaOS 的 ESP 说明](https://github.com/Project-ChromaOS/UEFI-ChromaOS/blob/main/docs/esp-installer.md) 和 [Ubuntu 项目的安装文档](https://github.com/yzddmr6/xiaomipad-8pro-mainline/blob/v1.6.7/docs/INSTALL.md)。本机采用了定制流程。不同安装器对 Android 数据区的处理可能不同。操作前请先备份个人数据、引导镜像和分区表，并确认恢复方法。

## Ubuntu 共享约 96 GiB

机器每次只运行一个系统，RAM 没有按系统固定对半分。表中数字为内置存储空间。

| 用途 | 初始方案 | 调整后 |
| --- | ---: | ---: |
| Android 用户数据 | 约 364.8 GiB | 不变 |
| ESP | 512 MiB | 不变 |
| Ubuntu 根文件系统 | 60 GiB | 约 96 GiB |
| Ubuntu 用户目录 | 独立 36 GiB | 与根文件系统共享 |

此机的两个 ext4 分区相邻，根分区在前，用户分区在后。调整时先停止 Ubuntu 写入，分别备份两个文件系统并验证归档。把用户文件复制到根分区里原本空置的 home 目录，核对数据、权限、所有者、硬链接、ACL 和扩展属性。安卓环境自动添加的 SELinux 标签需要单独处理。确认复制完整后才更新挂载配置，保留根分区起点、标识和 Android 数据区边界，更新主备 GPT 并读回校验。启动时用 systemd-growfs 扩展 ext4。

合并后，旧用户分区的空间已经被根文件系统使用。**不能直接恢复合并前的分区表。** 仓库没有包含本机的分区偏移量、引导镜像或写盘程序。

可在 Ubuntu 中用下列只读命令检查当前布局

```bash
lsblk -o NAME,SIZE,PARTLABEL,FSTYPE,MOUNTPOINT
findmnt -T /
findmnt -T "$HOME"
df -h / "$HOME"
```

若根和用户目录指向同一个文件系统，两个可用空间数字代表同一份容量。文件系统元数据和预留空间也会占用一部分容量。

## 减少启动和重启时的滚屏

先备份自己 ESP 上的原始配置，核对引导器和路径。本机仅改以下选项。保留本机现有的 root、设备树、initrd、EFI 参数和系统选择菜单。

1. 在 `EFI/visor/boot.conf` 中把已有的 `quiet=0` 改为 `quiet=1`，保留原来的超时与默认项。
2. 在 `loader/entries/ubuntu.conf` 的同一条 `options` 行上移除调试用的 `loglevel=7`，合并下列参数，避免重复或冲突。机器上已有 Plymouth 主题。

```text
quiet splash loglevel=3 systemd.show_status=false rd.systemd.show_status=false udev.log_level=err vt.global_cursor_default=0
```

重启后查看 `cat /proc/cmdline`，用 `journalctl -b -p warning` 排查本次启动。如果启动异常，恢复原配置，重新打开详细输出。实机已确认内核收到参数，严重错误和部分固件提示仍可能显示。
