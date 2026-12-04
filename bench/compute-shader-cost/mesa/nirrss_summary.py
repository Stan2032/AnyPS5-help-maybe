import collections
import sys

rows = [line.split() for line in open(sys.argv[1]) if line.startswith("NIRRSS ")]
if not rows:
    sys.exit("no NIRRSS lines: build Mesa with nir-pass-rss.patch and run with NIR_PASS_RSS=1")
by_site = collections.defaultdict(lambda: [0, 0, 0.0])
for _, name, site, before, after, hwm, seconds in rows:
    entry = by_site[(name, site.split("/src/")[-1])]
    entry[0] += 1
    entry[1] += int(after) - int(before)
    entry[2] += float(seconds)
print(f"NIR passes: {len(rows)}, time {sum(float(r[6]) for r in rows):.1f} s, peak RSS at the last NIR pass {int(rows[-1][5]) // 1024} MiB")
print("by time:")
for (name, site), (count, grown, seconds) in sorted(by_site.items(), key=lambda item: -item[1][2])[:15]:
    print(f"  {seconds:8.1f} s  {grown // 1024:6d} MiB  x{count:<4d} {name}  {site}")
print("peak RSS jumps of 100 MiB or more:")
peak = 0
for _, name, site, _, _, hwm, seconds in rows:
    mib = int(hwm) // 1024
    if mib - peak >= 100:
        print(f"  {peak} -> {mib} MiB in {name} ({site.split('/src/')[-1]}, {float(seconds):.1f} s)")
    peak = max(peak, mib)
