# Storage bottlenecks on Proton games, and the Mint gaming tuning stack

Use when a Proton game loads slowly, hitches, or the user reports "laggy" while the install sits on an external or spinning disk. Measure before tuning; the GPU and network checks come first (`proton-game-crash-triage` step 6 and 7).

## 1. Identify the device and its link

```bash
lsblk -d -o NAME,ROTA,TRAN,SIZE,MODEL    # ROTA=1 (spinning disk), TRAN=usb
lsusb -t | grep -i mass                  # 480M = USB 2.0, 5000M/10000M = SuperSpeed
# sysfs: walk up from `readlink -f /sys/block/sda` until a `speed` file appears; its value is Mb/s
```

- 480M caps the disk at ~35 MB/s. Move the plug to a blue USB-A 3.x port or the USB-C port. If it stays 480M in every port the cable or enclosure is USB 2.0-only (needs the wide 10-pin micro-B or a USB-C to micro-B cable).
- Nitro AN515-57: every USB-A is 3.x; the USB-C (bus 004, 20000M root) port gave a 5000M link where the USB 2.0 companion had 480M. `lsusb -t` shows a SuperSpeed child only once the device actually enumerates at SuperSpeed.

## 2. Measure real throughput

```bash
time dd if="<big file>" bs=1M count=300 iflag=nocache | wc -c   # cold read, drops cache after each block
```

- On ntfs-3g (fstype `fuseblk`) O_DIRECT is ignored: `iflag=direct` can be served from page cache and report 1.5 GB/s. Use `iflag=nocache` and files not touched this session.
- Live device view from `/sys/block/sda/stat` (space-separated fields counted from 0: f0 read_ios, f2 read_sectors, f4 write_ios, f6 write_sectors, 512 B each). Over dt seconds: `MB/s = sectors*512/dt/1e6`, `kB/req = sectors*512/ios/1000`. Read ~18 MB/s + write ~8-15 MB/s at 240-800 KB per request during a copy = seek-bound HDD read/write alternation, not a bus limit.
- Reference points (5 TB Seagate ST5000LM000, 5400 rpm SMR, USB enclosure): USB 2.0 link 15.6 MB/s; SuperSpeed clean files 111-120 MB/s (War Thunder, Detroit Become Human); 4 GB single-file write test 69.5 MB/s; the same drive serving the game install 20-37 MB/s.

## 3. Same drive, different speed = fragmented install

Read 2-3 big files from another game on that drive and compare with the game's own files. Healthy drive at 100-120 MB/s vs game files at 20-40 MB/s = the install is scattered (ntfs-3g has no defrag tool; `filefrag` needs root and is unsupported on FUSE anyway).

Health check once: `pkexec /usr/sbin/smartctl -d sat -a /dev/sda` (`-d sat` for USB bridges). Healthy: `PASSED`, Reallocated_Sector_Ct 0, Current_Pending 0, Offline_Uncorrectable 0, UDMA_CRC_Error_Count 0, `No Errors Logged`. A slow drive with those numbers is a layout problem, not a dying disk.

## 4. Rewrite the install contiguously (same-library rename + rsync)

Renaming inside the same library keeps `installdir` and `appmanifest_<appid>.acf` unchanged, so Steam needs no config edits.

1. Quit Steam: `DISPLAY=:0 /usr/games/steam -shutdown`, wait until `pgrep -x steam` is empty. Confirm no game process with `nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader`.
2. ```bash
   C="<lib>/steamapps/common"; G="$C/Path of Exile 2"
   mv "$G" "$G.rewritesrc"
   rsync -rlptD --whole-file --stats "$G.rewritesrc/" "$G/"
   ```
   Trailing slashes matter. `-rlptD` (not `-a`) avoids chown chatter on the ntfs-3g mount.
3. A 144 GiB copy runs 2-4 h (read/write alternation ~15-20 MB/s, slower in small-file phases). Run it detached with a log marker, never as a foreground call:
   ```bash
   systemd-run --user --unit=<name> --property=MemoryMax=12G --collect /bin/bash <script>
   ```
   The script appends `START <ts>` ... `RSYNC_EXIT=<rc>` ... `SRC_FILES=.. DST_FILES=..` ... `END <ts>` to a log; the watcher is a tracked background job `while ! grep -q '^END ' <log>; do sleep 20; done` with notify on exit.
4. Verify before deleting: cold-read test on the new copy (step 2) against a control file on the same drive read in the same minute. Right after a ~150 GB copy the WHOLE drive reads slow for roughly an hour (SMR housekeeping): a control file that had read 118 MB/s read 12-18 MB/s at +20 min and the new index 8 MB/s, then by +70 min it recovered (index 86.5 MB/s, bundles 52-78 MB/s). A rewrite is neither confirmed nor failed until the control has recovered; judge the ratio new/control, never absolute MB/s in that window. While the game runs, its `[STARTUP] Game in <n> s` and `[STARTUP] Device in <n> s` lines are a cheap disk gauge (healthy drive: ~5 s / ~35-40 s; the degraded drive: 40-60 s / 250 s). ~100 MB/s -> delete the `.rewritesrc` copy. Still 20-40 MB/s after recovery -> delete the new dir and `mv` the old one back. Zero data loss at every point.
5. Deleting the old `.rewritesrc` is 63k small files on ntfs-3g: it pins the disk at 98% util and will starve a relaunch or a play session. Run it only with the game closed and nobody about to relaunch; `kill -STOP <rm pid>` pauses it, `kill -CONT` resumes.

## 5. Mint gaming stack that survives reboot (one pkexec script)

Batch every root step into one script and run it with the session env so polkit prompts once on screen:

```bash
export DISPLAY=:0 XAUTHORITY=/home/attila/.Xauthority DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
pkexec /bin/bash <script.sh>
```

- **GameMode**: the `gamemode` package being installed does nothing until launch options use it; `gamemoderun` is at `/usr/games/gamemoderun` (not in the agent shell's PATH; `/etc/environment` has `/usr/games` for desktop apps, so still use the absolute path). Enable the user unit: `systemctl --user enable --now gamemoded`. Launch options shape: `ENV=... /usr/games/gamemoderun mangohud %command%`. Verify `/usr/games/gamemoderun true` exits 0.
- **MangoHud**: `apt-get install -y mangohud`; add `mangohud` before `%command%`; toggles with Shift+F12; shows FPS and frametime. Its GPU% reads `/sys/class/drm/card*/device/gpu_busy_percent`, which neither the i915 iGPU nor the NVIDIA proprietary driver exposes on this laptop, so it prints 0% even while nvidia-smi shows 30% util; use `nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw,clocks.gr` as the answer to "is my GPU being used".
- **NTSYNC** (kernel 6.14+): `modinfo -n ntsync` shows the module exists but it is not loaded and `/dev/ntsync` is missing. `modprobe ntsync`; a udev rule `KERNEL=="ntsync", MODE="0666"` (default is root-only); persist the module name in `/etc/modules-load.d/ntsync.conf` so it loads at boot. Proton 11 uses `/dev/ntsync` automatically when it exists. Verify `grep -i ntsync ~/.steam/debian-installation/logs/console-linux.txt`.
- **BFQ + readahead for HDDs**: Ubuntu/Mint kernels ship `bfq.ko` unloaded (`/sys/block/sda/queue/scheduler` shows only none/mq-deadline). `modprobe bfq`; persist `bfq` in `/etc/modules-load.d/bfq.conf`; udev rule `ACTION=="add|change", KERNEL=="sd[a-z]", ATTR{queue/rotational}=="1", ATTR{queue/scheduler}="bfq", ATTR{queue/read_ahead_kb}="4096"`; apply live by writing `bfq` to `/sys/block/sda/queue/scheduler` and `4096` to `/sys/block/sda/queue/read_ahead_kb` (default was 2048).
- **sysctl** `/etc/sysctl.d/99-gaming.conf`: `vm.dirty_bytes=268435456` and `vm.dirty_background_bytes=67108864` (small writeback batches; slow/SMR disks stall on big dirty flushes). `vm.max_map_count=1048576` is already the Mint default, THP is already `madvise`, power profile is already performance (intel_pstate `powersave` + EPP performance is the normal Intel state). Keep `vm.swappiness` at 60 once zram exists.
- **zram**: signal is swap 100 % full at rest while MemAvailable is ~4 GB. `apt-get install -y zram-tools`; **the stock `/etc/default/zramswap` is all comments, and the service then creates only a 256 MB device** - write `ALGO=zstd`, `PERCENT=50`, `PRIORITY=100` into it, `systemctl restart zramswap`, verify `swapon --show` (11.6 GB zram at priority 100, used before the disk swaps; MemAvailable went 4 -> 10 GB).
- **Skip**: `mitigations=off` grub (security for a few %), THP=always, swappiness=10 (wrong with zram), distro kernel swap (Xanmod/CachyOS), ntfs3 kernel driver instead of ntfs-3g (different failure surface, only testable with the drive unmounted).

## 6. What does NOT help on a USB ntfs-3g HDD

Generic HDD checklists (enable AHCI, write caching, noatime, disable services, keep 15-20 % free when it already is) do not apply: AHCI is a SATA concept, the problem is reads, dd spends ~0.02 s CPU per 142 MB, no indexer holds the drive. The levers that measured were the port/link, the contiguous rewrite, and long term moving the game to NVMe: the Nitro AN515-57 has 2x M.2 2280 slots + 1x 2.5 in SATA bay with only one NVMe fitted, so a second NVMe (500 GB class) is the permanent fix.
