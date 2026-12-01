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
