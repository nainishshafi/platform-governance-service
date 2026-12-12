"""Executable spec: binds specs/features/*.feature to the running app."""
import json
import re
import time
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

FEATURES = Path(__file__).resolve().parent.parent / "specs" / "features"
scenarios(str(FEATURES))


@pytest.fixture
def ctx():
    return {}


def _resolve(data, path: str):
    for key, idx in re.findall(r"(\w+)|\[(\d+|\*)\]", path):
        if key:
            data = data[key] if not isinstance(data, list) else [x[key] for x in data]
        elif idx == "*":
            continue
        else:
            data = data[int(idx)]
    return data


@given(parsers.parse('the service is running with API key "{key}"'))
def _service(ctx, make_client, key):
    ctx["client"], ctx["key"] = make_client(key), key


@given(parsers.parse('the service is running with API key "{key}" and settings {overrides}'))
def _service_settings(ctx, make_client, tmp_path, key, overrides):
    parsed = {k: v.replace("<tmp>", str(tmp_path).replace("\\", "/")) if isinstance(v, str) else v
              for k, v in json.loads(overrides).items()}
    ctx["client"], ctx["key"], ctx["tmp"] = make_client(key, **parsed), key, tmp_path


@then(parsers.parse('the response header "{name}" equals "{value}"'))
def _header(ctx, name, value):
    assert ctx["resp"].headers[name] == value


@then(parsers.parse('the file "{name}" contains "{text}"'))
def _file_has(ctx, name, text):
    assert text in (ctx["tmp"] / name).read_text(encoding="utf-8")


@then(parsers.parse('the file "{name}" does not contain "{text}"'))
def _file_lacks(ctx, name, text):
    assert text not in (ctx["tmp"] / name).read_text(encoding="utf-8")


@then(parsers.parse('the JSON field "{path}" does not contain "{text}"'))
def _not_contains(ctx, path, text):
    assert text not in _resolve(ctx["resp"].json(), path)


@when(parsers.parse("I send {method} {path} with a valid key and a hyphenated line of {n:d} bytes"))
def _hyphens(ctx, method, path, n):
    start = time.perf_counter()
    ctx["resp"] = ctx["client"].request(method, path, json={"files": {"x": "a-" * (n // 2)}}, headers={"X-API-Key": ctx["key"]})
    ctx["elapsed"] = time.perf_counter() - start


@when(parsers.parse("I send {method} {path} with a valid key and a raw body of {n:d} bytes"))
def _raw(ctx, method, path, n):
    ctx["resp"] = ctx["client"].request(method, path, content=b"x" * n, headers={"X-API-Key": ctx["key"], "Content-Type": "application/json"})


@then(parsers.parse("the request completes within {s:d} seconds"))
def _fast(ctx, s):
    assert ctx["elapsed"] < s


@when(parsers.parse("I send {method} {path} without a key"))
def _no_key(ctx, method, path):
    ctx["resp"] = ctx["client"].request(method, path)


@when(parsers.parse('I send {method} {path} with key "{key}"'))
def _bad_key(ctx, method, path, key):
    ctx["resp"] = ctx["client"].request(method, path, headers={"X-API-Key": key})


@when(parsers.parse("I send {method} {path} with a valid key and JSON:"))
def _json(ctx, method, path, docstring):
    payload = docstring.replace("<SYNTHETIC_AWS_KEY>", "AKIA" + "ABCDEFGHIJKLMNOP")
    ctx["resp"] = ctx["client"].request(method, path, json=json.loads(payload), headers={"X-API-Key": ctx["key"]})


@when(parsers.parse("I send {method} {path} with a valid key"))
def _valid(ctx, method, path):
    ctx["resp"] = ctx["client"].request(method, path, headers={"X-API-Key": ctx["key"]})


@when(parsers.parse("I send {method} {path} with a valid key and a file of {n:d} bytes"))
def _big(ctx, method, path, n):
    ctx["resp"] = ctx["client"].request(method, path, json={"files": {"big": "a" * n}}, headers={"X-API-Key": ctx["key"]})


@then(parsers.parse("the status is {code:d}"))
def _status(ctx, code):
    assert ctx["resp"].status_code == code


@then(parsers.parse('the JSON field "{path}" equals {value}'))
def _equals(ctx, path, value):
    assert _resolve(ctx["resp"].json(), path) == json.loads(value)


@then(parsers.parse('the JSON field "{path}" includes "{item}"'))
def _includes(ctx, path, item):
    assert item in _resolve(ctx["resp"].json(), path)


@then(parsers.parse('the JSON field "{path}" contains "{text}"'))
def _contains(ctx, path, text):
    assert text in _resolve(ctx["resp"].json(), path)


@then(parsers.parse('the JSON field "{path}" starts with "{prefix}"'))
def _starts(ctx, path, prefix):
    assert _resolve(ctx["resp"].json(), path).startswith(prefix)


@then(parsers.parse('the response text does not contain "{text}"'))
def _absent(ctx, text):
    expected = text.replace("<SYNTHETIC_AWS_KEY>", "AKIA" + "ABCDEFGHIJKLMNOP")
    assert expected not in ctx["resp"].text