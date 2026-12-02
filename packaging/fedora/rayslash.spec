# Local/distribution RPM builds still run Rust tests by default. CI runs them in
# a separate job and disables only this part of %%check, keeping package checks.
%bcond_without rust_tests
# Direct-download releases use the Cargo release profile's stripped binaries.
# Keep Fedora's normal debug packaging when this opt-in macro is absent.
%if 0%{?rayslash_release_build}
%global debug_package %{nil}
%endif

Name:           rayslash
Version:        0.2.22
Release:        1%{?dist}
Summary:        Fast native Linux desktop launcher
%global         module_host_version 0.1.4
# Supersede standalone host RPMs through 0.1.4-1 without self-obsoleting.
%global         module_host_package_release 2
%ifarch x86_64
%global         module_host_target x86_64-unknown-linux-gnu
%else
%global         module_host_target aarch64-unknown-linux-gnu
%endif

License:        MIT
URL:            https://github.com/rslauncher/rayslash
ExclusiveArch:  x86_64 aarch64
Provides:       rayslash-module-host = %{module_host_version}-%{module_host_package_release}
Provides:       bundled(rayslash-module-host) = %{module_host_version}
Obsoletes:      rayslash-module-host < %{module_host_version}-%{module_host_package_release}
Source0:        %{name}-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.xz
Source2:        https://github.com/rslauncher/rayslash-module-host/releases/download/v%{module_host_version}/rayslash-module-host-v%{module_host_version}-x86_64-unknown-linux-gnu.tar.xz
Source3:        https://github.com/rslauncher/rayslash-module-host/releases/download/v%{module_host_version}/rayslash-module-host-v%{module_host_version}-aarch64-unknown-linux-gnu.tar.xz

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  fontconfig-devel
BuildRequires:  desktop-file-utils
BuildRequires:  appstream

%description
rayslash is a lightweight keyboard-first launcher for Linux desktops. It
searches installed desktop applications and configured folders from a compact
native Slint window. The required sandbox host is included; optional
capabilities are installed separately as modules.

%prep
%autosetup -a 1
install -Dm0644 packaging/fedora/cargo-config.toml .cargo/config.toml
%ifarch x86_64
tar --extract --xz --file %{SOURCE2}
%else
tar --extract --xz --file %{SOURCE3}
%endif

%build
%if 0%{?rayslash_release_build}
# Fedora injects debuginfo=2 and strip=none through RUSTFLAGS, overriding Cargo.
# Keep its hardening/linker flags while avoiding unused debug data in downloads.
export RUSTFLAGS="${RUSTFLAGS:-} -Cdebuginfo=0 -Cstrip=symbols"
%endif
cargo build --release --frozen --jobs 2 -p rayslash

%install
install -Dm0755 "${CARGO_TARGET_DIR:-target}/release/rayslash" %{buildroot}%{_bindir}/rayslash
install -Dm0755 \
  rayslash-module-host-v%{module_host_version}-%{module_host_target}/rayslash-module-host \
  %{buildroot}%{_libexecdir}/rayslash/rayslash-module-host
install -Dm0755 \
  rayslash-module-host-v%{module_host_version}-%{module_host_target}/rayslash-module-compiler \
  %{buildroot}%{_libexecdir}/rayslash/rayslash-module-compiler
install -Dm0644 packaging/linux/dev.rayan6ms.rayslash.desktop %{buildroot}%{_datadir}/applications/dev.rayan6ms.rayslash.desktop
install -Dm0644 icons/rayslash-icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/dev.rayan6ms.rayslash.svg
install -Dm0644 packaging/linux/dev.rayan6ms.rayslash.metainfo.xml %{buildroot}%{_metainfodir}/dev.rayan6ms.rayslash.metainfo.xml

%check
%if %{with rust_tests}
# The packaged thin-LTO graph is no longer needed after %%install. Remove it
# before compiling test harnesses so the two graphs cannot exhaust CI storage.
cargo clean --release
CARGO_PROFILE_RELEASE_LTO=false \
CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16 \
CARGO_PROFILE_RELEASE_STRIP=true \
RUSTFLAGS="-Cdebuginfo=0" \
  cargo test --release --frozen --jobs 2 --workspace
%endif
desktop-file-validate packaging/linux/dev.rayan6ms.rayslash.desktop
appstreamcli validate --no-net packaging/linux/dev.rayan6ms.rayslash.metainfo.xml
test -x %{buildroot}%{_libexecdir}/rayslash/rayslash-module-host
test -x %{buildroot}%{_libexecdir}/rayslash/rayslash-module-compiler

%files
%license LICENSE*
%{_bindir}/rayslash
%{_libexecdir}/rayslash/rayslash-module-host
%{_libexecdir}/rayslash/rayslash-module-compiler
%{_datadir}/applications/dev.rayan6ms.rayslash.desktop
%{_datadir}/icons/hicolor/scalable/apps/dev.rayan6ms.rayslash.svg
%{_metainfodir}/dev.rayan6ms.rayslash.metainfo.xml

%changelog
* Wed Dec 02 2026 RaySlash contributors - 0.2.22-1
- Load XPM desktop icons, including the Albion Online launcher icon.
- Increase the outer window radius from 14 to 16 pixels.

* Wed Dec 02 2026 RaySlash contributors - 0.2.21-1
- Route arithmetic expressions to the Currency module.
- Allow network-enabled modules to return cached results after an HTTP timeout.

* Thu Nov 26 2026 RaySlash contributors - 0.2.20-1
- Pre-filter raster app, opener, picker, and favicon icons in linear premultiplied light at exact physical display pixels.
- Prefer scalable SVGs and high-resolution theme icons over low-resolution bitmaps and enable JPEG icon decoding.
- Refresh scaled bitmap icons on HiDPI scale changes without repopulating hidden-idle caches.

* Sat Oct 31 2026 RaySlash contributors - 0.2.19-1
- Correct module badge bounds and center settings keyword labels.
- Filter favicons at display scale while retaining low-memory software rendering.
- Keep Flatpak opener names visible and use desktop entries for folder forwarding.

* Thu Oct 29 2026 RaySlash contributors - 0.2.18-1
- Restore transparent rounded corners on Wayland while keeping software rendering.
- Align module status and settings keyword badges within their bounds.
- Add optional rustd development tooling and a nonblocking compatibility CI job.

* Thu Oct 29 2026 RaySlash contributors - 0.2.17-1
- Lower resident RAM with software rendering, hidden image cleanup, and bounded caches and search queues.
- Preserve X11 focus-loss dismissal while ignoring the initial unfocused event.

* Fri Oct 09 2026 RaySlash contributors - 0.2.16-1
- Keep background startup off the taskbar by creating native windows only on demand.
- Preserve prepared launcher models and background timer wakeups.

* Fri Oct 09 2026 RaySlash contributors - 0.2.15-1
- Add opt-in startup at login and prepare the launcher before the first shortcut.
- Unify notifications, correct initial window bounds, and reduce retained memory.
- Remove duplicate alternate folder opener choices with equivalent launch commands.

* Tue Sep 29 2026 RaySlash contributors - 0.2.14-1
- Keep the settings control inside the window and preserve newly selected folder sources after adding them.

* Thu Sep 24 2026 RaySlash contributors - 0.2.13-1
- Keep folder picking responsive, expand human number input, and add cancellable scheduled tasks.

* Thu Sep 10 2026 RaySlash contributors - 0.2.12-1
- Refine folder controls, confirm source removal, and display the new app artwork.

* Thu Sep 10 2026 RaySlash contributors - 0.2.11-1
- Improve folder source management, startup icon stability, and CI build performance.

* Mon Aug 31 2026 RaySlash contributors - 0.2.10-1
- Add multi-folder text counter sources and refresh the module catalog when opening Modules.

* Sun Aug 09 2026 RaySlash contributors - 0.2.8-1
- Fix AppImage update restarts, external Electron app launches, and Ctrl+Enter modifier handling.

* Sat Aug 08 2026 RaySlash contributors - 0.2.7-1
- Tighten and align diagnostics, module status, and About layouts.

* Sat Aug 08 2026 RaySlash contributors - 0.2.6-1
- Refine update indicators, diagnostics readability, and release information layout.

* Sat Aug 08 2026 RaySlash contributors - 0.2.5-1
- Add verified in-app updates, update notifications, version information, and live project discovery.

* Thu Aug 06 2026 RaySlash contributors - 0.2.4-1
- Add privacy-conscious application discovery diagnostics and fix Ctrl+Enter input state.

* Sun Jul 26 2026 RaySlash contributors - 0.2.3-1
- Ship the split module compiler, persistent timer notifications, and optimized runtime paths.

* Sun Jul 26 2026 RaySlash contributors - 0.2.2-1
- Polish result stability, ranking, module queries, country time zones, and settings layout.

* Sat Jul 25 2026 RaySlash contributors - 0.2.1-1
- Ship the optimized launcher and host with consistent module icons.

* Fri Jul 24 2026 RaySlash contributors - 0.2.0-2
- Bundle the verified module host and publish one self-contained app RPM.

* Wed Jul 22 2026 RaySlash contributors - 0.2.0-1
- Refine settings and module management and add multi-format release packaging.

* Tue Jul 14 2026 RaySlash contributors - 0.1.1-1
- Publish complete architecture-matched app and module-host package sets.

* Mon Jul 13 2026 RaySlash contributors - 0.1.0-2
- Require the module host and build from vendored dependencies without network access.

* Fri Jul 03 2026 rayan6ms <rayan6ms@example.invalid> - 0.1.0-1
- Initial Fedora packaging.
