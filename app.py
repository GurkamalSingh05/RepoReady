import streamlit as st

from analyzer import ADVICE, analyze
from github_client import fetch_paths, repository_name

st.set_page_config(page_title="RepoReady", page_icon=":material/checklist:")
st.caption("PYTHON  /  AFLEVERINGSTJEK")
st.title(":material/checklist: RepoReady")
st.write(
    "Tjek dit offentlige GitHub-projekt før aflevering. Få en liste over det, du bør rette."
)

with st.form("repository"):
    url = st.text_input("GitHub-link", placeholder="https://github.com/ejer/projekt")
    submitted = st.form_submit_button("Tjek projekt", type="primary", icon=":material/search:")

if submitted:
    # Fjern sidste resultat, så det ikke vises ved et ugyldigt link.
    st.session_state.report = None
    try:
        repo = repository_name(url)
        with st.spinner("Henter filoversigt fra GitHub …"):
            paths = fetch_paths(repo)
        results = analyze(paths)
        st.session_state.report = (repo, results)
    except ValueError as error:
        st.error(str(error))

if st.session_state.get("report"):
    repo, results = st.session_state.report
    # True tæller som 1, False som 0.
    passed = sum(results.values())
    total = len(results)
    all_passed = passed == total

    with st.container(border=True):
        st.text(repo)
        st.subheader(f"{passed} af {total} tjek bestået")
        st.progress(passed / total)
        for name, ok in results.items():
            if not ok:
                st.warning(f"**{name}** · {ADVICE[name]}")
        if all_passed:
            st.success("Alle strukturkrav er opfyldt. Prøv nu at køre en ren klon.")
        with st.expander("Beståede tjek", expanded=all_passed):
            for name, ok in results.items():
                if ok:
                    st.write(":green[✓]", name)

with st.expander("Hvad undersøger RepoReady?"):
    st.write("Hvert tjek giver ét point. Vi ser kun på filstier på standardbranchen.")
    for name, advice in ADVICE.items():
        st.write(f"**{name}** · {advice}")
    st.caption(
        "Testfiler følger test_*.py eller *_test.py. Filer i .venv tæller ikke som kode eller test."
    )

st.caption(
    "RepoReady læser hverken filindhold eller historik. Tjek selv hemmeligheder, kør tests og følg din README fra en ren klon."
)
