"""Checks without a browser: the generated file, the form and the README agree."""
import pathlib, re, shutil, subprocess, sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).parent.parent
MODULE = yaml.safe_load((ROOT / "bubble_rail.yaml").read_text())["bubble_rail"]
CODE = (ROOT / "src/main.js").read_text()


def fields(o):
    if isinstance(o, dict):
        if "selector" in o: yield o["name"]
        for v in o.values(): yield from fields(v)
    elif isinstance(o, list):
        for v in o: yield from fields(v)


FORM = list(fields(MODULE["editor"]))
USED = set(re.findall(r"\bcfg\.(\w+)", CODE)) | {"phone", "tablet", "desktop"}


def test_generated_file_is_current(tmp_path):
    copy = shutil.copytree(ROOT / "src", tmp_path / "m/src")
    subprocess.run([sys.executable, copy / "build.py"], check=True, capture_output=True)
    assert (tmp_path / "m/bubble_rail.yaml").read_text() == (ROOT / "bubble_rail.yaml").read_text(), "run src/build.py"


def test_no_jinja_in_code():
    assert not re.search(r"\{\{|\{%|\{#", MODULE["code"])


def test_every_form_field_is_used(): assert set(FORM) <= USED, set(FORM) - USED
def test_every_setting_is_in_the_form(): assert USED <= set(FORM), USED - set(FORM)
def test_form_has_no_duplicates(): assert len(FORM) == len(set(FORM))


def test_readme_names_every_setting():
    text = (ROOT / "README.md").read_text()
    assert not [f for f in FORM if not re.search(rf"\b{f}\b", text)]


def test_version_matches_readme():
    assert f"(prototype, {MODULE['version']})" in (ROOT / "README.md").read_text()


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_code_is_valid_javascript(tmp_path):
    f = tmp_path / "code.js"
    f.write_text("const f = (card, hass, onTeardown) => `" + MODULE["code"] + "`;")
    subprocess.run(["node", "--check", f], check=True)
