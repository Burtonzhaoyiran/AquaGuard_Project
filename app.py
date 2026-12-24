
import sqlite3
from pathlib import Path

import streamlit as st
from evaluation import evaluate_cleaning, evaluate_overall

st.set_page_config(
    page_title="AquaGuard AI",
    page_icon="💧",
    layout="wide"
)

DB_PATH = Path(__file__).resolve().parent / "aquaguard.db"

st.title("AquaGuard AI")
st.write("Find water dispensers and view their maintenance status")

# Connect to database
if not DB_PATH.exists():
    st.error("aquaguard.db was not found in the project folder.")
    st.stop()

conn = sqlite3.connect(DB_PATH)

try:
    rows = conn.execute("""
        SELECT
            d.id,
            d.location,
            (
                SELECT MAX(c.cleaned_on)
                FROM cleaning_records c
                WHERE c.dispenser_id = d.id
            ) AS last_cleaned,
            (
                SELECT i.status
                FROM inspection_records i
                WHERE i.dispenser_id = d.id
                ORDER BY i.inspected_on DESC, i.id DESC
                LIMIT 1
            ) AS inspection_status
        FROM dispensers d
        ORDER BY d.id
    """).fetchall()

except sqlite3.Error as error:
    st.error(f"Could not read the database: {error}")
    st.stop()

finally:
    conn.close()


# Calculate overall status
dispensers = []

for dispenser_id, location, last_cleaned, inspection_status in rows:

    cleaning_status, days = evaluate_cleaning(last_cleaned)

    if inspection_status is None:
        inspection_status = "Pending"

    overall_status = evaluate_overall(
        cleaning_status,
        inspection_status
    )

    dispensers.append({
        "id": dispenser_id,
        "location": location,
        "last_cleaned": last_cleaned,
        "days": days,
        "cleaning_status": cleaning_status,
        "inspection_status": inspection_status,
        "overall_status": overall_status
    })


# Sort by maintenance priority
priority = {
    "Red": 0,
    "Yellow": 1,
    "Pending": 2,
    "Green": 3
}

dispensers.sort(
    key=lambda d: (
        priority.get(d["overall_status"], 2),
        d["id"]
    )
)


# Dashboard statistics
total = len(dispensers)

red = sum(
    d["overall_status"] == "Red"
    for d in dispensers
)

yellow = sum(
    d["overall_status"] == "Yellow"
    for d in dispensers
)

pending = sum(
    d["overall_status"] == "Pending"
    for d in dispensers
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Dispensers", total)
c2.metric("Red", red)
c3.metric("Yellow", yellow)
c4.metric("Pending", pending)

st.divider()


# Search
search = st.text_input(
    "Search water dispensers",
    placeholder="Search by location or dispenser ID"
)


# Filter
status_filter = st.radio(
    "Filter by maintenance status",
    ["All", "Green", "Yellow", "Red", "Pending"],
    horizontal=True
)


# Apply search and filter
search_text = search.strip().lower()

filtered = [
    d for d in dispensers
    if (
        search_text in d["id"].lower()
        or search_text in d["location"].lower()
    )
    and (
        status_filter == "All"
        or d["overall_status"] == status_filter
    )
]


# Display dispensers
st.subheader("All Water Dispensers")
st.caption(f"{len(filtered)} result(s)")

colors = {
    "Green": "green",
    "Yellow": "orange",
    "Red": "red",
    "Pending": "gray"
}

for d in filtered:

    parts = d["location"].split(",", 1)

    name = parts[0]
    detail = parts[1].strip() if len(parts) > 1 else ""

    with st.container(border=True):

        left, right = st.columns([5, 1])

        with left:
            st.markdown(f"### {name} — {d['id']}")

            if detail:
                st.caption(detail)

        with right:
            if hasattr(st, "badge"):
                st.badge(
                    d["overall_status"],
                    color=colors.get(
                        d["overall_status"], "gray"
                    )
                )
            else:
                st.write("Overall:", d["overall_status"])

        # Last cleaning date
        if d["days"] is None:
            st.write("Last cleaned: No record")
        else:
            st.write(
                f"Last cleaned: {d['days']} day(s) ago"
            )

        # Show the two criteria
        st.caption(
            f"Cleaning: {d['cleaning_status']} | "
            f"AI Inspection: {d['inspection_status']} | "
            f"Overall: {d['overall_status']}"
        )

        # Open details page
        if st.button(
            "View Details",
            key=f"details_{d['id']}"
        ):
            st.session_state["selected_dispenser_id"] = d["id"]

            st.switch_page(
                "pages/1_Dispenser_Details.py"
            )


if not filtered:
    st.info("No matching dispensers found.")
