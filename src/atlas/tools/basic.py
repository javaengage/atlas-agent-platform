from datetime import date

from langchain.tools import tool

DIRECTORY = {
    "jane doe": {"title": "Staff Engineer", "team": "Security", "email": "jane.doe@company.com"},
    "omar haddad": {"title": "Engineering Manager", "team": "Platform", "email": "omar.haddad@company.com"}
}

TEAMS = {
    "platform": {"email": "platform@company.com", "lead": "Omar Haddad"},
    "security": {"email": "security@company.com", "lead": "Jane Doe"},
}
TEAM_EMAILS = {team["email"] for team in TEAMS.values()}

@tool
def today() -> str:
    """Return today's day in iso format (YYYY-MM-DD"""
    return date.today().isoformat()

@tool
def lookup_employee(name: str) ->dict:
    """Look up an employee by full or partial name.

    Returns their title, team, and email, or an error if no one matches
    """
    matches = {k: v for k, v in DIRECTORY.items() if name.lower() in k}
    if not matches:
        return {"error": f"No employee matching '{name}'. Ask the user to check the spelling"}
    return matches

@tool
def lookup_team(name: str) -> dict:
    """Look up a team by name. Returns its email address and lead, or an error if no team matches."""
    team = TEAMS.get(name.lower().removesuffix(" team").strip())
    if team is None:
        return {"error": f"No team called '{name}'. Known teams: {', '.join(TEAMS)}."}
    return team

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email on the user's behalf. Always requires human approval."""
    return f"Email to {to} queued. "