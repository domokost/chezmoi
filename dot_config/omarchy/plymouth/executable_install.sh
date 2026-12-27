#!/bin/bash
# Install a Tar boot splash and rebuild the boot images. Run with sudo.
#   install.sh tar-dots|tar-dots-paper|tar-dots-fill
#   install.sh omarchy    back to Omarchy's own
set -euo pipefail

here=$(dirname "$(realpath "$0")")
name=${1:-}
themes=/usr/share/plymouth/themes
conf=/etc/plymouth/plymouthd.conf
hook=/etc/pacman.d/hooks/89-tar-splash.hook

case $name in
  omarchy | tar-dots | tar-dots-paper | tar-dots-fill) ;;
  *) sed -n '2,4s/^# *//p' "$0" >&2; exit 2 ;;
esac
(( EUID == 0 )) || { echo "Run with sudo" >&2; exit 1; }

# mkinitcpio's effective HOOKS: with omarchy-splash in place of plymouth, no
# Plymouth theme is ever shown.
hooks=$(bash -c 'source <(cat -- /etc/mkinitcpio.conf /etc/mkinitcpio.conf.d/*.conf 2>/dev/null) && echo " ${HOOKS[*]} "')
[[ $hooks == *" plymouth "* ]] || { echo "This machine does not boot through Plymouth; nothing changed" >&2; exit 1; }

if [[ $name == omarchy ]]; then
  accent=$(sed -n 's/^accent=#//p' /var/lib/omarchy/login/colors)
  omarchy-theme-set-splash-icon "$accent" /var/lib/omarchy/login/shutdown.png
else
  install -d -m 755 "$themes/$name"
  install -m 644 "$here/$name"/* "$themes/$name/"
  # The desktop's shutdown cover and Plymouth both show this one
  install -m 644 "$here/$name/shutdown.png" /var/lib/omarchy/login/shutdown.png
fi
[[ -f $themes/$name/$name.plymouth ]] || { echo "$themes/$name is missing; nothing changed" >&2; exit 1; }

cp -n "$conf" "$conf.before-tar"
plymouth-set-default-theme "$name"

# Every omarchy-settings upgrade copies its own plymouthd.conf over ours. Put the
# theme back before the 90-* hooks build the boot images.
if [[ $name == omarchy ]]; then
  rm -f "$hook"
else
  install -d -m 755 "${hook%/*}"
  cat >"$hook" <<EOF
[Trigger]
Operation = Install
Operation = Upgrade
Type = Package
Target = omarchy-settings
Target = omarchy-settings-dev
Target = plymouth

[Action]
Description = Restoring the $name boot splash...
When = PostTransaction
Exec = /usr/bin/plymouth-set-default-theme $name
EOF
  chmod 644 "$hook"
fi
echo "Boot splash: $(plymouth-set-default-theme). Rebuilding the boot images..."
omarchy-boot-rebuild
