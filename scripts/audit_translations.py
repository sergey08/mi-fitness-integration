"""Fail if any translation misses a key, or a used key is not translated."""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/mi_fitness_sergey08"
LANGS = ["en", "es", "de", "fr", "it", "nl", "pt"]


def flatten(data, prefix=""):
    keys = {}
    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            keys.update(flatten(value, path))
        else:
            keys[path] = value
    return keys


def main() -> int:
    strings = flatten(json.loads((COMPONENT / "strings.json").read_text()))
    problems = []
    for lang in LANGS:
        path = COMPONENT / "translations" / f"{lang}.json"
        if not path.exists():
            problems.append(f"missing translations/{lang}.json")
            continue
        keys = flatten(json.loads(path.read_text()))
        for key in strings:
            if key not in keys or not str(keys[key]).strip():
                problems.append(f"{lang}: missing or empty {key}")
        for key, value in keys.items():
            if "http://" in str(value) or "https://" in str(value):
                problems.append(f"{lang}: literal URL in {key}")
    en = flatten(json.loads((COMPONENT / "translations/en.json").read_text()))
    if en != strings:
        problems.append("translations/en.json differs from strings.json")
    # Every sensor key and config-flow error/abort used in code must exist.
    sensor_src = (COMPONENT / "sensor.py").read_text()
    for key in re.findall(r'^\s+\("([a-z_]+)",', sensor_src, re.M):
        if f"entity.sensor.{key}.name" not in strings:
            problems.append(f"sensor key not translated: {key}")
    flow_src = (COMPONENT / "config_flow.py").read_text()
    for key in re.findall(r'"base": "([a-z_]+)"', flow_src):
        if f"config.error.{key}" not in strings:
            problems.append(f"error key not translated: {key}")
    for key in re.findall(r'reason="([a-z_]+)"', flow_src):
        if f"config.abort.{key}" not in strings:
            problems.append(f"abort key not translated: {key}")
    for action in re.findall(r'progress_action="([a-z_]+)"', flow_src):
        if f"config.progress.{action}" not in strings:
            problems.append(f"progress action not translated: {action}")
    for step in re.findall(r'step_id="([a-z_]+)"', flow_src):
        if step == "finish":  # internal progress-done step, never shown
            continue
        if f"config.step.{step}.title" not in strings:
            problems.append(f"step not translated: {step}")
    if problems:
        print("\n".join(problems))
        return 1
    print(f"translations ok: {len(LANGS)} languages, {len(strings)} keys")
    return 0


if __name__ == "__main__":
    sys.exit(main())
