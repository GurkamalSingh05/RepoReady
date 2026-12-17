import streamlit as st

from analyzer import ADVICE, analyze
from github_client import fetch_tree, repository_name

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
    st.session_state.pop("report", None)
    try:
        repo = repository_name(url)
        with st.spinner("Henter filoversigt fra GitHub …"):
            tree = fetch_tree(repo)
        paths = [file.path for file in tree.tree if file.type == "blob"]
        st.session_state.report = (repo, analyze(paths))
    except ValueError as error:
        st.error(str(error))

if "report" in st.session_state:
    repo, results = st.session_state.report
    passed = sum(results.values())
    with st.container(border=True):
        st.text(repo)
        st.subheader(f"{passed} af {len(results)} tjek bestået")
        st.progress(passed / len(results))
        for name, ok in results.items():
            if not ok:
                st.warning(f"**{name}** · {ADVICE[name]}")
        if passed == len(results):
            st.success("Alle strukturkrav er opfyldt. Prøv nu at køre en ren klon.")
        with st.expander("Beståede tjek", expanded=passed == len(results)):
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
