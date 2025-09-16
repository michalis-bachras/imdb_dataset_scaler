import os.path
import json
from types import SimpleNamespace



def load_schema_json(dataset,config_dir):
    schema_path = os.path.join(config_dir,"schema.json")
    assert os.path.exists, f"Could not find schema.json ({schema_path}"
    return load_json(schema_path)

def load_json(path, namespace=True):
    with open(path) as json_file:
        if namespace:
            json_obj = json.load(json_file, object_hook=lambda d: SimpleNamespace(**d))
        else:
            json_obj = json.load(json_file)
    return json_obj


def load_column_statistics(dataset, config_dir="config", namespace=True):
    path = os.path.join(config_dir, "column_statistics.json")
    assert os.path.exists(path), f"Could not find file ({path})"
    return load_json(path, namespace=namespace)