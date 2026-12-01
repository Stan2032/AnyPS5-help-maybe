import collections
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

INSERT = 'Insert instance layer "VK_LAYER_KHRONOS_validation"'
NOTFOUND = "was not found but was requested by env var VK_INSTANCE_LAYERS"
FAIL_HINTS = re.compile(r"(FAIL|fail|Assert|assert|expected|Expected|error|Error|mismatch|abort|terminate|exception|VUID-|timeout|Timeout|SEGV|0xc0000)")


def junit_status(path):
    out = {}
    root = ET.parse(path).getroot()
    for tc in root.iter("testcase"):
        name = tc.get("name")
        st = tc.get("status", "run")
        if tc.find("failure") is not None:
            st = "failed"
        elif tc.find("skipped") is not None or st == "notrun":
            st = "skipped"
        elif st == "disabled":
            st = "disabled"
        else:
            st = "passed"
        out[name] = (st, float(tc.get("time", "0") or 0))
    return out


def per_test_output(log_path):
    names = {}
    lines = collections.defaultdict(list)
    start_re = re.compile(r"^\s*Start\s+(\d+): (\S+)")
    res_re = re.compile(r"Test\s+#(\d+): (\S+) \.+")
    out_re = re.compile(r"^(\d+): (.*)$")
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            m = start_re.match(line)
            if m:
                names[m.group(1)] = m.group(2)
                continue
            m = res_re.search(line)
            if m:
                names[m.group(1)] = m.group(2)
                continue
            m = out_re.match(line)
            if m:
                lines[m.group(1)].append(m.group(2))
    by_name = {}
    for num, ls in lines.items():
        by_name[names.get(num, "#" + num)] = ls
    return by_name


def summarize(run_dir):
    st = junit_status(os.path.join(run_dir, "junit.xml"))
    outs = per_test_output(os.path.join(run_dir, "ctest.log"))
    counts = collections.Counter(s for s, _ in st.values())
    inserted = [n for n, ls in outs.items() if any(INSERT in l for l in ls)]
    notfound = [n for n, ls in outs.items() if any(NOTFOUND in l for l in ls)]
    vuid_tests = {}
    vuid_ids = collections.Counter()
    for n, ls in outs.items():
        v = [l for l in ls if "VUID-" in l]
        if v:
            vuid_tests[n] = len(v)
            for l in v:
                for vid in set(re.findall(r"VUID-[A-Za-z0-9_\-]+", l)):
                    vuid_ids[vid] += 1
    print(f"tests={len(st)} " + " ".join(f"{k}={counts[k]}" for k in ("passed", "failed", "skipped", "disabled")))
    print(f"tests_with_layer_insert={len(inserted)} tests_with_layer_not_found={len(notfound)}")
    print(f"vuid_lines_total={sum(vuid_tests.values())} tests_with_vuid={len(vuid_tests)}")
    for vid, c in vuid_ids.most_common():
        print(f"  {vid}: {c} lines")
    for n, c in sorted(vuid_tests.items()):
        print(f"  vuid_in {n}: {c} lines ({st.get(n, ('?',))[0]})")
    failed = sorted(n for n, (s, _) in st.items() if s == "failed")
    print("FAILED:")
    for n in failed:
        print(f"  {n} ({st[n][1]:.1f} s)")
    solo = {}
    for p in sorted(glob.glob(os.path.join(run_dir, "solo-*.xml"))):
        for n, v in junit_status(p).items():
            solo[n] = v
    if solo:
        print("SOLO RERUN:")
        for n in failed:
            if n in solo:
                print(f"  {n}: {solo[n][0]} ({solo[n][1]:.1f} s)")
    print("FAILURE DETAIL (from the parallel sweep):")
    for n in failed:
        ls = outs.get(n, [])
        hits = [l for l in ls if FAIL_HINTS.search(l) and "Insert instance layer" not in l and "LAYER" not in l.split(":")[0]]
        print(f"--- {n}")
        for l in (hits[-12:] if hits else ls[-12:]):
            print("    " + l[:400])
    skipped = sorted(n for n, (s, _) in st.items() if s == "skipped")
    print(f"SKIPPED ({len(skipped)}):")
    for n in skipped:
        print(f"  {n}")


if __name__ == "__main__":
    summarize(sys.argv[1])
