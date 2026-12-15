import json
import pprint
from collections.abc import Mapping

_pp = pprint.PrettyPrinter(indent=2, width=256)

def json_str(data) -> str:
    if isinstance(data, (list, dict)):
        return json.dumps(data, indent=2)
    if isinstance(data, (Mapping)):
        try:
            data = dict(data)
            return json.dumps(data, indent=2)
        finally:
            pass
    return '{}'

def json_dict(data_str) -> dict:
    result = None
    if isinstance(data_str, str):
        try:
            result = json.loads(data_str)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            return {}
    return {}

def pp_obj_to_str(obj):
    return _pp.pformat(obj)
