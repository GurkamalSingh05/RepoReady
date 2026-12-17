from unittest.mock import patch

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from analyzer import ADVICE, analyze
from github_client import fetch_paths, repository_name


def test_complete_project():
    paths = [
        "app.py",
        "tests/test_app.py",
        "README.md",
        "uv.lock",
        "pyproject.toml",
        ".gitignore",
        ".env.example",
    ]
    results = analyze(paths)
    assert results.keys() == ADVICE.keys()
    assert sum(results.values()) == 8


def test_nested_files():
    results = analyze(["src/.env", ".venv/lib/code.py", "docs/README.md", "app_test.py"])
    assert not results["Ingen .env-fil"]
    assert not results["Ingen gemt .venv"]
    assert not results["Python-kode"]
    assert not results["README.md"]
    assert results["Testfiler"]


def test_git_link():
    assert repository_name(" https://github.com/user/my-app.git/ ") == "user/my-app"


@pytest.mark.parametrize(
    "url",
    [
        "",
        "https://example.com/a/b",
        "https://github.com/a/..",
        "https://github.com/a/b/issues",
    ],
)
def test_invalid_link(url):
    with pytest.raises(ValueError):
        repository_name(url)


@pytest.mark.parametrize("status", [403, 404, 409, 429, 500])
def test_github_errors(status):
    request = httpx.Request("GET", "https://api.github.com")
    with (
        patch("httpx.get", return_value=httpx.Response(status, request=request)),
        pytest.raises(ValueError),
    ):
        fetch_paths("user/project")


def test_timeout():
    with (
        patch("httpx.get", side_effect=httpx.ReadTimeout("timeout")),
        pytest.raises(ValueError, match="langsomt"),
    ):
        fetch_paths("user/project")


def test_incomplete_tree():
    request = httpx.Request("GET", "https://api.github.com")
    response = httpx.Response(200, json={"tree": [], "truncated": True}, request=request)
    with (
        patch("httpx.get", return_value=response),
        pytest.raises(ValueError, match="for stort"),
    ):
        fetch_paths("user/project")


def test_report_cleared_after_invalid_input():
    app = AppTest.from_file("../app.py").run()
    request = httpx.Request("GET", "https://api.github.com")
    data = {"tree": [{"path": "app.py", "type": "blob"}], "truncated": False}
    with patch("httpx.get", return_value=httpx.Response(200, json=data, request=request)):
        app.text_input[0].set_value("https://github.com/user/project")
        app.button[0].click().run()
    assert app.subheader[0].value == "3 af 8 tjek bestået"
    app.text_input[0].set_value("")
    app.button[0].click().run()
    assert app.error and not app.subheader and not app.exception
