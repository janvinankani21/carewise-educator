"""CAREWISE Educators: log, track and understand the challenges women educators face.

Run with:  streamlit run app.py   (or double-click run_on_windows.bat on Windows)
"""
from __future__ import annotations

import sys

# ---------------------------------------------------------------- setup checks
if sys.version_info < (3, 9):
    raise SystemExit("CAREWISE needs Python 3.9 or newer. Install Python 3.12 from https://www.python.org/downloads/")

try:
    import streamlit as st
except ImportError:
    raise SystemExit("Streamlit is not installed. Run:  python -m pip install -r requirements.txt")

_missing = []
for _mod in ("pandas", "plotly", "openpyxl"):
    try:
        __import__(_mod)
    except ImportError:
        _missing.append(_mod)
if _missing:
    st.error("Some required packages are missing: **" + ", ".join(_missing) + "**.\n\n"
             "Close this window and run `run_on_windows.bat` again, or run "
             "`python -m pip install -r requirements.txt`.")
    st.stop()

from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from modules import charts, store  # noqa: E402
from modules.schema import (  # noqa: E402
    ACTIVE_STATUSES, AGE_GROUPS, AREAS, CATEGORIES, DONE_STATUSES, EXPERIENCE_BANDS,
    INSTITUTION_TYPES, REPORTED_TO, ROLES, SDG_FOR_CATEGORY, SEVERITIES, STATES, STATUSES, SUBJECTS,
)

st.set_page_config(page_title="CAREWISE Educators", page_icon="🌷", layout="wide")


# Streamlit renamed `use_container_width` to `width="stretch"`; support old and new versions.
def _ver(v: str) -> tuple:
    out = []
    for p in v.split(".")[:2]:
        digits = "".join(ch for ch in p if ch.isdigit())
        out.append(int(digits or 0))
    return tuple(out)


NEW_WIDTH_API = _ver(st.__version__) >= (1, 50)
WIDE = {"width": "stretch"} if NEW_WIDTH_API else {"use_container_width": True}
WIDE_BTN = WIDE

if _ver(st.__version__) < (1, 45):
    st.error(f"Your Streamlit version ({st.__version__}) is too old. Run "
             "`python -m pip install --upgrade -r requirements.txt` and start the app again.")
    st.stop()


import inspect  # noqa: E402

# st.plotly_chart got the `width` argument later than other elements, so check it directly.
_PLOTLY_WIDE = ({"width": "stretch"} if "width" in inspect.signature(st.plotly_chart).parameters
                else {"use_container_width": True})


def chart(fig):
    st.plotly_chart(fig, theme=None, config={"displaylogo": False}, **_PLOTLY_WIDE)


st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1300px;}
.cw-hero {background: linear-gradient(120deg,#F6EAF8 0%,#FFF4EC 100%); border-radius: 16px;
          padding: 22px 26px; margin-bottom: 14px; border: 1px solid #EBD6F0;}
.cw-hero h1 {margin: 0 0 4px 0; font-size: 2rem; color: #4A1458;}
.cw-hero p {margin: 0; color: #4b4b4b; font-size: 1.02rem;}
.cw-card {border: 1px solid #EBD6F0; border-radius: 12px; padding: 14px 16px; background: #fff; min-height: 175px; margin-bottom: 8px;}
.cw-card h4 {margin: 0 0 6px 0; color: #4A1458;}
.cw-pill {display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .82rem;
          background:#F6EAF8; color:#4A1458; margin: 2px 4px 2px 0;}
div[data-testid="stMetric"] {background:#fff; border:1px solid #EBD6F0; border-radius:12px; padding:10px 14px;}
</style>
""", unsafe_allow_html=True)

STATUS_ICON = {"Open": "🟠", "In Progress": "🟡", "Escalated": "🔴", "Resolved": "🟢",
               "Closed - Unresolved": "⚪"}
DISTRICT_OPTIONS = [f"{d}, {s}" for s, ds in STATES.items() for d in ds] + ["Other (type below)"]


# ---------------------------------------------------------------- data helpers
def load_data() -> pd.DataFrame:
    try:
        return store.load()
    except store.DataProblem as e:
        st.error(f"⚠️ {e}")
        if st.button("Reset to sample data"):
            store.reset_to_sample()
            st.rerun()
        st.stop()


def save_data(df: pd.DataFrame) -> bool:
    try:
        store.save(df)
        return True
    except store.DataProblem as e:
        st.error(f"⚠️ {e}")
        return False


def kpis(a: pd.DataFrame) -> dict:
    n = len(a)
    active = int(a["status"].isin(ACTIVE_STATUSES).sum())
    resolved = int((a["status"] == "Resolved").sum())
    done = int(a["status"].isin(DONE_STATUSES).sum())
    med = a.loc[a["status"] == "Resolved", "days_to_resolve"].median()
    return dict(
        n=n, active=active, resolved=resolved,
        rate=(resolved / done * 100) if done else 0,
        median_days=0 if pd.isna(med) else med,
        serious=(a["severity"].isin(["High", "Critical"]).mean() * 100) if n else 0,
        stress=a["stress_level"].mean() if n else 0,
        unreported=(a["reported_to"] == "Not reported yet").mean() * 100 if n else 0,
    )


def needs_attention(a: pd.DataFrame, days: int = 30) -> pd.DataFrame:
    cutoff = pd.Timestamp(date.today() - timedelta(days=days))
    m = a["status"].isin(ACTIVE_STATUSES) & a["severity"].isin(["High", "Critical"]) & (a["logged_date"] < cutoff)
    out = a[m].copy()
    out["days_open"] = (pd.Timestamp(date.today()) - out["logged_date"]).dt.days
    return out.sort_values(["severity", "days_open"], ascending=[False, False])


# ---------------------------------------------------------------- sidebar
df = load_data()
st.sidebar.markdown("## 🌷 CAREWISE\n**Educators**")
PAGES = ["🏠 Home", "📝 Log a challenge", "🔄 Track & update", "📊 Dashboard",
         "📁 Data & export", "🆘 Help & resources"]
if "page" not in st.session_state:
    st.session_state.page = PAGES[0]
if "goto" in st.session_state:  # buttons on Home jump to another page
    st.session_state.page = st.session_state.pop("goto")
page = st.sidebar.radio("Go to", PAGES, key="page", label_visibility="collapsed")
st.sidebar.markdown("---")
st.sidebar.caption(f"📄 {len(df):,} challenge records saved\n\n"
                   "Data is stored only in this folder's `data/challenges.csv`. "
                   "The sample records are synthetic (made up) for practice and dashboards.")
st.sidebar.caption("Supports SDG 3 · 4 · 5 · 8 · 10")


# ================================================================= HOME
if page == PAGES[0]:
    st.markdown("""<div class="cw-hero"><h1>🌷 CAREWISE Educators</h1>
    <p>A safe, simple place for women teachers and faculty to <b>record</b> the challenges they face at work,
    <b>track</b> each one until it is resolved, and <b>see the patterns</b> that institutions need to fix.</p></div>""",
                unsafe_allow_html=True)
    a = store.for_analysis(df)
    k = kpis(a)
    c = st.columns(4)
    c[0].metric("Challenges recorded", f"{k['n']:,}")
    c[1].metric("Still open", f"{k['active']:,}")
    c[2].metric("Resolved (of closed cases)", f"{k['rate']:.0f}%")
    c[3].metric("Median days to resolve", f"{k['median_days']:.0f}")

    st.markdown("### How to use CAREWISE in 3 steps")
    c = st.columns(3)
    steps = [
        ("📝 1. Log", "Write down a challenge in under 2 minutes: workload, pay, safety, growth, wellbeing and more. "
         "You can stay anonymous.", PAGES[1]),
        ("🔄 2. Track", "Update the status as you report it and get a response: Open → In Progress → Resolved. "
         "Old serious cases are flagged.", PAGES[2]),
        ("📊 3. Understand", "The dashboard shows which problems are most common, how fast they are fixed, and "
         "where reporting works.", PAGES[3]),
    ]
    for col, (h, body, target) in zip(c, steps):
        with col:
            st.markdown(f'<div class="cw-card"><h4>{h}</h4>{body}</div>', unsafe_allow_html=True)
            if st.button(f"Open {h.split(' ', 2)[2]}", key=f"go_{target}", **WIDE_BTN):
                st.session_state.goto = target
                st.rerun()

    st.markdown("### Challenge areas tracked")
    pills = "".join(f'<span class="cw-pill">{cat} · {SDG_FOR_CATEGORY[cat].split(" ", 2)[0]} '
                    f'{SDG_FOR_CATEGORY[cat].split(" ", 2)[1]}</span>' for cat in CATEGORIES)
    st.markdown(pills, unsafe_allow_html=True)

    att = needs_attention(a)
    st.markdown("### ⏰ Needs attention")
    if att.empty:
        st.success("No high or critical challenge has been open for more than 30 days. 🎉")
    else:
        st.warning(f"**{len(att)}** high or critical challenges have been open for more than 30 days. "
                   "See them on **Track & update**.")
    st.info("🆘 In danger right now? Call **112** (emergency) or **181** (Women Helpline). "
            "More numbers are on **Help & resources**.")


# ================================================================= LOG
elif page == PAGES[1]:
    st.title("📝 Log a challenge")
    st.caption("Fields marked * are required. Do not write anyone's full name or phone number in the description.")
    if st.session_state.get("just_saved"):
        st.success(f"✅ Saved as **{st.session_state.pop('just_saved')}**. "
                   "You can update it any time on **Track & update**.")
        st.balloons()

    cat = st.selectbox("1️⃣ What kind of challenge is it? *", list(CATEGORIES), key="log_cat")
    st.caption(f"This area links to **{SDG_FOR_CATEGORY[cat]}**.")

    form_no = st.session_state.setdefault("log_form_no", 0)  # new number = fresh empty form after a save
    with st.form(f"log_form_{form_no}"):
        st.markdown("**2️⃣ About the challenge**")
        c1, c2 = st.columns(2)
        sub = c1.selectbox("Specific issue *", CATEGORIES[cat])
        severity = c2.select_slider("How serious is it? *", SEVERITIES, value="Medium")
        desc = st.text_area("Describe what is happening *", height=110, max_chars=1000,
                            placeholder="What happened, since when, and how it affects you. (At least 10 characters)")
        c1, c2, c3 = st.columns(3)
        logged = c1.date_input("Date noticed / logged *", value=date.today(), max_value=date.today())
        reported = c2.selectbox("Reported to", REPORTED_TO)
        status = c3.selectbox("Current status", STATUSES[:3])
        c1, c2 = st.columns(2)
        stress = c1.slider("Your stress level because of this (1 = calm, 10 = very high)", 1, 10, 5)
        hours = c2.number_input("Hours worked last week (all duties)", min_value=0, max_value=100, value=45, step=1)

        st.markdown("**3️⃣ About you** (for patterns only. No name is stored.)")
        c1, c2, c3 = st.columns(3)
        anon = c1.radio("Stay anonymous?", ["Yes", "No"], horizontal=True)
        edu_id = c2.text_input("Your educator code (optional)", placeholder="e.g. EDU-1001",
                               help="Use the same code each time so your records stay together. Leave blank if anonymous.")
        role = c3.selectbox("Role *", ROLES)
        c1, c2, c3 = st.columns(3)
        inst = c1.selectbox("Institution type *", INSTITUTION_TYPES)
        area = c2.selectbox("Area", AREAS)
        subj = c3.selectbox("Subject area", SUBJECTS)
        c1, c2, c3 = st.columns(3)
        district_pick = c1.selectbox("District *", DISTRICT_OPTIONS)
        other_place = c2.text_input("If Other: District, State", placeholder="e.g. Raipur, Chhattisgarh")
        exp = c3.selectbox("Teaching experience", EXPERIENCE_BANDS, index=2)
        age = st.selectbox("Age group", AGE_GROUPS, index=1)
        submitted = st.form_submit_button("💾 Save challenge", type="primary")

    if submitted:
        problems = []
        if len(desc.strip()) < 10:
            problems.append("Please describe the challenge in at least 10 characters.")
        if district_pick.startswith("Other"):
            parts = [p.strip() for p in other_place.split(",")]
            if len(parts) < 2 or not parts[0] or not parts[1]:
                problems.append("You chose 'Other' district. Type it as **District, State** (e.g. Raipur, Chhattisgarh).")
            district, state = (parts[0], parts[1]) if len(parts) >= 2 else ("", "")
        else:
            district, state = [p.strip() for p in district_pick.split(",", 1)]
        if problems:
            for p in problems:
                st.error(p)
            st.warning("Nothing was saved yet. Fix the item above and press Save again. Your answers are still in the form.")
        else:
            rec = dict(
                logged_date=logged.isoformat(),
                educator_id="ANON" if anon == "Yes" or not edu_id.strip() else edu_id.strip().upper(),
                institution_type=inst, area=area, state=state, district=district, role=role,
                subject_area=subj, years_experience=exp, age_group=age, category=cat, sub_issue=sub,
                severity=severity, description=desc.strip(), reported_to=reported, anonymous=anon,
                status=status, action_taken="", stress_level=stress, weekly_work_hours=int(hours),
                sdg_goal=SDG_FOR_CATEGORY[cat],
            )
            new_df, new_id = store.add_record(df, rec)
            if save_data(new_df):
                st.session_state.just_saved = new_id
                st.session_state.log_form_no = form_no + 1
                st.rerun()


# ================================================================= TRACK
elif page == PAGES[2]:
    st.title("🔄 Track & update")
    a = store.for_analysis(df)
    att = needs_attention(a)
    if not att.empty:
        with st.expander(f"⏰ {len(att)} high/critical challenges open for more than 30 days", expanded=False):
            st.dataframe(att[["challenge_id", "logged_date", "days_open", "category", "sub_issue", "severity",
                              "status", "reported_to", "district"]].head(200),
                         hide_index=True, **WIDE,
                         column_config={"logged_date": st.column_config.DateColumn("logged", format="YYYY-MM-DD")})

    st.markdown("#### 🔎 Find a challenge")
    c1, c2, c3, c4 = st.columns([1.7, 1.3, 1, 1.3])
    f_status = c1.multiselect("Status", STATUSES, default=ACTIVE_STATUSES)
    f_cat = c2.multiselect("Type", list(CATEGORIES))
    f_sev = c3.multiselect("Severity", SEVERITIES)
    f_text = c4.text_input("Search ID, code, district or words", placeholder="e.g. CW-01001 or Pune")
    v = df.copy()
    if f_status:
        v = v[v["status"].isin(f_status)]
    if f_cat:
        v = v[v["category"].isin(f_cat)]
    if f_sev:
        v = v[v["severity"].isin(f_sev)]
    if f_text.strip():
        q = f_text.strip().lower()
        hay = (v["challenge_id"] + " " + v["educator_id"] + " " + v["district"] + " " + v["state"] + " "
               + v["sub_issue"] + " " + v["description"]).str.lower()
        v = v[hay.str.contains(q, regex=False)]
    v = v.sort_values(["logged_date", "challenge_id"], ascending=False)
    st.caption(f"{len(v):,} matching records (newest first)")
    show = v[["challenge_id", "logged_date", "status", "category", "sub_issue", "severity", "reported_to",
              "district", "last_updated"]].copy()
    show.insert(2, "⚑", show["status"].map(STATUS_ICON))
    st.dataframe(show, hide_index=True, height=300, **WIDE)

    if v.empty:
        st.info("No records match. Clear some filters above.")
    else:
        st.markdown("#### ✏️ Update a challenge")
        ids = v["challenge_id"].tolist()
        label = {r.challenge_id: f"{r.challenge_id} · {r.sub_issue} · {r.status}" for r in v.itertuples()}
        sel = st.selectbox("Choose the challenge to update", ids, format_func=lambda i: label.get(i, i))
        rec = df[df["challenge_id"] == sel].iloc[0]
        c1, c2 = st.columns([1.1, 1])
        with c1:
            st.markdown(f"**{STATUS_ICON.get(rec.status, '')} {rec.status}** · {rec.category} · "
                        f"**{rec.severity}** severity")
            st.markdown(f"**Issue:** {rec.sub_issue}")
            st.markdown(f"**Description:** {rec.description or '—'}")
            st.caption(f"Logged {rec.logged_date} · {rec.role} · {rec.institution_type} · "
                       f"{rec.district}, {rec.state} · Educator code {rec.educator_id or '—'}")
            if rec.resolution_date:
                st.caption(f"Closed on {rec.resolution_date} after {rec.days_to_resolve} days · "
                           f"Satisfaction {rec.satisfaction or '—'}/5")
        with c2:
            with st.form(f"upd_{sel}"):
                new_status = st.selectbox("Status", STATUSES, index=STATUSES.index(rec.status)
                                          if rec.status in STATUSES else 0)
                new_rep = st.selectbox("Reported to", REPORTED_TO, index=REPORTED_TO.index(rec.reported_to)
                                       if rec.reported_to in REPORTED_TO else 0)
                new_action = st.text_input("Action taken so far", value=rec.action_taken, max_chars=200)
                new_notes = st.text_area("Resolution notes (what was the outcome?)", value=rec.resolution_notes,
                                         max_chars=500, height=80)
                try:
                    default_res = date.fromisoformat(rec.resolution_date) if rec.resolution_date else date.today()
                except ValueError:
                    default_res = date.today()
                logged_d = date.fromisoformat(rec.logged_date)
                res_date = st.date_input("Date closed (used only for Resolved / Closed)",
                                         value=max(default_res, logged_d), min_value=logged_d,
                                         max_value=max(date.today(), logged_d))
                sat_default = int(float(rec.satisfaction)) if rec.satisfaction else 3
                sat = st.slider("Satisfaction with the outcome (only for Resolved / Closed)", 1, 5, sat_default)
                ok = st.form_submit_button("💾 Save update", type="primary")
            if ok:
                changes = dict(status=new_status, reported_to=new_rep, action_taken=new_action.strip(),
                               resolution_notes=new_notes.strip())
                if new_status in DONE_STATUSES:
                    changes.update(resolution_date=res_date.isoformat(), satisfaction=sat)
                if new_status in DONE_STATUSES and not new_notes.strip():
                    st.error("Please add a short resolution note before closing a challenge.")
                else:
                    try:
                        updated = store.update_record(df.copy(), sel, changes)
                    except store.DataProblem as e:
                        st.error(str(e))
                    else:
                        if save_data(updated):
                            st.toast(f"Updated {sel}", icon="✅")
                            st.rerun()


# ================================================================= DASHBOARD
elif page == PAGES[3]:
    st.title("📊 Dashboard")
    a_all = store.for_analysis(df)
    if a_all.empty:
        st.info("No records yet. Log a challenge or reset to the sample data on the Data tab.")
        st.stop()
    lo, hi = a_all["logged_date"].min().date(), a_all["logged_date"].max().date()
    c1, c2, c3, c4 = st.columns([1.3, 1, 1.2, 1.3])
    rng = c1.date_input("Date range", value=(lo, hi), min_value=lo, max_value=max(hi, date.today()))
    f_state = c2.multiselect("State", sorted(a_all["state"].replace("", pd.NA).dropna().unique()))
    f_inst = c3.multiselect("Institution type", INSTITUTION_TYPES)
    f_cat = c4.multiselect("Challenge type", list(CATEGORIES))
    a = a_all
    if isinstance(rng, (tuple, list)) and len(rng) == 2:
        a = a[(a["logged_date"] >= pd.Timestamp(rng[0])) & (a["logged_date"] <= pd.Timestamp(rng[1]))]
    if f_state:
        a = a[a["state"].isin(f_state)]
    if f_inst:
        a = a[a["institution_type"].isin(f_inst)]
    if f_cat:
        a = a[a["category"].isin(f_cat)]

    k = kpis(a)
    c = st.columns(6)
    c[0].metric("Challenges", f"{k['n']:,}")
    c[1].metric("Still open", f"{k['active']:,}")
    c[2].metric("Resolved rate", f"{k['rate']:.0f}%", help="Resolved ÷ (Resolved + Closed - Unresolved)")
    c[3].metric("Median days to fix", f"{k['median_days']:.0f}")
    c[4].metric("High / critical", f"{k['serious']:.0f}%")
    c[5].metric("Not reported", f"{k['unreported']:.0f}%")

    if k["n"] == 0:
        st.info("No records match these filters. Clear a filter above.")
        st.stop()

    # quick insights in plain words
    top_cat = a["category"].value_counts()
    rr = a.groupby("reported_to")["status"].agg(n="size", r=lambda s: (s == "Resolved").mean() * 100)
    rr = rr[rr["n"] >= 5]
    lines = [f"**{top_cat.index[0]}** is the most common challenge ({top_cat.iloc[0] / k['n'] * 100:.0f}% of records)."]
    if "Not reported yet" in rr.index and len(rr) > 1:
        best = rr.drop("Not reported yet")["r"].idxmax()
        lines.append(f"Only **{rr.loc['Not reported yet', 'r']:.0f}%** of unreported challenges got resolved, "
                     f"against **{rr.loc[best, 'r']:.0f}%** when reported to **{best}**.")
    slow = a[a["status"] == "Resolved"].groupby("category")["days_to_resolve"].median().dropna()
    if not slow.empty:
        lines.append(f"**{slow.idxmax()}** takes the longest to fix (median {slow.max():.0f} days).")
    lines.append(f"Average stress level is **{k['stress']:.1f} / 10**; weekly hours average "
                 f"**{a['weekly_work_hours'].mean():.0f}**.")
    st.info("💡 **What the data says**\n\n" + "\n".join(f"- {x}" for x in lines))

    c1, c2 = st.columns(2)
    with c1:
        chart(charts.by_category(a))
    with c2:
        chart(charts.status_by_category(a))
    chart(charts.monthly_trend(a))
    c1, c2 = st.columns(2)
    with c1:
        chart(charts.severity_heatmap(a))
    with c2:
        chart(charts.avg_days_by_category(a))
    c1, c2 = st.columns(2)
    with c1:
        chart(charts.resolution_by_channel(a))
    with c2:
        chart(charts.stress_by_role(a))
    c1, c2 = st.columns(2)
    with c1:
        chart(charts.group_counts(a, "district", "Top 15 districts by number of challenges"))
    with c2:
        chart(charts.group_counts(a, "institution_type", "Challenges by institution type"))
    st.caption("🔒 Privacy: groups with fewer than 5 records are hidden from the charts above so no one can be "
               "identified. The current month appears in the trend once it ends. Hover over any bar for exact numbers.")
    with st.expander("📋 See the filtered data as a table"):
        st.dataframe(df[df["challenge_id"].isin(a["challenge_id"])], hide_index=True, height=350, **WIDE)


# ================================================================= DATA
elif page == PAGES[4]:
    st.title("📁 Data & export")
    st.markdown(f"Your records are saved in **`data/challenges.csv`** inside the app folder ({len(df):,} rows). "
                "Open the Excel download for Power BI or Excel dashboards.")
    c1, c2, c3 = st.columns(3)
    c1.download_button("⬇️ Download CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"carewise_challenges_{date.today()}.csv", mime="text/csv", **WIDE_BTN)
    try:
        xbytes = store.to_excel_bytes(df)
        c2.download_button("⬇️ Download Excel (.xlsx)", xbytes,
                           file_name=f"carewise_challenges_{date.today()}.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", **WIDE_BTN)
    except Exception as e:  # noqa: BLE001
        c2.error(f"Excel export failed: {e}")
    template = pd.DataFrame(columns=store.COLUMNS)
    c3.download_button("⬇️ Blank template (CSV)", template.to_csv(index=False).encode("utf-8-sig"),
                       file_name="carewise_template.csv", mime="text/csv", **WIDE_BTN)

    st.markdown("---")
    st.markdown("#### ⬆️ Upload records (CSV or Excel)")
    st.caption("Needs at least these columns: logged_date, category, severity, status. "
               "Use the template above for the full list.")
    up = st.file_uploader("Choose a file", type=["csv", "xlsx"])
    if up is not None:
        try:
            new = store.read_upload(up)
        except store.DataProblem as e:
            st.error(f"⚠️ {e}")
        else:
            st.success(f"File looks good: {len(new):,} rows.")
            st.dataframe(new.head(10), hide_index=True, **WIDE)
            mode = st.radio("What should happen?", ["Add these rows to my records", "Replace all my records"],
                            horizontal=True)
            if st.button("Apply upload", type="primary"):
                if mode.startswith("Add"):
                    clash = new["challenge_id"].isin(df["challenge_id"])
                    if clash.any():
                        start = int(store.next_id(df).split("-")[1])
                        new.loc[clash, "challenge_id"] = [f"CW-{start + i:05d}" for i in range(int(clash.sum()))]
                    out = pd.concat([df, new], ignore_index=True)
                else:
                    out = new
                if save_data(out):
                    st.success(f"Done. You now have {len(out):,} records.")
                    st.rerun()

    st.markdown("---")
    st.markdown("#### ♻️ Start again")
    sure = st.checkbox("I understand this deletes my records and restores the 1,000 synthetic sample rows")
    if st.button("Reset to sample data", disabled=not sure):
        store.reset_to_sample()
        st.success("Sample data restored.")
        st.rerun()
    st.caption("To start with an empty tracker instead, upload the blank template with 'Replace all my records' "
               "after adding at least one row to it.")


# ================================================================= HELP
elif page == PAGES[5]:
    st.title("🆘 Help & resources")
    st.error("**If you are in danger now, call 112** (Emergency Response Support System).")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
#### 📞 Helplines (India, free)
| Need | Number |
|---|---|
| Emergency (police, ambulance, fire) | **112** |
| Women Helpline (24×7, all states) | **181** |
| National Commission for Women helpline (24×7) | **14490** |
| Tele-MANAS mental health support (24×7, many languages) | **14416** or 1-800-891-4416 |
| Cyber crime (online harassment, fraud) | **1930** · cybercrime.gov.in |
""")
        st.caption("Numbers checked against the National Commission for Women's helpline list "
                   "(ncw.gov.in, last updated Nov 2025) in December 2026.")
    with c2:
        st.markdown("""
#### ⚖️ Your rights at work
- **POSH Act, 2013:** every workplace with 10 or more employees must have an **Internal Committee (ICC)**
  to hear sexual harassment complaints. Complain in writing, normally within **3 months** of the incident.
- **SHe-Box** (shebox.wcd.gov.in): the government's online portal for workplace sexual harassment complaints.
- **Maternity Benefit Act:** up to 26 weeks of paid maternity leave for eligible employees.
- **Equal Remuneration** (now under the Code on Wages): equal pay for the same work.
- Colleges and universities must have a **grievance redressal** mechanism and a **Women's Cell**.
""")
    st.markdown("""
#### 💡 Tips for getting a challenge resolved
1. **Write it down early** (this app does that): dates, what happened, who was told.
2. **Report it in writing** to the right person and keep a copy. In the sample data, unreported
   challenges are resolved far less often.
3. **Follow up** after 2 weeks and update the status here.
4. **Escalate** if nothing happens in 30 days: Principal → Management → Education Department / University.
5. **Talk to someone** you trust, or call Tele-MANAS (14416) if stress is affecting your sleep or health.
""")
    st.caption("CAREWISE is a record-keeping and awareness tool. It is not legal advice and does not send "
               "complaints anywhere on its own.")
