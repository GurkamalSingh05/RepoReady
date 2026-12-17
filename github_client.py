from string import ascii_letters, digits

import httpx
from pydantic import BaseModel, ValidationError


class File(BaseModel):
    path: str
    type: str


class GitHubResponse(BaseModel):
    tree: list[File]
    truncated: bool


def valid_name(name: str, allowed_chars: str) -> bool:
    if not name:
        return False

    for char in name:
        if char not in allowed_chars:
            return False
    return True


def repository_name(url: str) -> str:
    url = url.strip().removesuffix("/")
    prefix = "https://github.com/"
    parts = url.removeprefix(prefix).split("/")
    if not url.startswith(prefix) or len(parts) != 2:
        raise ValueError("Brug et link som https://github.com/ejer/projekt")

    owner, name = parts
    name = name.removesuffix(".git")
    allowed = ascii_letters + digits + "_-"
    if not valid_name(owner, allowed):
        raise ValueError("Angiv et gyldigt brugernavn.")
    if name in (".", "..") or not valid_name(name, allowed + "."):
        raise ValueError("Angiv et gyldigt projektnavn.")
    return f"{owner}/{name}"


def fetch_paths(repo: str) -> list[str]:
    # HEAD peger på projektets standardbranch, også når den ikke hedder main.
    url = f"https://api.github.com/repos/{repo}/git/trees/HEAD"
    try:
        response = httpx.get(url, params={"recursive": "1"}, timeout=10)
    except httpx.TimeoutException:
        raise ValueError("GitHub svarede for langsomt. Prøv igen.") from None
    except httpx.HTTPError:
        raise ValueError("Tjek din internetforbindelse og prøv igen.") from None

    if response.status_code == 404:
        raise ValueError("Projektet findes ikke, er privat eller er flyttet. Tjek linket.")
    if response.status_code == 409:
        raise ValueError("Projektet er tomt. Upload din første commit og prøv igen.")
    if response.status_code in (403, 429):
        raise ValueError("GitHub afviste kaldet. Prøv igen senere, da grænsen kan være nået.")
    if not response.is_success:
        raise ValueError("Kunne ikke hente filoversigten fra GitHub. Prøv igen senere.")

    try:
        data = GitHubResponse.model_validate_json(response.content)
    except ValidationError:
        raise ValueError("Kunne ikke læse svaret fra GitHub. Prøv igen senere.") from None

    if data.truncated:
        raise ValueError("Projektet er for stort til en komplet filoversigt.")

    paths = []
    for item in data.tree:
        if item.type == "blob":  # Git kalder en fil for en blob.
            paths.append(item.path)
    return paths
