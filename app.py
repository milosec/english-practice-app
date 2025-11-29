import streamlit as st
import sqlite3
import random

# Database helpers
def get_random_verb():
    conn = sqlite3.connect("verbs.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM verbs")
    total = c.fetchone()[0]
    rid = random.randint(1, total)
    c.execute("SELECT infinitive, past_simple, past_participle FROM verbs WHERE id=?", (rid,))
    verb = c.fetchone()
    conn.close()
    return verb

def get_random_noun():
    conn = sqlite3.connect("nouns.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM nouns")
    total = c.fetchone()[0]
    rid = random.randint(1, total)
    c.execute("SELECT noun, starts_with_vowel, countable FROM nouns WHERE id=?", (rid,))
    noun = c.fetchone()
    conn.close()
    return noun[0], bool(noun[1]), bool(noun[2])

# Session state for score and current item
if "correct" not in st.session_state:
    st.session_state.correct = 0
    st.session_state.total = 0
    st.session_state.streak = 0
    st.session_state.mode = "Verbs (Tenses)"
    st.session_state.current_verb = get_random_verb()
    st.session_state.current_noun = get_random_noun()
    st.session_state.show_result = False
    st.session_state.tense = "Past Simple"

# Sidebar for mode and score
st.sidebar.title("English Practice App")
mode = st.sidebar.radio("Practice Mode", ["Verbs (Tenses)", "Nouns (Articles)"])

if mode != st.session_state.mode:
    st.session_state.mode = mode
    st.session_state.show_result = False
    st.session_state.current_verb = get_random_verb()
    st.session_state.current_noun = get_random_noun()

st.sidebar.divider()
st.sidebar.metric("Correct", st.session_state.correct)
st.sidebar.metric("Total", st.session_state.total)
st.sidebar.metric("Accuracy", f"{(st.session_state.correct / st.session_state.total * 100):.1f}%" if st.session_state.total > 0 else "0%")
st.sidebar.metric("Streak", st.session_state.streak)

if st.sidebar.button("Reset Score"):
    st.session_state.correct = 0
    st.session_state.total = 0
    st.session_state.streak = 0
    st.rerun()

# Main interface
st.title("English Practice – Verbs & Nouns")

if st.session_state.mode == "Verbs (Tenses)":
    tense = st.radio("Tense", ["Past Simple", "Present Perfect", "Past Participle", "Future (will)", "Future (be going to)"], horizontal=True)
    if tense != st.session_state.tense:
        st.session_state.tense = tense
        st.session_state.show_result = False

    infinitive, past_simple, past_part = st.session_state.current_verb

    if tense == "Past Simple":
        q = f"Past Simple of **{infinitive}**?"
        ans = past_simple
    elif tense == "Present Perfect":
        q = f"Past Participle for Present Perfect of **{infinitive}** (I have ... )?"
        ans = past_part
    elif tense == "Past Participle":
        q = f"Past Participle of **{infinitive}**?"
        ans = past_part
    elif tense == "Future (will)":
        q = f"Future with 'will': Tomorrow I will **{infinitive}** (write the verb form)?"
        ans = infinitive
    else:
        q = f"Future with 'be going to': I am going to **{infinitive}** (full phrase)?"
        ans = f"I am going to {infinitive}"

    st.subheader(q)
    user = st.text_input("Answer:", key="verb_input").strip().lower()

    correct = user == ans.lower()

else:  # Nouns mode
    noun, vowel, countable = st.session_state.current_noun
    st.subheader(f"Correct article for **{noun}**?? (a/an/the/–)")
    st.caption("– means no article. For general use.")
    user = st.text_input("Answer:", key="noun_input").strip().lower()

    if countable:
        article = "an" if vowel else "a"
    else:
        article = "–"
    possible_correct = [article, "the"]
    correct = user in possible_correct or user == article + " " + noun or user == "the " + noun or (article == "–" and (user == "–" or user == ""))

# Buttons
col1, col2 = st.columns(2)
with col1:
    if st.button("Check", type="primary"):
        st.session_state.show_result = True
        st.session_state.total += 1
        if correct:
            st.session_state.correct += 1
            st.session_state.streak += 1
        else:
            st.session_state.streak = 0
        st.rerun()

with col2:
    if st.button("Next"):
        if st.session_state.mode == "Verbs (Tenses)":
            st.session_state.current_verb = get_random_verb()
        else:
            st.session_state.current_noun = get_random_noun()
        st.session_state.show_result = False
        st.rerun()

# Result
if st.session_state.show_result:
    if correct:
        st.success("Correct! 🎉")
        st.balloons()
    else:
        if st.session_state.mode == "Verbs (Tenses)":
            st.error(f"Wrong! Correct: **{ans}**")
        else:
            st.error(f"Wrong! Possible: **{article} {noun}** or **the {noun}** (general use)")