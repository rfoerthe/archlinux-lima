# Arch Linux for ARM (Aarch64) on Lima

![alt archlinux-arm logo](https://archlinuxarm.org/public/images/alarm.png)

Arch Linux for ARM (Aarch64) on Lima

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Platform: Arch Linux ARM](https://img.shields.io/badge/platform-Arch%20Linux%20ARM-1793D1?logo=arch-linux&logoColor=white)
![Platform: ARM64](https://img.shields.io/badge/platform-ARM64-0091BD?logo=arm&logoColor=white)
![Apple Silicon](https://img.shields.io/badge/Apple-Silicon-green.svg)

![Build](https://github.com/rfoerthe/archlinux-lima/actions/workflows/build_image_cloud.yaml/badge.svg) [![Issues](https://img.shields.io/github/issues/rfoerthe/archlinux-lima.svg)](https://github.com/rfoerthe/archlinux-lima/issues) 
[![PRs](https://img.shields.io/github/issues-pr/rfoerthe/archlinux-lima.svg)](https://github.com/rfoerthe/archlinux-lima/pulls)

[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg?style=flat)](https://github.com/rfoerthe/archlinux-lima/issues)
![Made with Bash](https://img.shields.io/badge/made%20with-bash-1f425f.svg)
![Powered by Lima](https://img.shields.io/badge/powered%20by-lima-blue)

## Table of Contents
- [Requirements / Prerequisites](#️-requirements--prerequisites)
- [Image Notes](#-image-notes)
- [Quick Start](#️-quick-start)
  - [Output Directory](#-output-directory)
- [Troubleshooting / FAQ](#troubleshooting--faq)
- [Big Ups & Shoutouts](#-big-ups--shoutouts)
- [Pull Up & Contribute](#-pull-up--contribute)
- [License](#license)

## 🛠️ Requirements / Prerequisites

This list includes items that I used to build the image. You can use different versions but I can't guarantee that it will work. But I am pretty sure it will work on other Apple Silicon Macs and also with some slightly older versions of Lima.

- Macbook Pro M4
- macOS 15
- Homebrew (to install Lima)
- Lima 2.x

Install Lima with Homebrew

```shell
brew install lima
```

QEMU is not needed on your Mac: Lima runs the VMs with Apple's Virtualization.framework (`vz`),
and the tools the build needs (such as `qemu-img`) are installed by `create-image.sh` inside the build VM.

## 📝 Image notes

User credentials in the image

- `alarm/alarm`
- `root/root`

## ▶️ Quick Start

If you want to build an image yourself, clone the repo and build it locally.

1. Clone this repo on your Mac

   ```shell
   git clone https://github.com/rfoerthe/archlinux-lima.git
   cd archlinux-lima
   ```

1. Build the image with a Lima VM

   ```shell
   limactl start --name build-arch --mount-only "$PWD:w" template://debian
   limactl shell build-arch
   ```

   > **Note:** Run this from the repo directory. `--mount-only "$PWD:w"` mounts only the
   > repo directory into the build VM, and makes it writable (Lima 2.x mounts your home
   > directory read-only by default). The build writes its images to `./output/`, so
   > they show up directly on your Mac.

2. Inside the build VM run the `create-image.sh` script

   ```shell
   ./create-image.sh
   exit
   ```

   Besides the images, the build creates the Lima template `output/archlinux.yaml`
   from `archlinux.yaml.template`.

3. Back on your Mac start the VM from the `output` directory

   ```shell
   cd output
   limactl start --name archlinux ./archlinux.yaml
   ```

   > **Note:** The image location in `archlinux.yaml` is relative (`./Arch-Linux-…qcow2.xz`),
   > and Lima resolves it against the current directory. So run `limactl start` from
   > `output/` (only needed when creating the instance, not for later restarts).

### 📁 Output Directory

> **Note:**
> All generated image files (such as `.qcow2.xz`, `.qcow2`, `.img`, `.vmdk`) are placed in `output/` inside the repo directory by default.
>
> - The build VM sees the repo directory through the writable mount from step 1, so the images land directly on your Mac.
> - The Lima template `archlinux.yaml` is written to the same directory, with a relative path to the image, so you can move or copy the whole directory.
> - To regenerate `archlinux.yaml` (e.g. after customizing an image), run `./create-archlinux-template.sh [image]` on your Mac. Without an argument it uses the newest `.qcow2(.xz)` in `output/`.
> - Unlike `/tmp`, `output/` survives a reboot of your Mac, so you can create more VMs from the template later.
> - Both scripts accept a different directory: `WORKDIR=/path ./create-image.sh` and `OUTDIR=/path ./create-archlinux-template.sh`.


## Troubleshooting / FAQ

**Q: I can’t find my image after building—where is it?**
- A: Check `output/` in the repo directory. See the [Output Directory](#-output-directory) section above.

**Q: My Lima VM can’t find the image or says the digest is wrong.**
- A: Make sure you’re referencing the correct file and digest in your `archlinux.yaml`. Update the digest if you rebuild the image.

**Q: The build fails with "Read-only file system" when creating `output/`.**
- A: The repo directory is not mounted writable in the build VM. Create the build VM as shown in step 1 (`--mount-only "$PWD:w"`), or change the existing one with `limactl stop build-arch && limactl edit build-arch --mount-only "$PWD:w"` (run from the repo directory).

**Q: After `pacman -Syu` with a new kernel the VM no longer starts (`limactl start` waits for SSH forever).**
- A: In images built before this fix, the package installs the new kernel as `/boot/Image`, but GRUB boots `/boot/vmlinuz-linux`, which still holds the old kernel. Its modules are gone after the upgrade, so the VM comes up without network and SSH. Images built now copy every new `/boot/Image` to `/boot/vmlinuz-linux` with a pacman hook (and mount the ESP at `/boot` via `/etc/fstab`). In an older VM that still boots, copy the two hooks from `create-image.sh` to `/etc/pacman.d/hooks/` before the next kernel upgrade. If the upgrade already happened, run this before shutting down:

  ```shell
  sudo cp /boot/Image /boot/vmlinuz-linux
  ```

**Q: Can I use this on Intel Macs or x86 hosts?**
- A: This image is built for Aarch64/ARM64. QEMU can emulate ARM on x86, but performance will be much lower.

**Q: How do I update Lima?**
- A: Use Homebrew: `brew upgrade lima`

If you have more questions, open an [issue](https://github.com/rfoerthe/archlinux-lima/issues) or start a discussion!

---

## 🙏 Big Ups & Shoutouts

Major props to the OGs and real ones who made this project possible:

- **[Samuel Kwankiu](https://github.com/kwankiu)** and the [archlinux-installer](https://github.com/kwankiu/archlinux-installer) crew — y’all the blueprint, straight up inspiration for this whole hustle.
- **[Arch Linux ARM](https://archlinuxarm.org/)** — holding it down for ARM, keeping it rolling for the community.
- **[Lima](https://github.com/lima-vm/lima)** — for making Linux VMs on Mac a walk in the park, no cap.
- **[QEMU](https://www.qemu.org/)** — the real MVP of virtualization, respect!

And big love to all the upstream maintainers, contributors, and every open source soldier out there. Y’all keep the game moving.

## 🤝 Pull Up & Contribute

Ayo, this project’s open for all!  
If you got ideas, fixes, or just wanna chop it up about Arch on Apple Silicon, you in the right spot.

- **Pull Requests:** Got code? Drop a PR, keep it clean, and let’s build together.
- **Issues:** Something broke? Got a question? Throw it in the issues—no dumb questions here.
- **Discussions:** Wanna vibe about setups, Lima tricks, or just flex your config? Start a thread, let’s get it.

New to open source? Don’t trip—every contribution counts, and I got your back if you need help with your first PR.  
Let’s make this repo legendary, together!



## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
