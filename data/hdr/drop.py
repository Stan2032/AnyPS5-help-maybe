# upper bound for #32547 part 2: no table-header checks at all in the BDA lookup (count is still loaded, address checks stay)
p='core/shader/recompiler/SpirvBackend/src/SpirvBdaLookup.cpp'; s=open(p).read()
i=s.index('DefineBdaLookup'); 
def cut(a,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,'')
cut('    fail(binary(spv::OpULessThan, boolean, length, constant(4)), BdaAbi::FaultReason::InvalidTable);\n')
T=', BdaAbi::FaultReason::InvalidTable},\n'
cut('        {binary(spv::OpINotEqual, boolean, BdaLoadWord(state, constant(0)), constant(BdaAbi::Version))'+T)
cut('        {binary(spv::OpINotEqual, boolean, BdaLoadWord(state, constant(2)), constant(sizeof(BdaAbi::Range)))'+T)
cut('        {binary(spv::OpINotEqual, boolean, BdaLoadWord(state, constant(3)), constant(0))'+T)
cut('        {binary(spv::OpINotEqual, boolean, binary(spv::OpBitwiseAnd, u32, available, constant(7)), constant(0))'+T)
cut('        {binary(spv::OpINotEqual, boolean, count, binary(spv::OpShiftRightLogical, u32, available, constant(3)))'+T)
cut('    const auto available = binary(spv::OpISub, u32, length, constant(4));\n')
cut('    const auto length = state.module.AllocateId();\n    state.module.AddFunction(spv::OpArrayLength, u32, length, state.bdaPagetableVariable, 0u);\n')
open(p,'w').write(s); print('dropped')
