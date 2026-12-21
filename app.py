import streamlit as st
import sqlite3
from evaluation import evaluate_cleaning
from datetime import date

st.title("AquaGuard AI")
st.write("find water dispensers and view their maintenance status")

conn = sqlite3.connect("aquaguard.db")
cursor = conn.cursor()

cursor.execute("""
SELECT
    d.id,
    d.location,
    MAX(c.cleaned_on)
FROM dispensers d
LEFT JOIN cleaning_records c
    ON d.id = c.dispenser_id
GROUP BY d.id, d.location
ORDER BY d.id
""")
dispensers = cursor.fetchall()
conn.close()

st.subheader("All Water Dispensers")
for dispenser_id, location, last_cleaned in dispensers:
    status, days = evaluate_cleaning(last_cleaned)

    with st.container(border=True):
        parts = location.split(",", 1)
        name = parts[0]
        detail = parts[1].strip() if len(parts) > 1 else ""

        st.markdown(f"### {name} — {dispenser_id}")
        st.write(detail)

        if days is None:
            st.write("Last cleaned: No record")
        else:
            st.write(f"Last cleaned: {days} days ago")

        if status == "Green":
            st.success("Green")
        elif status == "Yellow":
            st.warning("Yellow")
        elif status == "Red":
            st.error("Red")
        else:
            st.info("Pending")

st.divider()
st.subheader("Cleaning History")

selected_id = st.selectbox(
    "Select a dispenser",
    [row[0] for row in dispensers]
)


st.subheader("Record Cleaning")
with st.form("cleaning_form"):
        cleaned_on = st.date_input(
        "Cleaning date",
        value=date.today(),
        max_value=date.today()
    )
        submitted = st.form_submit_button(
        "Save Cleaning Record"
    )

if submitted:
    conn = sqlite3.connect("aquaguard.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO cleaning_records
        (dispenser_id, cleaned_on)
        VALUES (?, ?)
        """,
        (selected_id, cleaned_on.isoformat())
    )

    conn.commit()
    conn.close()
    st.rerun()

conn = sqlite3.connect("aquaguard.db")
cursor = conn.cursor()

cursor.execute(
    """
    SELECT cleaned_on
    FROM cleaning_records
    WHERE dispenser_id = ?
    ORDER BY cleaned_on DESC, id DESC
    """,
    (selected_id,)
)
history = cursor.fetchall()
conn.close()

if history:
    for record in history:
        st.write(record[0])
else:
    st.info("No cleaning records yet.")
