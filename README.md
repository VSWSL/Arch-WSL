<div align="center">
  <a href="https://github.com/VSWSL/Arch-WSL">
    <img src="https://github.com/VSWSL/Arch-WSL/blob/main/ArchWSL-Appx/Assets/StoreLogo.scale-150.png?raw=true" alt="Logo" width="80" height="80">
  </a>

  <h3 align="center">Arch WSL</h3>

  <p align="center">
    This is an unofficial Arch WSL based on the rootfs of arch docker images with a few packages installed to make your life easy
    <br />
    <a href="https://github.com/VSWSL/Arch-WSL#readme"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="https://apps.microsoft.com/detail/9MZNMNKSM73X">Download</a>
    ·
    <a href="https://github.com/VSWSL/Arch-WSL/issues">Report Bug</a>
    ·
    <a href="https://github.com/VSWSL/Arch-WSL/issues">Request Feature</a>
  </p>
</div>

<p align="center">
  <a herf="https://github.com/VSWSL/Arch-WSL/graphs/contributors">
    <img src="https://img.shields.io/github/contributors/VSWSL/Arch-WSL" />
  </a>
  <a herf="https://github.com/VSWSL/Arch-WSL/network/members">
    <img src="https://img.shields.io/github/forks/VSWSL/Arch-WSL" />
  </a>
  <a herf="https://github.com/VSWSL/Arch-WSL/stargazers">
    <img src="https://img.shields.io/github/stars/VSWSL/Arch-WSL" />
  </a>
  <a herf="https://github.com/VSWSL/Arch-WSL/issues">
    <img src="https://img.shields.io/github/issues/VSWSL/Arch-WSL" />
  </a>
  <a herf="https://github.com/VSWSL/Arch-WSL/blob/master/LICENSE.md">
    <img src="https://img.shields.io/github/license/VSWSL/Arch-WSL" />
  </a>
</p>

![Screenshot 2023-01-21 121103](https://user-images.githubusercontent.com/52851879/213847753-896877d4-ac2a-4da4-9efc-3c30438f3f8b.png)

## Installation

- Make sure WSL is enabled in you system - https://learn.microsoft.com/en-us/windows/wsl/install

- Make sure WSL is up to date by running `wsl --update` in PowerShell. Arch needs WSL 2.5.1 or newer, because its systemd no longer starts on older versions

- You can install Arch WSL, listed as Winch WSL, from the [Microsoft Store](https://apps.microsoft.com/detail/9MZNMNKSM73X) ***OR*** if you don't want to use Microsoft Store then download the latest msix package from [Release Page](https://github.com/VSWSL/Arch-WSL/releases/latest)

***Note*** - to install manually from the msix package you need to install the .cer file first to the "Trusted Root Certificate Store" of the "local machine"

- After installation is complete from microsoft store or manual install when you open the app you will be presented with a screen to create a user account go ahead with it and complete the account creation to finish installation

![image](https://user-images.githubusercontent.com/52851879/211003117-5ce50ea6-4598-4bdf-8314-c9de65a9947b.png)

***Note*** - The password entering feild does not display your password but it still records it

## FAQ

Some answers only apply to installations made from release 1.2.1 or older. Reinstalling the app does not change an installation that already exists.

### WSL 2 requires an update to its kernel component (0x800701bc)

Run `wsl --update` in PowerShell, then start the app again.

### pacman cannot update or install packages

Older installations still list repositories that Arch has removed. Delete the `[community]` and `[testing]` sections from `/etc/pacman.conf`, including their `Include` lines.

If pacman complains about signatures or keys instead, create a new keyring. This is also worth doing once on every older installation, because they were all set up with the same local key:

```sh
sudo rm -rf /etc/pacman.d/gnupg
sudo pacman-key --init
sudo pacman-key --populate archlinux
sudo pacman -Sy archlinux-keyring && sudo pacman -Su
```

### Using another language, or "cannot open locale definition file"

Remove the `#` in front of your language in `/etc/locale.gen`, for example `zh_CN.UTF-8 UTF-8`, then run:

```sh
sudo locale-gen
sudo localectl set-locale LANG=zh_CN.UTF-8
```

On older installations run `sudo pacman -S glibc` first, because the files for other languages were left out. Windows Terminal shows Chinese text without further setup. Graphical apps also need a font, for example `sudo pacman -S noto-fonts-cjk`.

### Graphical apps cannot open a display

Run `wsl --update` in PowerShell, then `wsl --shutdown`, and start Arch again. If older installations still have the problem, link the display socket back into place and restart once more:

```sh
echo 'L+ /tmp/.X11-unix - - - - /mnt/wslg/.X11-unix' | sudo tee /etc/tmpfiles.d/wslg.conf
```

### The network stops working after systemd-networkd starts

WSL sets up the network itself, so systemd-networkd has to stay off:

```sh
sudo systemctl mask --now systemd-networkd.service systemd-networkd.socket
```

### service: command not found

Arch uses systemd. Use `systemctl` instead, for example `sudo systemctl enable --now sshd`.

### yay and paru do not use my proxy

yay is a Go program, which `proxychains` cannot intercept. Set the proxy in the environment, and let `sudo` keep it for pacman:

```sh
export http_proxy=http://PROXY:PORT https_proxy=http://PROXY:PORT
echo 'Defaults env_keep += "http_proxy https_proxy"' | sudo tee /etc/sudoers.d/proxy
```

`127.0.0.1` is Arch itself and not Windows, unless you use [mirrored networking](https://learn.microsoft.com/en-us/windows/wsl/networking#mirrored-mode-networking).

## Build

### Prerequisites

- Visual Studio 2022 with the "Desktop development with C++" and "Universal Windows Platform development" workloads. Visual Studio 2026 does not work, because it lacks the v143 tools for UWP
- Python

### Getting Started

- Fork and clone your fork of the Project

- Generate a test certificate:

  - In Visual Studio, open ArchWSL-Appx/MyDistro.appxmanifest
  - Select the Packaging tab
  - Select "Choose Certificate"
  - Click the Configure Certificate drop-down and select Create test certificate.

- Download `rootfs.amd64.tar.gz` from the [rootfs releases](https://github.com/VSWSL/Arch-WSL-RootFS/releases/latest), copy it into the x64 folder at the root of the project and rename it to rootfs.tar.gz

- Then open a terminal window in the root of the project and type in the command

```sh
python build.py --target=build --config=debug --platform=x64
```

https://user-images.githubusercontent.com/52851879/211007722-3743c1a9-62a4-474c-b1be-f31c2ec4e25a.mov

### Root FS

- The main Root FS file this app is based on is at - https://github.com/VSWSL/Arch-WSL-RootFS

- It is based on Arch Docker Image with few tweaks and pre-installed dependencies
