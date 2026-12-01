# Stan's Windows PC (GTX 1050, Windows 11): setup for Claude via Remote Control
Written 2026-12-01 from AnyPS5 docs/dev/BUILD.md and the Remote Control docs.

## Part 1: connect (Stan, by hand)
1. Install the Claude desktop app and sign in with the same account.
2. Make `C:\a5`. Keep the path short: AnyPS5's build hits the 260-char limit, and the home dir or a hidden dir can't be shared.
3. Settings → Claude Code → Remote Control: turn it on and add `C:\a5`.
4. Keep the app running. Then Claude runs list_computer_folders, then request_computer_folder, and Stan approves.

## Part 2: toolchain (Claude can do this once connected; Stan clicks admin prompts)
1. **NVIDIA driver:** the latest one for the GTX 1050.
2. **Git for Windows** with Bash, 2.56 or newer.
3. **WinLibs GCC 15.2.0:** `x86_64-ucrt-posix-seh`, release `15.2.0posix-14.0.0-ucrt-r7`, unzipped to `C:\tools\winlibs`. It bundles CMake and Ninja.
4. **Python 3.11 or newer:** run it as `py -3`, because `python3` hits the Store alias.
5. **Vulkan SDK** (LunarG), for the validation layer. Optional.
6. Clone: `git clone --recurse-submodules https://github.com/Stan2032/AnyPS5-help-maybe.git C:\a5\anyps5`
7. Build:
   - `$env:PATH="C:\tools\winlibs\mingw64\bin;C:\Program Files\Git\cmd;C:\Program Files\Git\usr\bin;$env:PATH"`
   - `$env:SSL_CERT_FILE="C:\Program Files\Git\ucrt64\etc\ssl\certs\ca-bundle.crt"`
   - `cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ -DBUILD_TESTING=ON`
   - `cmake --build build --parallel`
8. **Security, Stan's decision:**
   - Smart App Control blocks the built unsigned executables, so it must be off for tests. On some Windows builds it can't be turned back on without a reinstall.
   - Defender: exclude `C:\a5\anyps5\build`.

## Uses, in order
1. The GTX 1050 kit (no toolchain needed).
2. AnyPS5 GPU tests on NVIDIA.
3. Measure fork PRs 5 and 6 on a real driver.

## What happened on Stan's PC (2026-12-01, local session)
- **Already there:** Git 2.56 with Bash and `ca-bundle.crt`, with `core.longpaths=true`; Python 3.13 (`py -3`); Smart App Control off (0). Defender already excluded `C:\a5`; `C:\a5\anyps5\build` was added as well.
- **Installed:**
  - WinLibs zip, checked against the release's SHA-256 file. It brings CMake 4.3.1 and Ninja 1.13.2. CMake 4 prints "< 3.10" deprecation warnings for some submodules; they are harmless.
  - Vulkan SDK 1.4.363.1, with a valid LunarG signature, installed with `--root C:\VulkanSDK\1.4.363.1 --accept-licenses --default-answer --confirm-command install`. It registers its layers in HKLM. VK_LAYER_PATH is not needed.
- **Times (Ryzen 5 3600, 6 cores, 16 GB):**
  - full recursive clone: 23 min;
  - configure: 2.5 min;
  - first build with `--parallel 8`: 55 min. Ninja's default would be 14 jobs, too many for 16 GB.
  - Applying a PR commit and rebuilding: 2 min for a .cpp change, 15 min for `State.hpp`.
- **Scripts** are in `setup/windows-scripts/`: configure, build, `run_tests.ps1` (AGENTS.md env; `-Validation`; a junit file plus a -V log; reruns each failure alone) and `parse_ctest.py` (counts, layer inserts, VUID lines, failure text).
  - Example: `pwsh -File run_tests.ps1 -Label main-agc -Regex "^agc_" -Validation -Jobs 6`
  - Logs go to `C:\a5\logs\<label>\`.
- **Gotcha:** PowerShell 7 updated itself from the Store mid-session (7.6.6 to 7.7.0). That broke Claude's PowerShell tool, which keeps a stale path. The workaround is to run `pwsh.exe -File ...` from the Bash tool.
