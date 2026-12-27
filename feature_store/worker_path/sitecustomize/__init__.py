"""
Python runs this file by itself when it starts, before the first line of our code.

MageML 0.9.9 starts our worker with the folder where MageML is installed at the top of the path. That
folder has pandas 3, and Feast needs pandas 2, which is in the worker. Without these lines, the
worker would find the wrong one and nobody would tell us. When MageML corrects it, this folder can go.
"""
import os
import sys

for folder in os.environ.get("PYTHONPATH", "").split(os.pathsep):
    if folder.endswith("site-packages") and folder in sys.path:
        sys.path.remove(folder)
