---
name: linux-hardware-troubleshooting
description: Use when laptop backlight, RGB, or fan control fails.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linux, hardware, sysfs, dkms, secure-boot, laptop]
    related_skills: [linux-gui-automation]
---

# Linux laptop hardware: enablement and control

## When to Use

- A laptop feature works on Windows but has no Linux control: keyboard
  backlight or RGB, fan speed, battery charge limit, power profiles.
- `/sys/class/leds/` or `/sys/class/hwmon/` has no node for hardware the spec
  sheet advertises.
- An out-of-tree kernel module installs but will not load, or a DKMS package
  must replace an in-tree driver of the same name.
- Not for display brightness (`/sys/class/backlight`, normally already works)
  and not for GPU driver installation.

## Ground rule

Vendor hardware (keyboard backlight and RGB, fan curves, battery charge limit,
power profiles) is reached through sysfs nodes that exist ONLY when a driver
created them. Governing rule: **establish what the kernel actually exposes
before installing or writing anything.** A missing node is not a
misconfiguration, it is an absent interface, and no userspace setting can
create it.

## Step 1: ground truth from sysfs, never from the model name

```bash
DMID=/sys/devices/virtual/dmi/id
cat $DMID/sys_vendor $DMID/product_name $DMID/board_name $DMID/bios_version
ls /sys/class/leds/                      # *::kbd_backlight appears here if supported
ls /sys/class/hwmon/*/name | xargs -I{} sh -c 'echo {}: $(cat {})'
ls /sys/bus/platform/drivers/            # which platform drivers are bound
lsmod | grep -i <vendor>
for d in /sys/bus/wmi/devices/*/; do printf '%s -> ' "$(basename $d)"; cat $d/modalias; done
```

Then read what the RUNNING kernel was built with:
`grep -i 'CONFIG_<VENDOR>' /boot/config-$(uname -r)`.

A vendor platform driver absent from that config does not exist on this
kernel, however confidently the distro or the laptop's spec sheet implies
otherwise. That single grep separates "configure it" from "install a driver
or stop", and it is faster than any forum search.

Before installing, confirm the firmware side is there too: driver READMEs name
the WMI GUID or ACPI HID they bind to. Check `/sys/bus/wmi/devices/<GUID>` or
`/sys/bus/acpi/devices/<HID>` exists. Missing GUID means the firmware has
nothing to talk to and the module will load and do nothing.

## Step 2: Secure Boot gate BEFORE any out-of-tree module

```bash
mokutil --sb-state
sudo mokutil --list-enrolled | grep -i subject
```

An enrolled distribution CA does NOT sign your module. If the only subject is
the vendor/distro CA, every self-built module is rejected at load with
`Key was rejected by service`, even though `dkms install` reported success and
signed the file. Ubuntu and Mint ship the key already at
`/var/lib/shim-signed/mok/MOK.{priv,der}`; it just is not enrolled.

Correct order, so the driver is never left half-swapped:

1. Queue the key: `mokutil --import /var/lib/shim-signed/mok/MOK.der`.
   Non-interactively: `printf 'pw\npw\n' | mokutil --import <der>`, one
   password typed twice. Confirm with `mokutil --list-new` showing
   `Secure Boot Module Signature key`.
2. Install the module now (it is staged for the next boot).
3. Enrolment itself needs the human at the machine: reboot, blue MOK manager,
   `Enroll MOK` > `Continue` > `Yes` > password. Hand the user the password and
   stop. Never reboot their machine for them.

Scoped to the module only: DKMS signs with the same MOK, so this one enrolment
unblocks every future out-of-tree module (NVIDIA DKMS, vendor WMI, filesystems).

## Step 3: build in scratch, then DKMS

Don't discover kernel incompatibility from the root install. Compile as the
user first:

```bash
make -C /lib/modules/$(uname -r)/build M=$PWD/src VERSION=<ver> modules
```

Then `sudo dkms add . && sudo dkms install <pkg>/<ver> --force`.

A DKMS drop-in replacement lands in
`/lib/modules/$(uname -r)/updates/dkms/` and SHADOWS the in-tree module of the
same name. So if the new module then fails to load, the stock driver is gone
too and the hardware is dead until you restore it. Recovery, verify included:

```bash
sudo dkms remove <pkg>/<ver> --all && sudo depmod -a && sudo modprobe <module>
lsmod | grep <module>
```

Run that recovery the moment a load fails. Never leave the machine without its
stock driver while waiting for a reboot.

## Step 4: verify, then persist

- After load, list the new sysfs directory: attributes existing is the only
  proof the driver bound to this firmware.
- Write a value, then READ IT BACK. Firmware clamps, ignores, or echoes a
  cached value; a successful `echo` proves nothing.
- Vendor settings usually do not survive reboot. Persist with a systemd oneshot
  service ordered after the module loads, not a login script.

## Pitfalls

- **One model number, several hardware variants.** Test the interface, never
  the spec sheet: write a colour and read it back. A keyboard with the RGB
  attributes present but only red LEDs accepts writes silently and shows
  nothing. Report which variant the machine is instead of claiming success.
- **Don't drop to raw EC writes while a maintained WMI/Acpi driver exists.**
  EC offsets are BIOS-version specific and a wrong byte moves fan and power
  limits, not just LEDs. EC pokes are the last resort, for a model with no
  driver and a known-good register map.
- **Read the driver's support matrix for model AND BIOS version.** "Supports
  Nitro 5" with tested-on BIOS 1.14 is a weaker claim than it looks; prefer a
  driver whose README lists your exact product string, and say so honestly.
- **Root escalation from an agent shell.** Terminals have no tty, so `sudo -n`
  fails and a `sudo -n cmd || fallback` chain silently yields empty output that
  reads as "the hardware has no data". Run privileged work as one
  `pkexec <script>` (a real password dialog) and judge success from the
  script's own output, not its exit status. For GUI-launched prompts see
  `linux-gui-automation`.
- **Verify the reloaded module is the new one.** `lsmod` showing the name is
  not enough: `modinfo -F filename <module>` must resolve under
  `updates/dkms/`. An in-tree copy that survived the remove looks identical in
  `lsmod` and explains every "driver is installed but nothing appeared" report.

## Support files

- `references/acer-nitro.md` : Acer Nitro AN515-57 map, driver package, sysfs
  attribute formats, WMI GUID check.
- `scripts/nitro-kb.sh` : backlight/RGB helper for the above, reads back what
  the firmware took.
