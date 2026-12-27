#!/bin/bash
# Creates $OUTDIR/archlinux.yaml from archlinux.yaml.template.
# Usage: create-archlinux-template.sh [image]
#   image: .qcow2(.xz) file in $OUTDIR; defaults to the newest image there.
# Called by create-image.sh after a build; can also be run on its own (e.g. after customizing an image).

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
OUTDIR="${OUTDIR:-$SCRIPT_DIR/output}"
TEMPLATE="$SCRIPT_DIR/archlinux.yaml.template"
TARGET="$OUTDIR/archlinux.yaml"

IMG_PATH="$1"
# Without argument: find the latest .qcow2.xz image, or fallback to .qcow2 if not found
if [[ -z "$IMG_PATH" ]]; then
  IMG_PATH=$(ls -t "$OUTDIR"/Arch-Linux-aarch64-cloudimg-*.qcow2.xz 2>/dev/null | head -n 1)
fi
if [[ ! -f "$IMG_PATH" ]]; then
  IMG_PATH=$(ls -t "$OUTDIR"/Arch-Linux-aarch64-cloudimg-*.qcow2 2>/dev/null | head -n 1)
fi

if [[ ! -f "$IMG_PATH" ]]; then
  echo "No .qcow2(.xz) image found in $OUTDIR"
  exit 1
fi

# Calculate the sha512 digest (sha512sum on Linux, shasum on macOS)
if command -v sha512sum &>/dev/null; then
  HASH=$(sha512sum "$IMG_PATH" | awk '{print $1}')
else
  HASH=$(shasum -a 512 "$IMG_PATH" | awk '{print $1}')
fi
DIGEST="sha512:$HASH"

# Local builds keep the image next to the template. Releases pin it to the tag.
LOCATION="${IMAGE_BASE_URL:-.}/$(basename "$IMG_PATH")"

sed -e "s|@IMAGE_LOCATION@|$LOCATION|" -e "s|@IMAGE_DIGEST@|$DIGEST|" "$TEMPLATE" > "$TARGET"

echo "$TARGET created for $LOCATION with digest $DIGEST"
