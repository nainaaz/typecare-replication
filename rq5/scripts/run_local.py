import sys, pathlib, runpy
sys.modules.setdefault("pathlib._local", pathlib)
sys.argv = sys.argv[1:]          # the script sees its own name as argv[0]
runpy.run_path(sys.argv[0], run_name="__main__")
