# Arch Linux for ARM (Aarch64) on Lima

![alt archlinux-arm logo](https://archlinuxarm.org/public/images/alarm.png)

Run Arch Linux ARM on an Apple Silicon Mac with Lima. Start from a GitHub release or build the image locally.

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

- [Requirements](#requirements)
- [Quick start from a GitHub release](#quick-start-from-a-github-release)
  - [Verify a downloaded image](#verify-a-downloaded-image)
- [Build locally](#build-locally)
  - [Output directory](#output-directory)
- [GitHub Actions builds and releases](#github-actions-builds-and-releases)
- [Troubleshooting / FAQ](#troubleshooting--faq)
- [Big Ups & Shoutouts](#-big-ups--shoutouts)
- [Pull Up & Contribute](#-pull-up--contribute)
- [License](#license)

## Requirements

Use Lima 2.x on an Apple Silicon Mac. The local build was tested on a MacBook Pro M4 running macOS 15.
Install Lima with Homebrew.

```shell
brew install lima
```

Lima uses Apple's Virtualization.framework (`vz`). You don't need QEMU on your Mac.
For local builds, `create-image.sh` installs `qemu-img` inside the build VM.

> [!WARNING]
> The image ships with the default credentials `alarm/alarm` and `root/root`.
> Change both passwords before exposing the VM to a network.

## Quick start from a GitHub release

Once a [release](https://github.com/rfoerthe/archlinux-lima/releases) includes `archlinux.yaml`,
run these commands on your Mac to create a VM and open a shell.

```shell
limactl start --name archlinux \
  https://github.com/rfoerthe/archlinux-lima/releases/latest/download/archlinux.yaml
limactl shell archlinux
```

Lima downloads the compressed QCOW2 image and checks its SHA-512 digest against
the template. The template points to the exact release it was built for.
To choose a specific release, copy the link to `archlinux.yaml` from that release's assets
and use it in place of the URL above.

To restart an existing VM, run `limactl start archlinux`. A new release does not update an existing VM.

### Verify a downloaded image

If you download the image manually, save `Arch-Linux-aarch64-cloudimg-*.qcow2.xz`
and `SHA512SUMS` from the same release in an empty directory. Run this command
there with the image still compressed.

```shell
shasum -a 512 -c SHA512SUMS
```

The check should print the image filename followed by `OK`. You can also use the
GitHub CLI to verify the build provenance of the downloaded image.

```shell
gh attestation verify ./*.qcow2.xz --repo rfoerthe/archlinux-lima
```

## Build locally

1. Clone this repo on your Mac

   ```shell
   git clone https://github.com/rfoerthe/archlinux-lima.git
   cd archlinux-lima
   ```

2. Start a Lima VM for the build

   ```shell
   limactl start --name build-arch --mount-only "$PWD:w" template:debian
   limactl shell build-arch
   ```

   > **Note:** Run this from the repo directory. `--mount-only "$PWD:w"` mounts only the
   > repo directory into the build VM, and makes it writable (Lima 2.x mounts your home
   > directory read-only by default). The build writes its images to `./output/`, so
   > they show up directly on your Mac.

3. Inside the build VM run the `create-image.sh` script

   ```shell
   ./create-image.sh
   exit
   ```

   Besides the images, the build creates the Lima template `output/archlinux.yaml`
   from `archlinux.yaml.template`.

4. Back on your Mac start the VM from the `output` directory

   ```shell
   cd output
   limactl start --name archlinux ./archlinux.yaml
   ```

   > **Note:** The image location in `archlinux.yaml` is relative (`./Arch-Linux-…qcow2.xz`),
   > and Lima resolves it against the current directory. So run `limactl start` from
   > `output/` (only needed when creating the instance, not for later restarts).

### Output directory

By default, the build writes `.qcow2.xz`, `.img.xz`, `.vmdk.xz` and `archlinux.yaml`
to `output/` in the repository. Keep the template and the QCOW2 image together
if you move them. The other formats are optional for Lima.

- To regenerate the template after customizing an image, run `./create-archlinux-template.sh [image]` on your Mac. By default, the script picks the newest compressed QCOW2 image in `output/`, falling back to an uncompressed one.
- To use a different directory, run `WORKDIR=/path ./create-image.sh` in the build VM or `OUTDIR=/path ./create-archlinux-template.sh` on your Mac.

## GitHub Actions builds and releases

The [image workflow](.github/workflows/build_image_cloud.yaml) builds the image and
attests the provenance of three files.

| File | Purpose |
| --- | --- |
| `Arch-Linux-aarch64-cloudimg-*.qcow2.xz` | Compressed AArch64 disk image for Lima |
| `SHA512SUMS` | SHA-512 checksum of the compressed image |
| `archlinux.yaml` | Lima template with the image location and SHA-512 digest |

### Automatic releases

Every day at **04:17 UTC**, GitHub Actions checks the modification times of the
[Arch Linux ARM archive](https://de3.mirror.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz)
and its [MD5 file](https://de3.mirror.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz.md5).
The build runs when either file is newer than the latest release and the rootfs
checksum has changed. For older releases without a checksum in the release notes,
the first comparison uses the release publication time alone.

The workflow checks the downloaded archive against the mirror's MD5 before extracting it.
A mismatch stops the build. After a successful build, the workflow publishes the three
assets under the next available tag for that UTC day (for example, `20261227-03`).
The release notes record the upstream MD5. Use `SHA512SUMS` to verify the Lima image.

To preview the decision, select **Run workflow** and enable **Check for a newer rootfs
without building or publishing**. Open the **Check Arch Linux ARM rootfs** step in
the `plan` job to see the result.

GitHub [disables scheduled runs after 60 days of inactivity in public repositories](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
If that happens, re-enable the workflow in the **Actions** tab.

### Manual builds and releases

**Publish a release.** Push a tag in the form `YYYYMMDD-N`, where `N` is a numeric
build number such as `1` or `01`. To release the current commit, replace the example
tag below with a new tag.

```shell
git tag 20261202-01
git push origin 20261202-01
```

The workflow creates or updates the release for that tag and marks it as the latest.
The release template uses the tag-specific download URL.

**Test a branch.** In GitHub Actions, select **Build Arch Linux image for Aarch64**,
choose **Run workflow** and select a branch. The workflow saves the three files
as the `archlinux-lima` artifact for one day without publishing a release.
Download and extract the artifact, then run the following commands in the extracted
directory. This template uses the local image.

```shell
shasum -a 512 -c SHA512SUMS && limactl start --name archlinux-test ./archlinux.yaml
```

## Troubleshooting / FAQ

**Q: I can’t find my image after building—where is it?**
- A: Check `output/` in the repo directory. See the [Output directory](#output-directory) section above.

**Q: My Lima VM can’t find the image or says the digest is wrong.**
- A: Make sure you’re referencing the correct file and digest in your `archlinux.yaml`. Update the digest if you rebuild the image.

**Q: The build fails with "Read-only file system" when creating `output/`.**
- A: The repo directory is not mounted writable in the build VM. Create the build VM as shown in step 2 of [Build locally](#build-locally) (`--mount-only "$PWD:w"`), or change the existing one with `limactl stop build-arch && limactl edit build-arch --mount-only "$PWD:w"` (run from the repo directory).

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
