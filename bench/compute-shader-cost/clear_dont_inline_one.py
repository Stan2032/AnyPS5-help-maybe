import struct, sys
data = open(sys.argv[1], "rb").read(); target = sys.argv[3]
w = list(struct.unpack("<%dI" % (len(data) // 4), data))
names = {}; at = 5
while at < len(w):
    n, op = w[at] >> 16, w[at] & 0xffff
    if op == 5:
        s = b"".join(struct.pack("<I", x) for x in w[at+2:at+n]).split(b"\0")[0].decode()
        names[w[at+1]] = s
    at += n
at = 5; cleared = 0
while at < len(w):
    n, op = w[at] >> 16, w[at] & 0xffff
    if op == 54 and names.get(w[at+2]) == target and w[at+3] & 2:
        w[at+3] &= ~2; cleared += 1
    at += n
open(sys.argv[2], "wb").write(struct.pack("<%dI" % len(w), *w))
print(target, "cleared", cleared)
