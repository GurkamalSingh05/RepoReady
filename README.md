# RepoReady

RepoReady giver studerende en tjekliste før aflevering af et offentligt Python-projekt med uv. Du får ét point pr. bestået tjek og et konkret råd for hvert manglende punkt.

## Start lokalt

Installér [uv](https://docs.astral.sh/uv/getting-started/installation/) og Git. Klon projektet med GitHubs **Code → HTTPS**-link via `git clone`, og åbn den klonede mappe i terminalen. Kør følgende fra mappen med app.py.

```sh
uv sync --locked
uv run streamlit run app.py --server.address localhost
```

uv henter om nødvendigt Python 3.13 og installerer pakkerne fra uv.lock. Åbn adressen i terminalen, normalt http://localhost:8501. Stop med Ctrl+C.

Indsæt fx `https://github.com/EK-Python-Elective/EK_DAT_Python_Elective_2026_fall` og vælg **Tjek projekt**. Brug et link til projektets rod. Efter et nyt push skal du trykke igen.

## De otte tjek

- Der ligger en README.md i roden (store og små bogstaver accepteres).
- Der ligger en pyproject.toml i roden.
- Der ligger en uv.lock i roden.
- Der ligger en .gitignore i roden.
- Der findes mindst én .py-fil uden for testmønstret.
- Der findes en fil med navnet test_*.py eller *_test.py.
- Der er ingen fil med det præcise navn .env i filoversigten.
- Der er ingen filer under .venv. Kode og test i .venv tæller heller ikke med.

Reglerne passer til ét uv-projekt i roden. Et andet layout kan give færre point. En tom fil kan bestå et navnetjek. Selv 8/8 siger intet om kørbarhed, tidligere commits eller hemmeligheder i andre filer. Læs derfor selv README, gennemgå Git-historikken og prøv en ren klon.

## Sådan virker det

1. **app.py** viser formularen i Streamlit og gemmer seneste rapport i session state, så den overlever genkørsler.
2. **github_client.py** validerer linket og bruger httpx til at hente standardbranchens filoversigt fra GitHub. Pydantic kontrollerer JSON-strukturen. Hvis GitHub afkorter listen, stopper analysen for at undgå et misvisende resultat.
3. **analyzer.py** sammenligner filstier med reglerne. Funktionen kan testes uden netværk.

Et opslag kræver internet og sender ejernavn og projektnavn til GitHubs offentlige API. Der kræves ingen token eller .env-fil. GitHub kan begrænse antallet af opslag. Vent og prøv igen, hvis grænsen er nået. Appen henter ingen kildefiler og kører ingen kode fra det undersøgte projekt.

## Kontrol før aflevering

```sh
uv run ruff check
uv run ruff format --check
uv run python -m pytest -q
```

Testene bruger simulerede GitHub-svar. Prøv også et rigtigt offentligt link og derefter et tomt felt. Den gamle rapport skal blive erstattet af en fejlbesked.
