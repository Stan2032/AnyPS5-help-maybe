import os,pty,re,subprocess,sys,time,signal
S='/tmp/claude-0/s/148478877255/scratchpad'
pid,fd=pty.fork()
if pid==0: os.execvp('bash',['bash',f'{S}/pair/trial.sh','cancel','m20','c20'])
out=b''; sent=None; t0=time.time()
os.set_blocking(fd,False)
while True:
    try: b=os.read(fd,65536)
    except BlockingIOError: b=None
    except OSError: break
    if b==b'': break
    if b: out+=b
    if sent is None and b'capture 2 of 8' in out and time.time()-t0>14 and out.split(b'capture 2 of 8')[1].count(b'flip fixture')>=2:
        time.sleep(2); os.write(fd,b'\x03'); sent=time.time()
    if time.time()-t0>90: print('TIMEOUT'); break
    time.sleep(0.05)
_,st=os.waitpid(pid,0); print('exit',os.waitstatus_to_exitcode(st),'seconds after ctrl+c',round(time.time()-(sent or t0),1))
print(re.sub(rb'\r','' .encode(),out).decode(errors='replace')[-500:])
