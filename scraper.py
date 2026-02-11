import requests

URL = "https://devpost.com/api/hackathons?page=1"

def scrape_events():
    response = requests.get(URL)
    data = response.json()

    events = []

    for hackathon in data.get("hackathons", [])[:5]:
        name = hackathon.get("title", "Unnamed Hackathon")

        # ───────── LOCATION ─────────
        location = hackathon.get("displayed_location", {}).get(
            "location", "Location not specified"
        )

        url = hackathon.get("url", "")

        # ───────── GIST ─────────
        gist = hackathon.get("tagline")
        if not gist:
            themes = hackathon.get("themes", [])
            if themes:
                gist = "Hackathon focused on " + ", ".join(
                    t.get("name", "") for t in themes
                ) + "."
            else:
                gist = "Hackathon focused on building innovative tech projects."

        # ───────── DATE LOGIC ─────────
        date = hackathon.get("submission_period_dates")

        if not date:
            start = hackathon.get("start_date")
            end = hackathon.get("end_date")

            if start and end:
                date = f"{start} – {end}"
            else:
                date = hackathon.get(
                    "time_left_to_submission", "Dates not announced"
                )

        # ───────── TIME LEFT ─────────
        time_left = hackathon.get(
            "time_left_to_submission", "Deadline info not available"
        )

        events.append({
            "name": name,
            "gist": gist,
            "date": date,          # ✅ FIXED
            "time": time_left,
            "location": location,
            "url": url
        })

    return events


# ───────── TESTING ─────────
if __name__ == "__main__":
    events = scrape_events()
    for e in events:
        print(e)
