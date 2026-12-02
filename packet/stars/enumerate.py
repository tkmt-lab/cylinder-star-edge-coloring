"""Recompute the five-row library and its physical overlap graph."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import json, sys, tempfile
from pathlib import Path
from patches import star_library
from geometry_check import Geometry,check_physical_belts
from ladder import ladder
from exact import search,records
from states import bounds
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'tools'))
from compiler import make_executable

def main(work):
    for prog in ('squares','join'): make_executable(HERE,work,prog)
    saved=json.loads((HERE/'counts.json').read_text())
    reps,oriented=star_library(work/'tiles')
    assert reps==saved['face_classes'] and oriented==saved['independent_count']['oriented_faces']
    geometry=Geometry()
    stages,table=ladder(work,19,observe=geometry)
    assert stages==saved['stages']
    assert records(table)==[tuple(map(int,line.split())) for line in (HERE/'blocks.tsv').read_text().splitlines()]
    belts,nodes,arcs=search(table,19)
    assert check_physical_belts(19,geometry,belts,nodes,arcs)==len(nodes)
    graph=dict(width=19,belts=belts,interfaces=nodes,arcs=arcs)
    assert json.loads(json.dumps(graph))==json.loads((HERE/'spectrum.json').read_text())
    live=set(range(len(nodes)))
    for expected in saved['walk_starts']:
        assert len(live)==expected
        live={a for a,b in arcs if b in live}
    assert not live and bounds()==saved['row_bounds']
    print(len(belts),'belts;',len(nodes),'interfaces;',len(arcs),'arcs; no four-edge walk.')

if not __debug__: raise SystemExit('use normal Python')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp: main(Path(tmp))
