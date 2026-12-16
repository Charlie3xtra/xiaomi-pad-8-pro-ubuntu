#!/usr/bin/env python3
"""Map the piano UEFI ALSA long name to the stock UCM profile for WirePlumber."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SYSTEM = Path("/usr/share/alsa/ucm2")
CARD = Path("conf.d/sm8750")
LONG = "Xiaomi-Pad8Pro-piano-piano"
PROFILE = "Xiaomi-Pad-8-Pro.conf"
SOURCE = "alsa_input.platform-sound.HiFi__Mic__source"
OVERRIDE = ("[Service]\n# piano UEFI long-name compatibility\n"
            "Environment=ALSA_CONFIG_UCM2=%h/.local/share/piano-ucm2\n")


def card_id(cards):
    found = re.search(r"^\s*(\d+)\s+\[XiaomiPad8Pro\s*\]\s*:\s*sm8750\s+-\s+"
                      r"Xiaomi-Pad-8-Pro[ \t]*\n[ \t]*" + re.escape(LONG) + r"[ \t]*$",
                      cards, re.M)
    if not found:
        raise ValueError("Unexpected sound card or long name. No changes made.")
    return "hw:" + found[1]


def build_tree(system, dst):
    """Only the two directories with a custom child need real subdirectories."""
    if not (system / CARD / PROFILE).is_file():
        raise ValueError("Missing vendor profile. Install matching piano ALSA UCM files first.")
    if os.path.lexists(system / CARD / (LONG + ".conf")):
        raise ValueError("System already provides the long name. Check the system profile.")
    dst.mkdir(mode=0o700)
    for rel, skip in [("", "conf.d"), ("conf.d", "sm8750"), (CARD, None)]:
        if rel:
            (dst / rel).mkdir()
        for f in (system / rel).iterdir():
            if f.name != skip:
                (dst / rel / f.name).symlink_to(f, target_is_directory=f.is_dir())
    (dst / CARD / (LONG + ".conf")).symlink_to(PROFILE)


def verbs(card, root=None):
    env = os.environ.copy()
    env.pop("ALSA_CONFIG_UCM2", None)
    if root:
        env["ALSA_CONFIG_UCM2"] = str(root)
    p = subprocess.run(["alsaucm", "-c", card, "dump", "text"], env=env,
                       capture_output=True, text=True, timeout=10)
    return p.returncode == 0 and "Device.Mic" in p.stdout and "CapturePCM" in p.stdout


def reload_service():
    for args in (["daemon-reload"], ["restart", "wireplumber.service"]):
        subprocess.run(["systemctl", "--user", *args], check=True, timeout=30)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "install", "remove"),
                        default="check", nargs="?")
    action = parser.parse_args().action
    if os.geteuid() == 0:
        raise ValueError("Run as the signed-in desktop user, without sudo.")
    home = Path.home()
    dst = home / ".local/share/piano-ucm2"
    cfg = home / ".config/systemd/user/wireplumber.service.d/65-piano-mic.conf"
    if action == "remove":
        if not cfg.is_file() or cfg.is_symlink() or cfg.read_text() != OVERRIDE:
            raise ValueError("Managed override missing or modified. Left unchanged.")
        cfg.unlink()
        reload_service()
        print("Override removed. Inactive links remain at", dst)
        return

    card = card_id(Path("/proc/asound/cards").read_text())
    stock = verbs(card)
    print("Card:", card, "Stock UCM mic:", stock)
    if action == "check":
        print("Override present:", cfg.is_file())
        p = subprocess.run(["wpctl", "inspect", "@DEFAULT_AUDIO_SOURCE@"],
                           capture_output=True, text=True, timeout=8)
        print("Default is internal HiFi microphone:", SOURCE in p.stdout)
        return
    if stock:
        raise ValueError("Stock UCM already provides a mic. No override needed.")
    other = subprocess.check_output(
        ["systemctl", "--user", "show", "wireplumber.service", "-p", "Environment"],
        text=True, timeout=10)
    if os.path.lexists(cfg) or "ALSA_CONFIG_UCM2=" in other:
        raise ValueError("Existing WirePlumber UCM override. Inspect it before making changes.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    cfg.parent.mkdir(parents=True, exist_ok=True)
    if not os.path.lexists(dst):
        with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
            tree = Path(tmp) / "ucm2"
            build_tree(SYSTEM, tree)
            if not verbs(card, tree):
                raise ValueError("UCM profile validation failed. No override installed.")
            tree.rename(dst)
    alias = dst / CARD / (LONG + ".conf")
    if (dst.is_symlink() or not alias.is_symlink() or
            alias.resolve() != (SYSTEM / CARD / PROFILE).resolve() or not verbs(card, dst)):
        raise ValueError("Incompatible existing UCM tree. No override installed.")
    with cfg.open("x") as f:
        f.write(OVERRIDE)
    try:
        reload_service()
    except (OSError, subprocess.SubprocessError):
        cfg.unlink()
        reload_service()
        raise
    print("Installed. Check the input device in Settings → Sound after a few seconds.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
