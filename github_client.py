import re

import httpx
from pydantic import BaseModel, ValidationError


class File(BaseModel):
    path: str
    type: str


class Tree(BaseModel):
    tree: list[File]
    truncated: bool


def repository_name(url: str) -> str:
    match = re.fullmatch(r"https://github\.com/([\w-]+)/([\w.-]+)/?", url.strip(), re.ASCII)
    if not match:
        raise ValueError("Brug et link som https://github.com/ejer/projekt")
    owner, name = match.groups()
    name = name.removesuffix(".git")
    if name in ("", ".", ".."):
        raise ValueError("Angiv et gyldigt projektnavn.")
    return f"{owner}/{name}"


def fetch_tree(repo: str) -> Tree:
    # HEAD peger på projektets standardbranch, også når den ikke hedder main.
    url = f"https://api.github.com/repos/{repo}/git/trees/HEAD"
    try:
        response = httpx.get(url, params={"recursive": "1"}, timeout=10)
        if response.status_code == 404:
            raise ValueError("Projektet findes ikke, er privat eller er flyttet. Tjek linket.")
        if response.status_code == 409:
            raise ValueError("Projektet er tomt. Upload din første commit og prøv igen.")
        if response.status_code in (403, 429):
            raise ValueError(
                "GitHub afviste kaldet. Prøv igen senere, da grænsen kan være nået."
            )
        response.raise_for_status()
        tree = Tree.model_validate_json(response.content)
    except httpx.TimeoutException:
        raise ValueError("GitHub svarede for langsomt. Prøv igen.") from None
    except (httpx.HTTPError, ValidationError):
        raise ValueError(
            "Kunne ikke hente filoversigten fra GitHub. Tjek forbindelsen og prøv igen."
        ) from None
    if tree.truncated:
        raise ValueError("Projektet er for stort til en komplet filoversigt.")
    return tree
