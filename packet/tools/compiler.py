"""Compile one subprocess at a time."""
from pathlib import Path
import shlex, subprocess

def make_executable(source,work,name):
    # Get the platform's C++ frontend and link options without running a nested
    # compiler driver. Launch exactly one frontend, assembler or linker at a time.
    src=source/(name+'.cpp')
    assembly=work/(name+'.s')
    obj=work/(name+'.o')
    def command(args,expected):
        r=subprocess.run(['g++','-###',*args],capture_output=True,text=True,check=True)
        cmds=[shlex.split(line) for line in r.stderr.splitlines() if line.startswith(' ')]
        if len(cmds)!=1 or Path(cmds[0][0]).name!=expected:
            raise RuntimeError('unexpected GNU compiler recipe')
        return cmds[0]
    frontend=command(['-std=c++17','-O3','-S',src,'-o',assembly],'cc1plus')
    subprocess.run(frontend,check=True)
    subprocess.run(['as','-o',obj,assembly],check=True)
    link=command(['-fno-use-linker-plugin',obj,'-o',work/name],'collect2')
    subprocess.run(['ld',*link[1:]],check=True)
    assembly.unlink()
    obj.unlink()

