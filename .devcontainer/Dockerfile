# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
FROM ubuntu:resolute@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd

# https://github.com/hadolint/hadolint/wiki/DL4006
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN --mount=type=bind,source=.,target=/root/src/tools <<'INSTALL_PACKAGES'
  set -eu

  /root/src/tools/install_ubuntu_packages.sh
  /root/src/tools/install_ubuntu_vnc_packages.sh

  # https://github.com/cli/cli/blob/v2.65.0/docs/install_linux.md#debian-ubuntu-linux-raspberry-pi-os-apt
  curl --fail --show-error --location --output /etc/apt/keyrings/githubcli-archive-keyring.gpg https://cli.github.com/packages/githubcli-archive-keyring.gpg
  chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | tee /etc/apt/sources.list.d/github-cli.list > /dev/null
  DEBIAN_FRONTEND=noninteractive apt-get install --yes --update --no-install-recommends "gh=*"

  apt-get dist-clean
  rm -rf /var/lib/apt/lists/*
INSTALL_PACKAGES

RUN <<'SETUP_USER_DEVELOPER'
  set -eu
  useradd --create-home --user-group --shell /bin/bash developer
  echo "developer ALL=(root) NOPASSWD:ALL" | tee /etc/sudoers.d/developer
  mkdir -p /workspace
  chown developer:developer /workspace
SETUP_USER_DEVELOPER

USER developer
WORKDIR /home/developer

RUN <<'SETUP_USER_DEVELOPER_LOCAL_ENVIRONMENT'
  set -eu

  cat <<'SHELL_PROFILE_SCRIPT' | tee -a ~/.profile ~/.bash_profile ~/.bashrc ~/.zshrc
export BLENDER_VRM_LOGGING_LEVEL_DEBUG=yes
export DISPLAY=:0
export UV_LINK_MODE=copy
export XDG_CACHE_HOME=/workspace/.local/var/cache/xdg
SHELL_PROFILE_SCRIPT

  mkdir -p ~/.config/tigervnc
  cat <<'VNC_XSTARTUP_SCRIPT' >>~/.config/tigervnc/xstartup
#!/bin/bash
unset SESSION_MANAGER
unset DBUS_SESSION_BUS_ADDRESS
tint2 &
xterm &
(while sleep 1; do xterm -e blender --python-expr "import debugpy; debugpy.listen(5678)" --open-last || true; done) &
exec openbox-session
VNC_XSTARTUP_SCRIPT
  chmod +x ~/.config/tigervnc/xstartup

  mkdir -p Desktop Documents Downloads Music Pictures Videos
  # https://docs.astral.sh/uv/getting-started/installation/
  curl --fail --show-error --location https://astral.sh/uv/install.sh | sh

  # https://viteplus.dev/guide/
  curl --fail --show-error --location https://vite.plus | VP_NODE_MANAGER=yes bash
SETUP_USER_DEVELOPER_LOCAL_ENVIRONMENT
