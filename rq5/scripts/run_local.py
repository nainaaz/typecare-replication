"""Run an RQ5 script on a Python 3.11 machine.
The .pkl files were saved by Python 3.13 on COOK and refer to pathlib._local, which 3.11 lacks.
Usage: python run_local.py <script.py> [args...]"""
import sys, pathlib, runpy
sys.modules.setdefault("pathlib._local", pathlib)
sys.argv = sys.argv[1:]          # the script sees its own name as argv[0]
runpy.run_path(sys.argv[0], run_name="__main__")
