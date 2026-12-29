import importlib.util
import pathlib
import sys

COMPONENT = pathlib.Path(__file__).resolve().parents[1] / "custom_components/mi_fitness_sergey08"


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, COMPONENT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
