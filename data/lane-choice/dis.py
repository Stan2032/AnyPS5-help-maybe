"""Disassemble a named constexpr array from a C++ test file."""
import re,subprocess,sys
src=open(sys.argv[1]).read(); name=sys.argv[2]; wave=int(sys.argv[3]) if len(sys.argv)>3 else 32
m=re.search(r'\b'+name+r'\{([^}]*)\}',src); w=[int(x,16) for x in re.findall(r'0x([0-9a-fA-F]+)u',m.group(1))]
t=' '.join(f'0x{b:02x}' for x in w for b in x.to_bytes(4,'little'))
attr='+wavefrontsize32,-wavefrontsize64' if wave==32 else '-wavefrontsize32,+wavefrontsize64'
p=subprocess.run(['llvm-mc-18','-disassemble','-arch=amdgcn','-mcpu=gfx1013',f'-mattr={attr}'],input=t,capture_output=True,text=True); print('\n'.join(l.split('//')[0].split(';')[0].strip() for l in p.stdout.splitlines() if l.strip() and not l.strip().startswith('.')))
