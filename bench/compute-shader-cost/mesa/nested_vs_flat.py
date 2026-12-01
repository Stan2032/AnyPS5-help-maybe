import sys
n=int(sys.argv[1]); flat=sys.argv[2]=='flat'
out=['#version 450','layout(local_size_x = 32) in;','layout(std430, set = 0, binding = 0) buffer B { uint data[]; } buf;',
'''uint probe(uint t, uint k) {
  uint acc = 0u;
  for (uint i = 0u; i < 8u; ++i) {
    uint v = buf.data[(t * 37u + i + k) & 1023u];
    if (v == k) return acc;
    acc += v;
    if (acc > 4096u) { atomicAdd(buf.data[1000u], 1u); }
  }
  return acc + 1u;
}''','void main() {','  uint t = buf.data[gl_WorkGroupID.x];']
for k in range(n):
    s=f'if (t == {k}u) {{ buf.data[(gl_LocalInvocationID.x + {k}u) & 1023u] = probe(t, {k}u) + probe(t + 1u, {k}u); }}'
    out.append('  '+(s if flat or k==0 else 'else '+s))
out.append('}')
print('\n'.join(out))
