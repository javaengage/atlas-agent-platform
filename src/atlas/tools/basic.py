from datetime import date

from langchain.tools import tool

DIRECTORY = {
    "jane doe": {"title": "Staff Engineer", "team": "Platform"},
    "omar haddad": {"title": "Engineering Manager", "team": "Platform"}
}

@tool
def today() -> str:
    """Return today's day in iso format (YYYY-MM-DD"""
    return date.today().isoformat()

@tool
def lookup_employee(name: str) ->dict:
    """Look up an employee by full or partial name.

    Returns their title and team, or an error if no one matches
    """
    matches = {k: v for k, v in DIRECTORY.items() if name.lower() in k}
    if not matches:
        return {"error": f"No employee matching '{name}'. Ask the user to check the spelling"}
    return matches