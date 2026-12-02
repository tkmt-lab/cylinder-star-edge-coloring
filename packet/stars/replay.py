"""Rebuild every archived formula and check both verdicts serially."""
import csv, gzip, json, subprocess, sys, tarfile, tempfile
from pathlib import Path
from collections import defaultdict
from formulas import missing, recurrence, rotations, sha
from rup import check
EVIDENCE=Path(__file__).resolve().parent
CAKE=[EVIDENCE.parent/'tools/cake_lpr','--CML_HEAP_SIZE=192','--CML_STACK_SIZE=16']
if not __debug__: raise SystemExit('use normal Python')
def replay(work):
    spectrum=json.loads((EVIDENCE/'spectrum.json').read_text())
    blocks=[tuple(map(int,line.split())) for line in (EVIDENCE/'blocks.tsv').read_text().splitlines()]
    width=spectrum['width']
    listed=rotations(spectrum['belts'])
    left=defaultdict(list)
    for i,row in enumerate(blocks):left[row[0]].append(i)
    def formulas():
        for i in range(len(blocks)):
            cnf,_=missing(blocks,width,i,listed,left)
            yield f'root-{i:04}',cnf
        yield 'recurrent',recurrence(len(spectrum['interfaces']),spectrum['arcs'])
    inp,proof=work/'replay.cnf',work/'replay.lrat'
    done=0
    with gzip.open(EVIDENCE/'checks.tsv.gz','rt') as log,tarfile.open(EVIDENCE/'proofs.tar.gz',mode='r|gz') as tar:
        rows=csv.DictReader(log,delimiter='\t')
        for (name,cnf),row,member in zip(formulas(),rows,tar,strict=True):
            assert row['case']==name and member.isfile() and member.name==name+'.lrat'
            cnf.write(inp)
            assert sha(inp)==row['cnf_sha256'] and int(row['clauses'])==len(cnf.cs) and int(row['variables'])==cnf.n
            proof.write_bytes(tar.extractfile(member).read())
            assert sha(proof)==row['lrat_sha256'] and proof.stat().st_size==int(row['bytes'])
            a,d=check(inp,proof)
            assert (a,d)==(int(row['RUP_add']),int(row['deleted']))
            result=subprocess.run([*CAKE,inp,proof],capture_output=True)
            assert result.returncode==0 and b's VERIFIED UNSAT' in result.stdout.splitlines()
            assert row['cake_result'] == 'VERIFIED UNSAT' and row['rup_result'] == 'RUP ACCEPT' and int(row['cake_exit']) == 0
            done+=1
    print('Replayed',done,'proofs with both checkers.')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: replay(Path(d))
