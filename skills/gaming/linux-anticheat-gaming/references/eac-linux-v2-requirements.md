# EAC Linux v2: the eight checks

A game protected by EAC Linux v2 runs these at every protected launch. Fail =
error message, never a ban.

| # | Requirement | Probe | Passing value |
|---|---|---|---|
| 1 | Signed kernel and modules, well-known keys | distro kernel package; `modinfo -F signer <mod>` | distro key for out-of-tree modules; in-tree modules may report the kernel build key |
| 2 | TPM 2.0 present and enabled | `cat /sys/class/tpm/tpm0/tpm_version_major` | `2` |
| 3 | Secure Boot on, distro keys | `mokutil --sb-state` | `SecureBoot enabled` |
| 4 | Measured boot | `/sys/kernel/security/tpm0/binary_bios_measurements`; PCR 8/9 | event log present, PCR 8/9 non-zero |
| 5 | IOMMU on, passthrough off | `ls /sys/class/iommu/`; `cat /sys/kernel/iommu_groups/*/type \| sort -u` | non-empty; `DMA` or `DMA-FQ` |
| 6 | Kernel lockdown integrity | `cat /sys/kernel/security/lockdown` | `[integrity]` |
| 7 | kexec disabled | `cat /proc/sys/kernel/kexec_load_disabled` | `1` |
| 8 | BPF LSM active | `cat /sys/kernel/security/lsm` | list contains `bpf` |

Kernel command line that covers 5-8:

```
lockdown=integrity iommu.passthrough=0 intel_iommu=on sysctl.kernel.kexec_load_disabled=1
```

Add an `lsm=` list only if `bpf` is absent from the active LSM list.

## Well-known Secure Boot keys

- Canonical Ltd. Master Certificate Authority (Ubuntu, Linux Mint, derivatives)
- Fedora Secure Boot CA (Fedora, Silverblue)
- Universal Blue (Bazzite, Bluefin, Aurora)
- Debian Secure Boot CA
- openSUSE Secure Boot CA, SUSE Linux Enterprise Secure Boot CA
- Rocky Linux Secure Boot Root CA, AlmaLinux Secure Boot CA
- Microsoft UEFI CA (signs shim)

Every enrolled MOK must be on this list. A machine-owner key generated on the
host for DKMS modules is not, and enrolling it fails the check even if the
module then loads.

## Notes

- Checks run only for the boot session that launches the game. A separate
  compliant boot entry is a valid strategy for custom kernels; custom keys
  belong in the Secure Boot db (not MOK) for the other entries.
- Steam Deck and SteamOS lack the Secure Boot support this needs. VMs generally
  cannot pass the attestation path either.
- GRUB and systemd-boot usually perform the measurements by default. Confirm
  PCR 8/9 are non-zero before changing the bootloader.
- Publisher references: the EOS technical post
  `onlineservices.epicgames.com/news/introducing-easy-anti-cheat-linux-v2`
  lists all eight requirements and the key list; the player guide at
  `easy.ac/support/articles#linux-setup` is Cloudflare-gated for headless
  fetches.
