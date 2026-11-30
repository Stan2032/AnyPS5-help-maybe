import struct
import subprocess
import sys


def assemble(lines, wave64):
    args = ["llvm-mc", "-arch=amdgcn", "-mcpu=gfx1013", "-show-encoding"]
    if wave64:
        args.append("-mattr=+wavefrontsize64")
    result = subprocess.run(args, input="\n".join(lines) + "\n", capture_output=True, text=True)
    if result.returncode != 0 or "error" in result.stderr:
        raise SystemExit(result.stderr)
    data = bytearray()
    for line in result.stdout.splitlines():
        if "encoding: [" not in line:
            continue
        data += bytes(int(token, 16) for token in line.split("encoding: [")[1].split("]")[0].split(","))
    if len(data) % 4:
        raise SystemExit("odd encoding length")
    return list(struct.unpack("<%dI" % (len(data) // 4), data))


def callee(index, accesses, stores_every, wave64):
    vcc = "vcc" if wave64 else "vcc_lo"
    lines = [
        "v_lshlrev_b32 v20, 2, v0",
        "v_add_nc_u32 v20, 0x1000, v20",
        f"v_add_co_u32 v10, {vcc}, s12, v20",
        f"v_add_co_ci_u32 v11, {vcc}, s13, 0, {vcc}",
    ]
    for access in range(accesses):
        offset = ((index * 37 + access * 11) % 480) * 4
        lines.append(f"global_load_dword v21, v[10:11], off offset:{offset}")
        lines.append("s_waitcnt vmcnt(0)")
        lines.append(f"v_add_nc_u32 v1, v21, v1")
        lines.append(f"v_xor_b32 v1, {index * 2654435761 % 0xffffffff & 0x7fffffff}, v1")
        if stores_every and (access + 1) % stores_every == 0:
            lines.append(f"global_store_dword v[10:11], v1, off offset:{offset}")
    lines.append("s_waitcnt vmcnt(0)")
    lines.append("s_setpc_b64 s[14:15]")
    return assemble(lines, wave64)


def main():
    count, accesses, stores_every, wave = (int(value) for value in sys.argv[1:5])
    out = sys.argv[5]
    wave64 = wave == 64
    blob = bytearray(struct.pack("<I", count))
    for index in range(count):
        words = callee(index, accesses, stores_every, wave64)
        blob += struct.pack("<QI", 0x10000 * (index + 1), len(words))
        blob += struct.pack("<%dI" % len(words), *words)
    with open(out, "wb") as handle:
        handle.write(blob)


main()
