import streamlit as st
import pandas as pd
import random

past_perf = {
    "Badminton": {"Winner": ["Suresh"], "Runner": ["SudheerBhargav"]},
    "Table tennis": {"Winner": ["Raviteja"], "Runner": ["Nikhilesh"]},
    "Chess": {"Winner": ["RaVI TEJA"], "Runner": ["Vinod"]},
    "Carroms": {"Winner": ["Vinod"], "Runner": ["Ramprasad"]},
    "Tennis": {"Winner": ["D Venkateswara rao"], "Runner": ["M Chandrakiran"]},
    "Cricket": {"Winner": ["Dhanvantari"], "Runner": ["Sushrutha"]},
}

def parse_game_preferences(pref_str):
    if pd.isna(pref_str): return []
    return [g.strip() for g in pref_str.split(",")]

def get_perf_tag(name, game):
    if game in past_perf:
        if name in past_perf[game].get("Winner", []):
            return "Winner"
        if name in past_perf[game].get("Runner", []):
            return "Runner-up"
    return ""

uploaded_csv = st.file_uploader("Upload Sports Meet Registration CSV", type=["csv"])

if uploaded_csv:
    df = pd.read_csv(uploaded_csv)
    df["Preferences"] = df["Sports Interested"].apply(parse_game_preferences)
    
    group_labels = ["Group A", "Group B", "Group C"]
    names_male = df[df["Sex"].str.lower() == "male"]["Name"].tolist()
    names_female = df[df["Sex"].str.lower() == "female"]["Name"].tolist()
    assigned_groups = {}
    
    perf_tags = {}
    for idx, row in df.iterrows():
        name = row["Name"]
        pf = {g: get_perf_tag(name, g) for g in parse_game_preferences(row["Sports Interested"])}
        perf_tags[name] = pf
    
    win_male = [n for n in names_male if "Winner" in perf_tags[n].values()]
    other_male = [n for n in names_male if n not in win_male]
    for idx, name in enumerate(win_male):
        assigned_groups[name] = group_labels[idx % 3]
    for idx, name in enumerate(other_male):
        assigned_groups[name] = group_labels[(idx+len(win_male)) % 3]
    win_female = [n for n in names_female if "Winner" in perf_tags[n].values()]
    other_female = [n for n in names_female if n not in win_female]
    for idx, name in enumerate(win_female):
        assigned_groups[name] = group_labels[idx % 3]
    for idx, name in enumerate(other_female):
        assigned_groups[name] = group_labels[(idx+len(win_female)) % 3]
    df["Group"] = df["Name"].map(assigned_groups)
    
    df["Performance"] = df["Name"].map(lambda n: "; ".join([f"{g}:{t}" for g,t in perf_tags.get(n, {}).items() if t]))
    
    st.write("All Players Grouped (with past performance)")
    st.dataframe(df[["Name", "Age", "Sex", "Group", "Sports Interested", "Performance"]])

    games_flat = set(sum(df["Preferences"].tolist(), []))
    selected_game = st.selectbox("Select Sport:", sorted(games_flat))
    selected_sex = st.selectbox("Select Sex:", ["Any", "Male", "Female"])
    mask = df["Preferences"].apply(lambda prefs: selected_game in prefs)
    if selected_sex != "Any":
        mask &= df["Sex"].str.lower() == selected_sex.lower()
    filtered = df[mask]
    st.write(f"{selected_game} ({selected_sex})")
    st.dataframe(filtered[["Name", "Age", "Sex", "Group", "Sports Interested", "Performance"]])
