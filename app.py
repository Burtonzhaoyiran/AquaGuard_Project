import streamlit as st
import sqlite3
from evaluation import evaluate_cleaning, evaluate_overall
from datetime import date
from inspection import inspect_dispenser
import hashlib
import time

st.title("AquaGuard AI")
st.write("find water dispensers and view their maintenance status")

conn = sqlite3.connect("aquaguard.db")
cursor = conn.cursor()

cursor.execute("""
SELECT
    d.id,
    d.location,
    
    (SELECT MAX(c.cleaned_on)
     FROM cleaning_records c
     WHERE c.dispenser_id=d.id),
     
    (SELECT i.status
     FROM inspection_records i
     WHERE i.dispenser_id=d.id
     ORDER BY i.inspected_on DESC, i.id DESC
     LIMIT 1)

FROM dispensers d
ORDER BY d.id
""")
dispensers = cursor.fetchall()
conn.close()

st.subheader("All Water Dispensers")
for dispenser_id, location, last_cleaned, inspection_status in dispensers:
    cleaning_status, days = evaluate_cleaning(last_cleaned)

    if inspection_status is None:
        overall_status= cleaning_status
    else:
        overall_status=evaluate_overall(
            cleaning_status,
            inspection_status
        )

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

        if overall_status == "Green":
            st.success("Green")
        elif overall_status == "Yellow":
            st.warning("Yellow")
        elif overall_status == "Red":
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

st.divider()
st.subheader("AI Visual Inspection")

selected_dispenser=st.selectbox(
    'Select a water dispenser for inspection',
    [row[0] for row in dispensers],
    key='inspection_dispenser'
)
photo=st.file_uploader(
    'Upload a water dispenser photo',
    type=['png', 'jpg', 'jpeg']
)

if photo is not None:
    current_photo_id=hashlib.sha256(photo.getvalue()).hexdigest()
else:
    current_photo_id=None

if (st.session_state.get("previous_photo_id")!=current_photo_id or st.session_state.get("inspection_dispenser_id")!=selected_dispenser):
    st.session_state.pop("inspection_result", None)
    st.session_state["previous_photo_id"]=current_photo_id

if photo is not None:
    st.image(photo, caption='Uploaded water dispenser')
    st.success("Photo uploaded successfully!")

    if st.button("Analyze Photo"):
        with st.spinner("AI is analyzing the photo..."):
            try:
                result=inspect_dispenser(
                    photo.getvalue(),
                    photo.type
                )
                st.session_state['inspection_result']=result
                st.session_state['inspection_dispenser_id']=selected_dispenser

            except Exception as e:
                st.error(f'AI analysis failed: {e}')

    if "inspection_result" in st.session_state:
        result= st.session_state["inspection_result"]

        st.subheader('AI Inspection Result')
        st.write("Status:", result['status'])
        st.write("Reason:", result['reason'])

        if st.button("Confirm & Save"):
            if st.session_state["inspection_dispenser_id"]!=selected_dispenser:
                st.error("Please analyze the selected dispenser again.")
            else:
                conn=sqlite3.connect('aquaguard.db')
                cursor=conn.cursor()

                cursor.execute(
                    """
                    INSERT INTO inspection_records
                    (dispenser_id, inspected_on, status, reason)
                    VALUES (?,?,?,?)
                    """,
                    (
                        selected_dispenser,
                        date.today().isoformat(),
                        result['status'],
                        result['reason']
                    )
                )

                conn.commit()
                conn.close()

                st.session_state.pop("inspection_result", None)
                st.success("Inspection saved successfully!")
                time.sleep(2)
                st.rerun()
