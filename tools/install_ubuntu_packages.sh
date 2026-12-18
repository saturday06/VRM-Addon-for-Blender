#!/bin/bash
# SPDX-License-Identifier: MIT OR GPL-3.0-or-later

set -eux -o pipefail

install_ubuntu_packages() (
  DEBIAN_FRONTEND=noninteractive timeout --foreground 15m apt-get install \
    advancecomp \
    curl \
    diffutils \
    ffmpeg \
    file \
    git \
    gnupg \
    imagemagick \
    jq \
    less \
    libegl1 \
    libsm6 \
    lsb-release \
    moreutils \
    netcat-openbsd \
    nkf \
    patchutils \
    python3-debugpy \
    python3-numpy \
    python3-pygit2 \
    python3-tqdm \
    python3-typing-extensions \
    ripgrep \
    ruby \
    ruby-rmagick \
    shellcheck \
    shfmt \
    sudo \
    uchardet \
    unzip \
    xxd \
    xz-utils \
    zopfli \
    --yes --update --no-install-recommends ||
    exit 1
)

for retry in $(seq 5 -1 0); do
  if install_ubuntu_packages; then
    break
  fi

  if [ "$retry" -eq 0 ]; then
    >&2 echo "Failed to install ubuntu packages"
    exit 1
  fi

  sleep 300
done
