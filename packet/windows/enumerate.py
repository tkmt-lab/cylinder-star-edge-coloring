"""Rebuild all pruning stages, including the data underlying the free-end margin."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'tools'))
from compiler import make_executable

def main(tmp):
    result=json.loads((ROOT/'results.json').read_text())
    log=[]
    def run(args,out):
        with (tmp/out).open('wb') as stream:
            process=subprocess.run([tmp/args[0],*map(str,args[1:])],cwd=tmp,stdout=stream,stderr=subprocess.PIPE,check=True)
        log.extend(process.stderr.decode().splitlines())
        saved=result['output_bytes_and_sha256'][out]
        assert [(tmp/out).stat().st_size,hashlib.sha256((tmp/out).read_bytes()).hexdigest()]==saved,out
    for name in ('patch','join','bits','bands'): make_executable(ROOT,tmp,name)
    run(['patch',3,3,4,3,4,4],'p44.words')
    run(['join',4,4,'x','p44.words'],'p54.words')
    run(['join',5,4,'y','p54.words'],'p55.words')
    last='p55.words'
    for k in range(3):
        out=f'b{k}.words'
        run(['bits',5,5,19,k,0,last],out)
        last=out
    run(['bands',5,5,19,last,'rings.words'],'final.words')
    assert log==result['local_and_band_log']
    assert hashlib.sha256((tmp/'rings.words').read_bytes()).hexdigest()==result['output_bytes_and_sha256']['rings.words'][1]
    print('All window languages, pruning rounds and five-row bands reproduced.')

if not __debug__: raise SystemExit('use normal Python')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder: main(Path(folder))
