# apply in the worktree root: validate the BDA page-table header once at the start of the shader instead of at the first lookup
R='core/shader/recompiler/SpirvBackend/'
def edit(p,pairs):
    s=open(R+p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+p,'w').write(s)
s=open(R+'src/SpirvBdaLookup.cpp').read()
a=s.index('std::uint32_t DefineBdaTableCountFunction(SpirvEmitterState& state) {'); b=s.index('// (u64 address, u32 bytes, u32 instruction) -> u64 device address')
s=s[:a]+s[b:]
def r(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x[:90]); s=s.replace(x,y)
r('''    if (state.bdaTableCountFunction == 0) state.bdaTableCountFunction = DefineBdaTableCountFunction(state);
''','''    if (state.bdaTableCountVariable == 0) {
        state.bdaTableCountVariable = state.module.DefineInitializedGlobalVariable(TypePointer(state, spv::StorageClassPrivate, TypeU32(state)), spv::StorageClassPrivate, ConstantU32(state, BdaTableInvalid));
        state.module.AddName(state.bdaTableCountVariable, "bda_table_count");
    }
''')
r('state.module.AddFunction(spv::OpFunctionCall, u32, count, state.bdaTableCountFunction);','state.module.AddFunction(spv::OpLoad, u32, count, state.bdaTableCountVariable);')
r('''void DefineBdaAnchorFunction(SpirvEmitterState& state) {''','''void EmitBdaTableCheck(SpirvEmitterState& state) {
    if (state.bdaTableCountVariable == 0) return;
    const auto u32 = TypeU32(state);
    const auto boolean = TypeBool(state);
    const auto length = state.module.AllocateId();
    state.module.AddFunction(spv::OpArrayLength, u32, length, state.bdaPagetableVariable, 0u);
    const auto enough = Binary(state, spv::OpUGreaterThanEqual, boolean, length, ConstantU32(state, 4u));
    const auto word = [&](std::uint32_t index) { return BdaLoadWord(state, Select(state, u32, enough, ConstantU32(state, index), ConstantU32(state, 0u))); };
    const auto same = [&](std::uint32_t left, std::uint32_t right) { return Binary(state, spv::OpIEqual, boolean, left, right); };
    const auto count = word(1u);
    const auto available = Binary(state, spv::OpISub, u32, length, ConstantU32(state, 4u));
    auto valid = enough;
    for (const auto condition : {
             same(word(0u), ConstantU32(state, BdaAbi::Version)),
             same(word(2u), ConstantU32(state, sizeof(BdaAbi::Range))),
             same(word(3u), ConstantU32(state, 0u)),
             same(Binary(state, spv::OpBitwiseAnd, u32, available, ConstantU32(state, 7u)), ConstantU32(state, 0u)),
             same(count, Binary(state, spv::OpShiftRightLogical, u32, available, ConstantU32(state, 3u))),
         }) valid = Binary(state, spv::OpLogicalAnd, boolean, valid, condition);
    state.module.AddFunction(spv::OpStore, state.bdaTableCountVariable, Select(state, u32, valid, count, ConstantU32(state, BdaTableInvalid)));
}

void DefineBdaAnchorFunction(SpirvEmitterState& state) {''')
open(R+'src/SpirvBdaLookup.cpp','w').write(s)
edit('include/SpirvBackend/SpirvEmitterState.hpp',[('    std::uint32_t bdaTableCountFunction = 0;\n    std::uint32_t bdaTableStateVariable = 0;\n','')])
edit('include/SpirvBackend/SpirvBda.hpp',[('void EmitBdaAnchors(SpirvEmitterState& state);\n','void EmitBdaAnchors(SpirvEmitterState& state);\n\nvoid EmitBdaTableCheck(SpirvEmitterState& state);\n')])
edit('src/SpirvModuleEmitter.cpp',[('    EmitBdaAnchors(state);\n','    EmitBdaTableCheck(state);\n    EmitBdaAnchors(state);\n')])
p='core/libs/prx/libSceAgcDriver/tests/BdaShader.cpp'; t=open(p).read()
a="""    EmitLabel(state, state.module.AllocateId());
    SpirvValueEmitContext ctx(state);
"""
assert t.count(a)==2,t.count(a)
open(p,'w').write(t.replace(a,"""    EmitLabel(state, state.module.AllocateId());
    EmitBdaTableCheck(state);
    SpirvValueEmitContext ctx(state);
"""))
