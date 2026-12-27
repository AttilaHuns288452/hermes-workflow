# Acer Nitro AN515-57 (Nitro 5, board Scala_TLS)

## What the stock kernel gives you

In-tree `acer_wmi` (Ubuntu/Mint kernel here) provides only:
`/sys/firmware/acpi/platform_profile`, an rfkill node, and `hwmon` fans and
temps. There is NO keyboard backlight LED node, and
`CONFIG_ACER_WMI_PLATFORM` (the in-tree `facer` driver that would add one) is
NOT set in the distro config. Verify before assuming the backlight is
supported: `grep -i CONFIG_ACER /boot/config-$(uname -r)` and
`ls /sys/class/leds/`.

BIOS on the unit: V1.22. Wrongly configured models ship with either
single-colour red or 4-zone RGB under the same product name.

## Driver: acer-wmi-linuwu

DKMS drop-in replacement for `acer_wmi`, built from the platform-drivers-x86
`for-next` tree plus the NitroSense/PredatorSense extensions reverse-engineered
by Linuwu-Sense. Same module name (`acer_wmi`), nothing to blacklist. Needs
kernel >= 6.14 (`BUILD_EXCLUSIVE_KERNEL_MIN`). Built clean on
7.0.0-44-generic.

```bash
git clone --depth 1 https://github.com/adityaruplaha/acer-wmi-linuwu
cd acer-wmi-linuwu
# smoke-build as user, before touching root state
make -C /lib/modules/$(uname -r)/build M=$PWD/src VERSION=$(sed -n 's/^PACKAGE_VERSION="\(.*\)"/\1/p' dkms.conf) modules
sudo dkms add . && sudo dkms install acer-wmi-linuwu/<ver> --force
sudo modprobe -r acer_wmi && sudo modprobe acer_wmi
```

Uninstall (back to stock): `sudo dkms remove acer-wmi-linuwu/<ver> --all`.

Upstream README warns settings are not written to disk (kernel code must not),
so anything the firmware does not retain has to be restored from userspace on
every boot.

## Firmware gate

RGB path needs the WMI GUID directory
`/sys/bus/wmi/devices/7A4DDFE7-5B5D-40B4-8595-4408E0CC7F56` (present on this
unit). Absent means no RGB support at the firmware level, whatever the driver
claims.

## Sysfs after the driver loads

Base: `/sys/devices/platform/acer-wmi/`

| Node | Write format |
| --- | --- |
| `four_zoned_kb/four_zone_mode` | `mode,speed,brightness,direction,red,green,blue` |
| `four_zoned_kb/per_zone_mode` | `RRGGBB,RRGGBB,RRGGBB,RRGGBB,brightness` (zones left to right) |

`mode`: 0 static, 1 breathing, 2 neon, 3 wave, 4 shifting, 5 zoom, 6 meteor,
7 twinkling. `direction`: 1 right to left, 2 left to right. On this model
`speed` 0 freezes most effects, use 1 to 9.

`nitro_sense/` (Nitros; Predators get `predator_sense/` instead):

| Attribute | Meaning |
| --- | --- |
| `fan_speed` | `cpu,gpu` percent, `0` automatic, `100,100` max |
| `battery_limiter` | `1` caps charging at 80% |
| `battery_calibration` | `1` start, `0` stop, keep on AC; clears the limiter |
| `usb_charging` | power-off USB charging threshold, `0` off |
| `backlight_timeout` | `1` turns the keyboard backlight off after 30 s idle |
| `cool_boost` | `1` temporarily raises fan speed |
| `win_key_lock` | `1` disables Windows/menu keys |
| `battery_boost` | read-only firmware state |
| `version` | package version, read by DAMX |

Per-key RGB keyboards are not supported by this driver.

## First boot after MOK enrolment

Check the loaded copy is the DKMS one, not the in-tree fallback:

```bash
modinfo -F filename acer_wmi    # must resolve under updates/dkms/
ls /sys/devices/platform/acer-wmi/four_zoned_kb/
```

If those attributes exist and accept a colour but the keyboard stays red, the
unit is the single-colour SKU, not a driver fault. If the attributes exist but
`four_zone_mode` writes are ignored, drive `per_zone_mode` instead.

## Helper

`scripts/nitro-kb.sh` (installed as `~/.local/bin/nitro-kb`) sets a colour or
effect and reads the value back. Usage:

```
nitro-kb 4287f5             all zones, one colour
nitro-kb 4287f5 60          with 60% brightness
nitro-kb ff0000,00ff00,0000ff,ff00ff   per zone
nitro-kb mode 1 5 100 1     breathing, speed 5, 100%, right to left
nitro-kb off
```
