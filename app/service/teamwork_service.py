import httpx

from datetime import date

from app.core.config import get_settings

settings = get_settings()

def get_project_tasklists(start_date: date, end_date: date) -> dict:
    url = f"{settings.teamwork_site_url}/projects/api/v3/projects/{settings.teamwork_project_id}/tasklists.json"

    params = {
        "start_date": start_date,
        "end_date": end_date,
    }

    response = httpx.get(
        url=url,
        params=params,
        auth=(settings.teamwork_api_key, ""),
        timeout=30.0
    )

    response.raise_for_status()

    return response.json()