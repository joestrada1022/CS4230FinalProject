import streamlit as st
from pathlib import Path
import pandas as pd

st.set_page_config(page_title='Mutual Connections', layout='wide')
st.title('Mutual Connections')
st.write("This page shows charts for the mutual connections between Twitch users.")
st.write("Currently displaying average degree counts and other graph statistics.")

BASE_DIR = Path(__file__).resolve().parent.parent
EDGES_PATH = BASE_DIR / 'twitch_gamers' / 'large_twitch_edges.csv'
