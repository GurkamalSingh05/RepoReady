from pathlib import PurePosixPath


def analyze(paths: list[str]) -> dict[str, bool]:
    files = [PurePosixPath(path) for path in paths]
    python = {f for f in files if f.suffix == ".py" and ".venv" not in f.parts}
    tests = {f for f in python if f.match("test_*.py") or f.match("*_test.py")}
    return {
        "Ingen .env-fil": all(f.name != ".env" for f in files),
        "Ingen gemt .venv": all(".venv" not in f.parts for f in files),
        "Python-kode": bool(python - tests),
        "README.md": any(path.lower() == "readme.md" for path in paths),
        "pyproject.toml": "pyproject.toml" in paths,
        "uv.lock": "uv.lock" in paths,
        ".gitignore": ".gitignore" in paths,
        "Testfiler": bool(tests),
    }


ADVICE = {
    "Ingen .env-fil": "Fjern .env fra Git og tilføj den til .gitignore. Udskift offentliggjorte nøgler.",
    "Ingen gemt .venv": "Fjern .venv fra Git og tilføj .venv/ til .gitignore.",
    "Python-kode": "Tilføj en .py-fil med din applikation uden for testfilerne.",
    "README.md": "Beskriv formål, installation og startkommando i README.md i roden.",
    "pyproject.toml": "Angiv projektets Python-version og afhængigheder i pyproject.toml i roden.",
    "uv.lock": "Kør uv lock og commit uv.lock i roden.",
    ".gitignore": "Tilføj en .gitignore i roden med bl.a. .env og .venv/.",
    "Testfiler": "Tilføj en test af din vigtigste funktion i fx test_app.py.",
}
