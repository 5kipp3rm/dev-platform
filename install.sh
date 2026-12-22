#!/usr/bin/env sh
set -e

echo "=================================================="
echo "  Dev Platform — One-Line Installer"
echo "=================================================="

# Check for required tools
for cmd in git curl python3; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: Required command '$cmd' is not installed." >&2
    exit 1
  fi
done

INSTALL_DIR="${DEV_PLATFORM_DIR:-dev-platform}"

if [ -d "$INSTALL_DIR" ]; then
  echo "Directory $INSTALL_DIR already exists. Updating repository..."
  cd "$INSTALL_DIR"
  git pull origin main
else
  echo "Cloning Dev Platform into $INSTALL_DIR..."
  git clone https://github.com/5kipp3rm/dev-platform.git "$INSTALL_DIR"
  cd "$INSTALL_DIR"
fi

echo "Checking for mise tool manager..."
if ! command -v mise >/dev/null 2>&1; then
  echo "Installing mise..."
  curl https://mise.jdx.dev/install.sh | sh
  # Add mise to path for current session if installed locally
  if [ -f "$HOME/.local/bin/mise" ]; then
    export PATH="$HOME/.local/bin:$PATH"
  fi
fi

if command -v mise >/dev/null 2>&1; then
  echo "Trusting and installing tools via mise..."
  mise trust
  mise install
else
  echo "Warning: mise command not found in PATH. Please install mise manually from https://mise.jdx.dev"
fi

# Re-open stdin from terminal for interactive prompts if available
if [ -e /dev/tty ]; then
  exec < /dev/tty
fi

echo "=================================================="
echo "  Installation Complete!"
echo "=================================================="
echo "Launching project setup wizard..."
python3 setup.py
