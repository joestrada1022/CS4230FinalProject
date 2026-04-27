import streamlit as st
import pandas as pd
from pathlib import Path
import numpy as np

st.set_page_config(page_title='Mutual Connections', layout='wide')

BASE_DIR = Path(__file__).resolve().parent.parent
EDGES_PATH = BASE_DIR / 'twitch_gamers' / 'large_twitch_edges.csv'

@st.cache_data
def load_edges_data(path: Path):
    if not path.exists():
        return None

    df = pd.read_csv(path)

    # calc degree for each node
    degrees1 = df['numeric_id_1'].value_counts()
    degrees2 = df['numeric_id_2'].value_counts()

    total = degrees1.add(degrees2, fill_value=0)

    stats = {
        'total_edges': len(df),
        'total_nodes': len(total),
        'avg_deg': total.mean(),
        'median_deg': total.median(),
        'max_deg': total.max()
    }

    return total, stats


st.title('Mutual Connections')
st.write("This page shows charts for the mutual connections between Twitch users.")
st.write("Currently displaying average degree counts and other graph statistics.")


if not EDGES_PATH.exists():
    st.error(f'missing edges file: {EDGES_PATH.name}')
    st.stop()

with st.spinner("loading data..."):
    result = load_edges_data(EDGES_PATH)
    if result is None:
        st.error('failed to load data')
        st.stop()
    degrees, stats = result

col1, col2, col3, col4 = st.columns(4)

col1.metric('total users (nodes)', f'{stats['total_nodes']:,}')
col2.metric('mutual connections (edges)', f'{stats['total_edges']:,}')
col3.metric('average degree', f'{stats['avg_deg']:.2f}')
col4.metric('median degree', f'{stats['median_deg']:.0f}')

st.divider()

st.subheader('degree distribution')
st.write('the distribution of mutual connections (degrees) across all users in the dataset. as is common in social networks, most users have a small number of connections while a few are highly connected')

# histogram
bins = [0,5,10,25,50,100,250,500,1000,5000,np.inf]
labels = ['0-5', '6-10', '11-25', '26-50', '51-100', '101-250', '251-500', '501-1000', '1001-5000', '5000+']

degree_binned = pd.cut(degrees, bins=bins, labels=labels, right=True)
binned_counts = degree_binned.value_counts().reindex(labels)

chart_data = pd.DataFrame({
    'degree range': binned_counts.index.astype(str),
    'user count': binned_counts.values
})

st.bar_chart(chart_data.set_index('degree range'))

st.divider()

col_left, col_right = st.columns([1,2])

with col_left:
    st.subheader('top connected users')
    st.write('users with the higest number of mutual connections.')
    top_n = st.slider('select number of top users to display', min_value=5, max_value=100, value=15)
    top_users = degrees.nlargest(top_n).reset_index()
    top_users.columns = ['user id', 'connection count']
    st.dataframe(top_users, hide_index=True)
with col_right:
    st.subheader('comparison')
    st.info('in the future we plan to have a way for users to compare with certain attributes on the attribute page')