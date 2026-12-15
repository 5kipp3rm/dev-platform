"""Mobile SDK and toolchain auto-detection module."""

import os
import shutil
import platform
from pathlib import Path
from typing import Dict, Any


def detect_android_sdk() -> Dict[str, Any]:
    """Detect Android SDK environment and adb availability."""
    android_home = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    sdk_path = Path(android_home) if android_home else None

    adb_bin = shutil.which("adb")
    emulator_bin = shutil.which("emulator")

    available = bool(adb_bin and (sdk_path and sdk_path.exists() or android_home))
    return {
        "platform": "android",
        "available": available,
        "android_home": android_home,
        "adb": adb_bin,
        "emulator": emulator_bin,
    }


def detect_ios_toolchain() -> Dict[str, Any]:
    """Detect iOS toolchain and simctl availability (macOS only)."""
    is_macos = platform.system() == "Darwin"
    xcrun_bin = shutil.which("xcrun") if is_macos else None
    simctl_available = False

    if xcrun_bin:
        simctl_available = True  # Assumed if xcrun exists on macOS

    return {
        "platform": "ios",
        "available": simctl_available,
        "xcrun": xcrun_bin,
    }


def verify_mobile_environment() -> Dict[str, Any]:
    """Verify all available mobile development SDKs and toolchains."""
    return {
        "android": detect_android_sdk(),
        "ios": detect_ios_toolchain(),
    }
