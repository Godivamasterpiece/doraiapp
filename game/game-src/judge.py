import contextlib
import copy
import io
import json
import math


def matches(actual, expected):
    if isinstance(expected, list):
        return (isinstance(actual, (list, tuple)) and len(actual) == len(expected)
                and all(matches(a, b) for a, b in zip(actual, expected)))
    if type(expected) in (int, float):
        return type(actual) in (int, float) and math.isclose(actual, expected, abs_tol=1e-9)
    return type(actual) is type(expected) and actual == expected


def evaluate(code, tests):
    program = compile(code, '<submission>', 'exec')
    rows = []
    for args, expected in tests:
        scope = {}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(program, scope)
            actual = scope['solve'](*copy.deepcopy(args))
        rows.append([matches(actual, expected), repr(actual)[:250]])
    return rows


def check(payload):
    data = json.loads(payload)
    return json.dumps(evaluate(data['code'], data['tests']))
