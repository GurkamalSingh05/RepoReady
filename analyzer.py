from pathlib import PurePosixPath


def analyze(paths: list[str]) -> dict[str, bool]:
    results = {
        "Ingen .env-fil": True,
        "Ingen gemt .venv": True,
        "Python-kode": False,
        "README.md": False,
        "pyproject.toml": "pyproject.toml" in paths,
        "uv.lock": "uv.lock" in paths,
        ".gitignore": ".gitignore" in paths,
        "Testfiler": False,
    }

    for path in paths:
        file = PurePosixPath(path)
        if path.lower() == "readme.md":
            results["README.md"] = True
        if file.name == ".env":
            results["Ingen .env-fil"] = False

        # Installerede pakker skal ikke tælle som projektets egen kode.
        if ".venv" in file.parts:
            results["Ingen gemt .venv"] = False
            continue

        if file.match("test_*.py") or file.match("*_test.py"):
            results["Testfiler"] = True
        elif file.suffix == ".py":
            results["Python-kode"] = True

    return results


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
