# RepoReady

RepoReady hjælper dig med at tjekke et offentligt Python-projekt inden aflevering.
Indsæt et GitHub-link, og tryk på **Tjek projekt**. Du får ét point for hvert
bestået tjek og et råd om, hvordan du kan rette det, der mangler.

## Start appen

Du skal have Git og [uv](https://docs.astral.sh/uv/getting-started/installation/) installeret.
Kør disse kommandoer i terminalen.

```sh
git clone https://github.com/GurkamalSingh05/RepoReady.git
cd RepoReady
uv sync --locked
uv run streamlit run app.py --server.address localhost
```

Åbn adressen fra terminalen, normalt http://localhost:8501.
Prøv fx at indsætte `https://github.com/GurkamalSingh05/RepoReady`.

## Hvad giver point?

- Fire filer i projektets rod giver ét point hver. Det er `README.md`, `pyproject.toml`, `uv.lock` og `.gitignore`.
- En Python-fil med endelsen `.py`, som ikke er en testfil.
- En testfil med et navn som `test_app.py` eller `app_test.py`.
- Ingen filer med navnet `.env`.
- Ingen filer i en `.venv`-mappe. Filer i den mappe tæller heller ikke som kode eller test.

RepoReady ser kun på filstier på standardbranchen. Selv en tom testfil kan give
point. Kør derfor selv testene, og prøv at starte projektet fra en ren klon.

## Sådan hænger koden sammen

- `app.py` viser formularen og resultatet i Streamlit.
- `github_client.py` tjekker linket, henter filoversigten med httpx og bruger Pydantic til at tjekke GitHubs svar.
- `analyzer.py` gennemgår filstierne og indeholder rådene til brugeren.

Appen kræver internet og bruger GitHubs offentlige API uden login.
Hvis du rammer grænsen for opslag, kan du prøve igen senere.

## Test og kodekontrol

Testene bruger simulerede GitHub-svar, så de kan køre uden netværk efter installation.

```sh
uv run python -m pytest -q
uv run ruff check
uv run ruff format --check
```
