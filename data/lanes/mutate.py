import subprocess,sys
S='/tmp/claude-0/s/148478877255/scratchpad/wl/v3/'; src=open(S+'LaneImplication.cpp').read()
M={
'wrong_half':("isImmediate(argument(1), half)","isImmediate(argument(1), 1u - half)"),
'any_component':("argument(0)->Opcode() == IrOpcode::Ballot && isImmediate(argument(1), half)","argument(0)->Opcode() == IrOpcode::Ballot"),
'no_forget':("result = Either(low, high);","result = Choose(atomMask(entry.atom), high, low);"),
'forget_low':("result = Either(low, high);","result = low;"),
'first_operand':("if (phi.PhiBlock(index) == predecessor) return","if (true || phi.PhiBlock(index) == predecessor) return"),
'skip_an_edge':("for (const IrBlock* predecessor : order[position]->Predecessors()) {","for (const IrBlock* predecessor : order[position]->Predecessors()) {\n            if (predecessor == order[position]->Predecessors().back() && order[position]->Predecessors().size() > 1u) continue;"),
'once_per_block':("covered[position] = masks.Either(covered[position], fresh);","covered[position] = Always;"),
'entry_ignored':("if (position == 0u) return false;","if (position == 0u) continue;"),
'all_equal':("entry->second = EquivalentValue(program.Resources(), atoms[left], atoms[right], RuntimeReadComparison::SameInstruction);","entry->second = atoms[left]->Opcode() == atoms[right]->Opcode();"),
'nonzero_is_ones':("if (isImmediate(&value, std::numeric_limits<std::uint32_t>::max())) return {Kind::Constant, {}, true};","return {Kind::Constant, {}, true};"),
'any_shift':("return lane != nullptr && lane->Opcode() == IrOpcode::LaneId ? shifted->Argument(0)->Resolve() : nullptr;","return shifted->Argument(0)->Resolve();"),
'any_bound':("argumentBeside(&value, IrOpcode::ULessThan32, 32u)","value.Argument(0)->Resolve()"),
'wrong_side':("return {Kind::Constant, {}, half == 0u};","return {Kind::Constant, {}, half != 0u};"),
'xor_as_or':("case Kind::Xor: return Choose(input(0), Not(input(1)), input(1));","case Kind::Xor: return Either(input(0), input(1));"),
'only_first_half':("half * 32u < program.WaveSize(); ++half","half < 1u; ++half"),
'one_step_back':("waiting = masks.Either(waiting, masks.Before(fresh, *order[position], *predecessor));","waiting = position == positions.At(&block) ? masks.Before(fresh, *order[position], *predecessor) : Never;"),
'substitute_twice':("result = Choose(Of(incoming), high, low);","{ Mask again = Of(incoming); if (again > Always && depth < 8u) { std::unordered_map<Mask, Mask> fresh; again = before(again, block, predecessor, fresh, depth + 1u); } result = Choose(again, high, low); }"),
}
def run(name):
    a,b=M[name]; assert src.count(a)==1,(name,src.count(a)); f=S+f'mut_{name}.cpp'; open(f,'w').write(src.replace(a,b))
    q=subprocess.run(['bash',S+'build.sh',f,S+f'mut_{name}'],capture_output=True,text=True)
    if 'error:' in q.stderr: return name,'DOES NOT COMPILE',q.stderr[q.stderr.index('error:'):][:200]
    try: q=subprocess.run([S+f'mut_{name}','1',sys.argv[1] if len(sys.argv)>1 else '3000','200'],capture_output=True,text=True,timeout=400)
    except subprocess.TimeoutExpired: return name,'TIMEOUT',''
    return name,('caught' if q.returncode==1 else 'NOT CAUGHT' if q.returncode==0 else f'rc {q.returncode}'),q.stdout.strip().split('\n')[-1]
import os
for r in map(run,[m for m in M if len(sys.argv)<3 or m in sys.argv[2:]]):
    print(f'{r[0]:18} {r[1]:12} {r[2]}',flush=True)
