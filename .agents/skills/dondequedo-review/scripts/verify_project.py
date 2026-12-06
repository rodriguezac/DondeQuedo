#!/usr/bin/env python3
"""Valida una copia explícita del proyecto sin iniciar servidores ni inferencia."""
import argparse
import pathlib
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',required=True,type=pathlib.Path)
    args=parser.parse_args()
    root=args.project.resolve()
    if not (root/'campus_recupera/service.py').is_file():
        parser.error('La ruta no contiene DóndeQuedó')
    python=root/'.venv/bin/python'
    if not python.is_file():
        parser.error('Falta .venv; instala primero requirements-lock.txt')
    result=subprocess.run([str(python),'-m','unittest','discover','-s','tests','-v'],cwd=root)
    if result.returncode:return result.returncode
    scripts=['app.js','home.js','auth.js','account.js','password-ui.js','lifecycle.js']
    for name in scripts:
        path=root/'campus_recupera/web'/name
        if path.is_file():
            result=subprocess.run(['node','--check',str(path)],cwd=root)
            if result.returncode:return result.returncode
    return subprocess.run(['git','diff','--check'],cwd=root).returncode

if __name__=='__main__':
    sys.exit(main())
