"""Unit tests for mobile SDK and toolchain detection."""

from unittest.mock import patch
from mobile.sdk_detection import (
    detect_android_sdk,
    detect_ios_toolchain,
    verify_mobile_environment,
)


@patch("mobile.sdk_detection.shutil.which")
@patch.dict("os.environ", {"ANDROID_HOME": "/fake/android/sdk"})
def test_detect_android_sdk_present(mock_which):
    mock_which.return_value = "/fake/bin/adb"
    result = detect_android_sdk()
    assert result["available"] is True
    assert result["android_home"] == "/fake/android/sdk"
    assert result["adb"] == "/fake/bin/adb"


@patch("mobile.sdk_detection.shutil.which")
@patch.dict("os.environ", {}, clear=True)
def test_detect_android_sdk_missing(mock_which):
    mock_which.return_value = None
    result = detect_android_sdk()
    assert result["available"] is False


@patch("mobile.sdk_detection.platform.system")
@patch("mobile.sdk_detection.shutil.which")
def test_detect_ios_toolchain_macos(mock_which, mock_platform):
    mock_platform.return_value = "Darwin"
    mock_which.return_value = "/usr/bin/xcrun"
    result = detect_ios_toolchain()
    assert result["available"] is True
    assert result["xcrun"] == "/usr/bin/xcrun"


def test_verify_mobile_environment():
    env = verify_mobile_environment()
    assert "android" in env
    assert "ios" in env
