# Installer build reproducibility notes

## Official build command

```powershell
V0.03.00/installer/build.ps1 -Version <version>
```

- `<version>` must equal the version in `V0.03.00/pyproject.toml` and the WinGet manifest `PackageVersion`.
- The script validates version consistency, builds PyInstaller payloads (CLI + GUI), compiles the Inno Setup installer, and prints the installer SHA-256 and size.

## Test build environment (2026-12-12)

| Component | Version |
|---|---|
| Python | 3.12.10 |
| PyInstaller | 6.22.3 |
| PySide6 | 6.12.1 |
| rich | 15.0.0 |
| Inno Setup (ISCC) | Inno Setup 6 (exact subversion unknown; `/ ?` header and file metadata did not report it) |

## Size comparison

| Build | Installer size (bytes) | Delta vs official 0.3.1 |
|---|---:|---:|
| Official 0.3.1 (published) | 47,194,882 | - |
| Test rebuild (2026-12-12, official script) | 47,218,590 | +23,708 bytes (+0.05%) |

A rebuilt installer is not bit-for-bit identical to the published one; its SHA-256 differs. The published SHA-256 in the WinGet manifest must never be replaced by the hash of a test build.

## Caution

Do not rebuild PyInstaller commands by hand (for example with --collect-all PySide6): this produced a ~209 MB installer in a test and is not comparable.
