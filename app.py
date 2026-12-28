import streamlit as st
from data import tank, query
st.set_page_config(page_title="The Tank 4 Mystery", layout="wide")

TEXT_SIZE = 28   
TITLE_SIZE = 62

st.markdown(f"""
<style>
.stApp p {{ font-size: {TEXT_SIZE}px; }}
.stApp h1 {{ font-size: {TITLE_SIZE}px; }}
.block-container {{ max-width: 100%; padding: 3rem 2rem; }}
.stApp {{ background-color: #e8f4f8; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.stTextArea textarea {{ font-size: {TEXT_SIZE}px; line-height: 1.4; }}
</style>
""", unsafe_allow_html=True)

st.title("The Tank 4 Mystery")
st.write("Mortalities in Tank 4 jumped on day 8. Find out why.")

day = st.slider("Day", 1, 10, 1)

if day >= 8:
    st.error(f"Day {day}: mortalities are rising!")
else:
    st.info(f"Day {day}: the tank looks normal.")

today = tank[tank["day"] == day].iloc[0]

HOURS = 5

# name: (hours it costs, what you find)
CLUES = {
    "Water quality log": (2, query("SELECT day, oxygen FROM tank")),
    "Feed records": (2, query("SELECT day, feed_kg FROM tank")),
    "Fish health checks": (3, "No lesions or parasites seen."),
    "Maintenance notes": (1, "Day 5: feeder serviced and restarted."),
    "Shift log": (1, "Day 7: fish crowding near the inlet."),
}

if "opened" not in st.session_state:
    st.session_state.opened = []
opened = st.session_state.opened

def unlock(name):
    st.session_state.opened.append(name)

hours_left = HOURS - sum(CLUES[name][0] for name in opened)
st.subheader(f"Evidence: {hours_left} hours left")

# one button per column
columns = st.columns(len(CLUES))
for column, (name, (cost, found)) in zip(columns, CLUES.items()):
    column.button(f"{name} ({cost} h)", key=name, on_click=unlock, args=(name,),
                  disabled=name in opened or cost > hours_left,
                  use_container_width=True)

# show only the most recently opened clue
if opened:
    name = opened[-1]
    found = CLUES[name][1]
    st.write(f"**{name}**")
    if isinstance(found, str):
        st.write(found)
    else:
        st.line_chart(found, x="day")

from tank import show_tank
show_tank(today["oxygen"])

st.subheader("Your diagnosis")

cause = st.radio("What caused the mortalities?", [
    "Disease outbreak",
    "Temperature swing",
    "Overfeeding that led to low oxygen",
    "pH crash",
], index=None)

fix = st.text_area("What should the hatchery do?")

if st.button("Close the case", disabled=not (cause and fix)):
    st.session_state.closed = True

if st.session_state.get("closed"):
    if cause == "Overfeeding that led to low oxygen":
        st.success("Case solved!")
    else:
        st.error("Not quite. Compare the feed and oxygen records.")

    st.markdown("""
### Case file
**Likely root cause:** after the day 5 service and restart, the feeder
over-delivered. Uneaten feed likely used up oxygen, and mortalities followed.

**Recommendation:** recalibrate the feeder; make sure there is no overfeeding, cut feed until oxygen recovers,
add emergency oxygen, check settings after every oxygen probe service and set a low-oxygen alarm.

**Limits:** this is simulated data, and one case cannot prove cause.
""")

    st.subheader("The analysis behind the case")
    sql = """
SELECT CASE WHEN feed_kg > 20 THEN 'Over plan' ELSE 'On plan' END AS feeding,
       ROUND(AVG(oxygen), 1) AS avg_oxygen,
       ROUND(AVG(mortalities), 1) AS avg_mortalities
FROM tank
GROUP BY feeding
"""
    st.code(sql, language="sql")
    st.dataframe(query(sql), hide_index=True)
    st.subheader("Evidence recap")
    for name in opened:
        st.write(f"**{name}**")
        found = CLUES[name][1]
        if isinstance(found, str):
            st.write(found)
        else:
            st.line_chart(found, x="day")