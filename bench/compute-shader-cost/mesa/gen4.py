#!/usr/bin/env python3
"""gen4.py D K CALLEVERY LOOP > out.spvasm
Nested-if shader (D levels, K if/phi diamonds per level) where every CALLEVERY-th diamond's then-block calls a
DontInline uint(uint) helper with an early return (two OpReturnValue), so inlining leaves one return_tmp per call,
deep inside the nesting. LOOP=1 wraps the whole nest in a loop with a run-time trip count.
"""
import sys
D, K, EVERY, LOOP = (int(a) for a in sys.argv[1:5])
PRIV = int(sys.argv[5]) if len(sys.argv) > 5 else 0
o = []; w = o.append
w("""OpCapability Shader
OpMemoryModel Logical GLSL450
OpEntryPoint GLCompute %main "main" %gid
OpExecutionMode %main LocalSize 64 1 1
OpDecorate %gid BuiltIn GlobalInvocationId
OpDecorate %rta ArrayStride 4
OpMemberDecorate %Buf 0 Offset 0
OpDecorate %Buf Block
OpDecorate %buf DescriptorSet 0
OpDecorate %buf Binding 0
%void = OpTypeVoid
%uint = OpTypeInt 32 0
%bool = OpTypeBool
%v3uint = OpTypeVector %uint 3
%rta = OpTypeRuntimeArray %uint
%Buf = OpTypeStruct %rta
%pBuf = OpTypePointer StorageBuffer %Buf
%puint = OpTypePointer StorageBuffer %uint
%pin = OpTypePointer Input %v3uint
%fnvoid = OpTypeFunction %void
%fnuu = OpTypeFunction %uint %uint
%ppriv = OpTypePointer Private %uint
%buf = OpVariable %pBuf StorageBuffer
%gid = OpVariable %pin Input
%c0 = OpConstant %uint 0
%c1 = OpConstant %uint 1
%c3 = OpConstant %uint 3
%c7 = OpConstant %uint 7
%c100 = OpConstant %uint 100""")
for q in range(PRIV):
    w(f"%g{q} = OpVariable %ppriv Private %c0")
for c in range(1, 1001):
    w(f"%k{c} = OpConstant %uint {c}")
w("""%f = OpFunction %uint DontInline %fnuu
%fx = OpFunctionParameter %uint
%fentry = OpLabel
%fc = OpULessThan %bool %fx %c100
OpSelectionMerge %fm None
OpBranchConditional %fc %fearly %fm
%fearly = OpLabel
OpReturnValue %c7
%fm = OpLabel
%fr = OpIMul %uint %fx %c3
OpReturnValue %fr
OpFunctionEnd
%main = OpFunction %void None %fnvoid
%entry = OpLabel
%g = OpLoad %v3uint %gid
%i = OpCompositeExtract %uint %g 0
%p = OpAccessChain %puint %buf %c0 %i
%v = OpLoad %uint %p""")
n = 0
def const(x): return f"%k{x % 1000 + 1}"
cur, block = "%v", "%entry"
if LOOP:
    w("OpBranch %lh")
    w("%lh = OpLabel")
    w("%li = OpPhi %uint %c0 %entry %linext %lcont")
    w("%lv = OpPhi %uint %v %entry %lvnext %lcont")
    w("OpLoopMerge %lmerge %lcont None")
    w("OpBranch %lbody")
    w("%lbody = OpLabel")
    cur, block = "%lv", "%lbody"
stack = []; calls = 0
for lvl in range(D + 1):
    for _ in range(K):
        n += 1
        w(f"%b{n} = OpULessThan %bool {cur} {const(n * 7919)}")
        w(f"OpSelectionMerge %m{n} None")
        w(f"OpBranchConditional %b{n} %t{n} %m{n}")
        w(f"%t{n} = OpLabel")
        if EVERY and n % EVERY == 0:
            w(f"%call{n} = OpFunctionCall %uint %f {cur}")
            w(f"%a{n} = OpIAdd %uint %call{n} {const(n * 104729)}")
            calls += 1
        else:
            w(f"%a{n} = OpIAdd %uint {cur} {const(n * 104729)}")
        for q in range(PRIV):
            w(f"OpStore %g{q} %a{n}")
        w(f"OpBranch %m{n}")
        w(f"%m{n} = OpLabel")
        w(f"%v{n} = OpPhi %uint %a{n} %t{n} {cur} {block}")
        cur, block = f"%v{n}", f"%m{n}"
    if lvl == D: break
    n += 1
    w(f"%b{n} = OpULessThan %bool {cur} {const(n * 31)}")
    w(f"OpSelectionMerge %m{n} None")
    w(f"OpBranchConditional %b{n} %t{n} %m{n}")
    w(f"%t{n} = OpLabel")
    stack.append((n, cur, block)); block = f"%t{n}"
while stack:
    h, hv, hb = stack.pop()
    w(f"OpBranch %m{h}")
    w(f"%m{h} = OpLabel")
    w(f"%v{h} = OpPhi %uint {cur} {block} {hv} {hb}")
    cur, block = f"%v{h}", f"%m{h}"
if LOOP:
    w("OpBranch %lcont")
    w("%lcont = OpLabel")
    w(f"%lvnext = OpCopyObject %uint {cur}")
    w("%linext = OpIAdd %uint %li %c1")
    w("%lcond = OpULessThan %bool %linext %i")
    w("OpBranchConditional %lcond %lh %lmerge")
    w("%lmerge = OpLabel")
    cur = "%lv"
for q in range(PRIV):
    w(f"%gl{q} = OpLoad %uint %g{q}")
    w(f"%gs{q} = OpIAdd %uint {cur} %gl{q}")
    cur = f"%gs{q}"
w(f"OpStore %p {cur}")
w("OpReturn")
w("OpFunctionEnd")
sys.stderr.write(f"calls={calls}\n")
print("\n".join(o))
