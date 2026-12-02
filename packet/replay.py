"""Replay the physical colourings, selector records and window certificates."""
import hashlib, gzip, json, os, sys, subprocess, tarfile, tempfile
from pathlib import Path
if not __debug__: raise SystemExit("Use normal Python")
ROOT=Path(__file__).resolve().parent

def require(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE).stdout


def py(path, *args):
    return run(sys.executable, "-B", path, *map(str, args))


def width11(p, members, artifacts):
    cnf = py(p["match-generator"], 9, "--matching")
    Path("matching.cnf").write_bytes(cnf)
    require(len(cnf) == artifacts["matching.cnf"]["bytes"] and
            sha(cnf) == artifacts["matching.cnf"]["sha256"], "matching.cnf bytes")
    lines = [line for line in cnf.splitlines() if not line.startswith(b"c")]
    require(lines[0] == b"p cnf 5973 66710" and len(lines[1:]) == 66710, "matching.cnf clauses")

    require(b"s VERIFIED UNSAT" in members["match-logs!matching.check"].read_bytes().splitlines(), "matching receipt")
    require(b"empty clause not derived" in members["match-logs!matching.reject"].read_bytes(), "control")
    print("matching.cnf", len(cnf), sha(cnf))
    free_digest = sha(p["free-cnf"].read_bytes())
    master_digests = {name: h for h, name in
                      (line.split() for line in p["master-hashes"].read_text().splitlines())}
    require(master_digests == {"free9.cnf": free_digest,
            "free9.lrat": artifacts["free9.lrat"]["sha256"]}, "master pair digests")

    print(py(p["audit11"], p["free-cnf"]).decode().strip())

    def records(name):
        return [json.loads(line) for line in gzip.decompress(p[name].read_bytes()).splitlines()]

    parts = {name: h for h, name in (line.split() for line in p["part-hashes"].read_text().splitlines())}
    cases = records("part-list")
    links = records("representatives")
    cases_by_id = {rec["index"]: rec for rec in cases}
    require(len(cases) == len(cases_by_id) == len(parts) == len(links) == 2279, "part counts")
    require({rec["j"] for rec in links} == set(range(2279)), "representative coverage")
    for rec in links:
        j = rec["j"]
        case = cases_by_id[j]
        require(case["part"] == rec["part_sha256"] == parts[f"parts/{j}.part"], f"part {j}")
        require(case["cnf"] == rec["case_sha256"] and case["rc"] == 20 and
                case["ring"] == rec["word"] and rec["joined_unit"] == -rec["selector"], f"case {j}")
        require(rec["joined_unit_id"] == rec["joined_first_id"] + case["additions"] - 1,
                f"joined interval {j}")
        for field in ("cake_accepted", "independent"):
            link, fragment = rec[field].split("#/")
            require((p["representatives"].parent / link).resolve() == p["master-check"] and
                    fragment == field, f"receipt {j} {field}")
    directory = p["master-check"].parent
    require((directory/"matching-solver.txt").read_text().splitlines()==["s UNSATISFIABLE"], "matching solver")
    require(json.loads((directory/"assembly.json").read_text())["joined_sha256"]==master_digests, "assembly fingerprints")
    log = (directory/"assembly.log").read_bytes()
    require(log == (directory/"independent.log").read_bytes() and b"s VERIFIED UNSAT" in log.splitlines(), "independent joined-proof replay")
    saved = json.loads(p["master-check"].read_text())
    require(saved["cake_accepted"]["rc"] == 0 and
            saved["cake_accepted"]["stdout"].strip() == "s VERIFIED UNSAT", "cake receipt")
    rup = json.loads(saved["independent"]["stdout"])
    require(saved["independent"]["rc"] == 0 and rup["additions"] == 27992022 and
            rup["empty_clause_id"] == 28044583, "RUP receipt")

    require(sum(rec["bytes"] for rec in cases) == 2700523122, "part size records")
    print("2279 part records and selector links agree. Two saved master verdicts, empty ID 28044583.")


def width19(p, members):
    """Check all expanded window certificate members against the saved enumeration."""
    result = json.loads(p["results"].read_text())
    work = members["certs!rings.words"].parent
    for path in work.iterdir():
        data = path.read_bytes()
        require([len(data), sha(data)] == result["output_bytes_and_sha256"][path.name], path.name)
    actual = json.loads(py(p["band-checker"], work))
    require(actual == json.loads(p["band-count"].read_text()), "band audit")
    print("Band audit", actual)
    topology = py(p["graph-checker"], work / "rings.words", "graph.cnf", 19, 5).decode().splitlines()
    require(topology == result["graph_check"], "graph structure")
    print(*topology, sep="\n")
    require(Path("graph.cnf").read_bytes() == (work / "recurrence.cnf").read_bytes(), "recurrence formula")
    require(py(p["grid"], 19, 3, 1, 1) == (work / "t3.cnf").read_bytes(), "torus formula")
    for stem in ("t3", "recurrence"):
        args = (work / (stem + ".cnf"), work / (stem + ".lrat"))
        expected = result["proofs"][stem]
        rup = py(p["rup"], *args).decode().strip()
        cake = run(p["cake"], "--CML_HEAP_SIZE=512", "--CML_STACK_SIZE=64", *args).decode().strip()
        require(cake == expected["cake"] == "s VERIFIED UNSAT" and
                rup == f"VERIFIED RUP {expected['rup_additions']}", stem)
        print(stem, cake, rup)
    rounds = [int(line.split()[-1]) for line in result["local_and_band_log"] if " rounds " in line]
    margin = sum(rounds)
    longest = int(topology[-1].split()[-1])
    bound = 2*margin + 4 + longest + 1
    require(result["bounds"] == dict(margin_each_end=margin, longest_path=longest, N0=bound), "D2")
    print(f"Margins {margin} + {margin}, maximum path {longest}, sufficient height from window margins {bound}.")



def physical():
    sys.path.insert(0,str(ROOT/'witnesses'))
    from verify import parse, graph, check
    def witness(key,w,h,factor):
        rows=parse((ROOT/'witnesses'/(key+'.txt')).read_text(),w,h,factor)
        check(graph(rows))
        return rows
    witness('p8',11,8,'P')
    seeds={w:witness('w'+str(w),w,12,'C') for w in (4,13,21,22,23,31,35)}
    for w in (13,21,22,23):
        sub=[(h[:3]+h[-1],v[:4]) for h,v in seeds[w]]
        check(graph(sub))
        if w==13:
            extended=[(a+h,b+v) for (a,b),(h,v) in zip(sub,seeds[w])]
            assert check(graph(extended))==[10200,204]
        else:
            assert sub==seeds[4]
    for k in (2,3):
        assert seeds[23+4*k]==[(a*k+h,b*k+v) for (a,b),(h,v) in zip(seeds[4],seeds[23])]
    for h in (14,16):
        rows=witness('p'+str(h),19,h,'P')
        for n in range(3,h+1):
            prefix=rows[:n-1]+[(rows[n-1][0],'')]
            adj=graph(prefix)
            counts=check(adj)
            if n in (14,15,16):
                print('width 19, height',n,'edges',sum(map(len,adj.values()))//2,'paths and cycles',*counts)
            if n==15:
                data=('/'.join(a+'|'+b for a,b in prefix)+'\n').encode()
                assert sha(data)==ARTIFACTS['P15 prefix']['sha256']
    broken=list(rows)
    h,v=broken[0]
    broken[0]=(h[-1]+h[1:],v)
    try: check(graph(broken))
    except ValueError: pass
    else: raise ValueError('accepted altered witness')

def main():
    with tempfile.TemporaryDirectory() as temp:
        os.chdir(temp)
        physical()
        paths={key:ROOT/value for key,value in SOURCES.items()}
        members={key:ROOT/value for key,value in RECEIPTS.items()}
        width11(paths,members,ARTIFACTS)
        with tarfile.open(paths['certs']) as t:
            expected={'b2.words','rings.words','recurrence.cnf','recurrence.lrat','t3.cnf','t3.lrat'}
            assert len(t.getmembers())==len(expected) and set(t.getnames())==expected
            work=Path(temp)/'bands'
            work.mkdir()
            for member in t:
                assert member.isfile()
                (work/member.name).write_bytes(t.extractfile(member).read())
        members['certs!rings.words']=work/'rings.words'
        width19(paths,members)
    print('PASS')
SOURCES = {'match-generator': 'witnesses/vertex_cnf.py', 'free-cnf': 'width11/free9.cnf', 'audit11': 'width11/audit_rings.py', 'master-check': 'width11/verdicts.json', 'representatives': 'width11/representatives.jsonl.gz', 'cake': 'tools/cake_lpr', 'part-hashes': 'width11/parts.sha256', 'part-list': 'width11/free-cases.jsonl.gz', 'master-hashes': 'width11/free9.sha256', 'certs': 'windows/certificates.tar.gz', 'results': 'windows/results.json', 'band-count': 'windows/band-audit.json', 'band-checker': 'windows/band_audit.py', 'graph-checker': 'windows/graph_check.py', 'grid': 'windows/grid.py', 'rup': 'windows/rup.py'}
RECEIPTS = {'match-logs!matching.check': 'width11/matching.check.txt', 'match-logs!matching.reject': 'width11/matching.reject.txt'}
ARTIFACTS = {'matching.cnf': {'bytes': 1210382, 'sha256': '42b663d920f8068069d5b1959208f5586137e99062f42f1f4f35fe16a38fe818'}, 'matching.lrat': {'bytes': 1387271618, 'sha256': '7fcafcc3da8a22ecede33f5ea2a60800be714786a610c69ae79ca27f0e1a69c8'}, 'free9.lrat': {'bytes': 8401643916, 'sha256': 'ab43c4b4d357f2832192e830f44f2a71c48940354d158b81bc4b499730594ce1'}, 'P15 prefix': {'bytes': 581, 'sha256': 'd426949780db4abe585484901a41bdc41331dae4f495d9e642ed0a5ab837d6de'}}

if __name__=='__main__': main()
