#!/usr/bin/env python3
"""Compatibility entry point; canonical implementation is organizer/build_release.py."""
import importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('doom_release',ROOT/'organizer/build_release.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
validate_memory=module.capture_entries

def build_release(memory,lotl,binary,output):
    return module.build(Path(memory),Path(output),Path(lotl),Path(binary))

if __name__=='__main__':module.main()
