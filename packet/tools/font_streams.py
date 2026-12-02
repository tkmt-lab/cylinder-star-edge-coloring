"""Normalize the four ignored Type 1 eexec initialization bytes of five subsets.

The table identifies compiled font streams by SHA-256. These prefixes avoid
incidental control-byte pairs in their ciphertext. The decrypted PostScript
after the initialization prefix must remain byte-identical for every font.
"""
import hashlib
import sys
from pathlib import Path

import pikepdf
from fontTools.misc.eexec import decrypt, encrypt

PREFIX = {
    'f5001202aef7c32c1d98cd0c1082c66dfd97da48f1579f16a153c97b2edc0642': 2,
    '0a3e18f9d3222a915ebe73088b0c12adaa950cf20cf65811d7b3b28bc42c15f3': 3,
    '80887420f621696d10b3869941853162bc8efde038431286afe7a8909f8e5558': 1,
    '7d18f36bb98d2478ce7774b00ad88599e1d83231bbb0a93c41c143d9337bbfc7': 1,
    '29ce99707e252047e1be3bab023abf5b4484aec039807690570080ad0136ec01': 4,
}

def normalize(path):
    seen=set()
    target=path.with_suffix('.normalized.pdf')
    with pikepdf.open(path) as pdf:
        for stream in pdf.objects:
            if not isinstance(stream,pikepdf.Stream) or '/Length2' not in stream: continue
            raw=stream.read_bytes()
            start=int(stream.Length1)
            end=start+int(stream.Length2)
            old=raw[start:end]
            digest=hashlib.sha256(old).hexdigest()
            if digest not in PREFIX: continue
            program=decrypt(old,55665)[0][4:]
            new=encrypt(PREFIX[digest].to_bytes(4,'big')+program,55665)[0]
            if len(new)!=len(old) or decrypt(new,55665)[0][4:]!=program:
                raise ValueError('Type 1 program changed')
            stream.write(raw[:start]+new+raw[end:])
            seen.add(digest)
        if seen!=PREFIX.keys(): raise ValueError('different font set or typesetting environment')
        pdf.save(target,deterministic_id=True,object_stream_mode=pikepdf.ObjectStreamMode.disable)
    target.replace(path)

if __name__=='__main__':normalize(Path(sys.argv[1]))

