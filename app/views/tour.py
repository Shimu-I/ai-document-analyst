"""User guide: an interactive tour. Pick a goal, then follow the steps; each step shows a small picture of the screen with
the part to use outlined. The full list of options is on the Options reference page."""
import streamlit as st

import tour
import ui

st.markdown(tour.CSS, unsafe_allow_html=True)
ui.page_title("User guide", "A guided tour. Pick what needs to be done, then follow the steps.")

TASKS = tour.TASKS
labels = [t["label"] for t in TASKS]
with st.container(key="tourtask"):
    chosen = st.radio("What needs to be done?", labels, horizontal=True, key="tour_task", label_visibility="collapsed")
task = TASKS[labels.index(chosen)]
steps = task["steps"]
skey = "tour_step_" + task["id"]
if skey not in st.session_state:
    st.session_state[skey] = 0
cur = min(max(st.session_state[skey], 0), len(steps) - 1)
st.caption(task["blurb"])


def go(i):
    st.session_state[skey] = i


left, right = st.columns([1, 2.3], gap="large")
with left:
    st.markdown('<div class="sect">Steps</div>', unsafe_allow_html=True)
    for i, step in enumerate(steps):
        mark = "✓" if i < cur else str(i + 1)
        kind = "primary" if i == cur else "secondary"
        st.button(mark + "   " + step[0], key=f"go_{task['id']}_{i}", type=kind, use_container_width=True, on_click=go, args=(i,))

title, points, kind, part, target, target_label = steps[cur]
with right:
    st.progress((cur + 1) / len(steps), text=f"Step {cur + 1} of {len(steps)}")
    st.markdown(f'<div class="steptitle"><span class="stepno">{cur + 1}</span>{title}</div>', unsafe_allow_html=True)
    st.markdown("\n".join("- " + p for p in points))
    st.markdown(tour.mock(kind, part), unsafe_allow_html=True)
    b1, b2, b3 = st.columns([1, 1, 2])
    b1.button("← Previous", key="tour_prev", disabled=cur == 0, use_container_width=True, on_click=go, args=(cur - 1,))
    last = cur == len(steps) - 1
    b2.button("Next →", key="tour_next", type="primary", disabled=last, use_container_width=True, on_click=go, args=(cur + 1,))
    if b3.button(target_label + " ↗", key="tour_open", use_container_width=True):
        st.switch_page(target)
    if last:
        st.markdown('<div class="donecard"><b>That is the whole tour for this goal.</b><br>Another goal can be chosen above, '
                    'or the app opened to try it.</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        c1.button("Start this tour again", key="tour_again", use_container_width=True, on_click=go, args=(0,))
        c2.page_link("views/guide.py", label="All options explained", icon="📘")
