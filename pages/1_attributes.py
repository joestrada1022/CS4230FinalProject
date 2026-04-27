from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Twitch Features Dashboard', layout='wide')

BASE_DIR = Path(__file__).resolve().parent.parent
FEATURES_PATH = BASE_DIR / 'twitch_gamers' / 'large_twitch_features.csv'
EDGES_PATH = BASE_DIR / 'twitch_gamers' / 'large_twitch_edges.csv'


@st.cache_data
def load_features(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    numeric_cols = ['views', 'life_time', 'mature', 'dead_account', 'affiliate']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    if 'language' in df.columns:
        df['language'] = df['language'].fillna('Missing').astype(str)
    return df


@st.cache_data
def load_edge_count(path: Path) -> int | None:
    if not path.exists():
        return None
    with path.open('r', encoding='utf-8') as f:
        # subtract header
        return max(sum(1 for _ in f) - 1, 0)



def aggregate_views_by_category(df: pd.DataFrame, category_col: str, agg: str = 'mean', top_n: int | None = None) -> pd.DataFrame:
    temp = df[[category_col, 'views']].copy()
    temp[category_col] = temp[category_col].fillna('Missing').astype(str)
    temp['views'] = pd.to_numeric(temp['views'], errors='coerce')
    temp = temp.dropna(subset=['views'])

    if agg == 'sum':
        result = temp.groupby(category_col, as_index=False)['views'].sum()
    elif agg == 'mean':
        result = temp.groupby(category_col, as_index=False)['views'].mean()
    elif agg == 'median':
        result = temp.groupby(category_col, as_index=False)['views'].median()
    else:
        raise ValueError("agg must be 'sum', 'mean', or 'median'")

    result = result.sort_values('views', ascending=False)
    if top_n is not None:
        result = result.head(top_n)
    result = result.rename(columns={category_col: 'category', 'views': 'value'})
    return result



def aggregate_views_by_lifetime_bins(df: pd.DataFrame, bins: int = 10, agg: str = 'mean') -> pd.DataFrame:
    temp = df[['life_time', 'views']].copy()
    temp['life_time'] = pd.to_numeric(temp['life_time'], errors='coerce')
    temp['views'] = pd.to_numeric(temp['views'], errors='coerce')
    temp = temp.dropna(subset=['life_time', 'views'])
    temp['lifetime_bin'] = pd.cut(temp['life_time'], bins=bins)

    if agg == 'sum':
        result = temp.groupby('lifetime_bin', observed=False, as_index=False)['views'].sum()
    elif agg == 'mean':
        result = temp.groupby('lifetime_bin', observed=False, as_index=False)['views'].mean()
    else:
        raise ValueError("agg must be 'sum' or 'mean'")

    result['bin_label'] = result['lifetime_bin'].astype(str)
    result = result.rename(columns={'views': 'value'})
    return result[['bin_label', 'value']]


st.title('Twitch Features Dashboard')
st.caption('Showcasing views based on various stats from our Twitch dataset.')

if not FEATURES_PATH.exists():
    st.error(f'Missing features file: {FEATURES_PATH.name}')
    st.stop()

features_df = load_features(FEATURES_PATH)
edge_count = load_edge_count(EDGES_PATH)

with st.sidebar:
    st.header('Controls')
    aggregation = st.selectbox('View aggregation', ['mean', 'sum', 'median'], index=0)
    lifetime_bins = st.slider('Number of lifetime bins', min_value=5, max_value=30, value=10)
    top_languages = st.slider('Languages to show', min_value=5, max_value=25, value=15)

    language_options = sorted(features_df['language'].dropna().astype(str).unique().tolist())
    selected_languages = st.multiselect('Filter languages', options=language_options, default=[])
    mature_filter = st.multiselect('Filter mature', options=['0', '1'], default=['0', '1'])
    affiliate_filter = st.multiselect('Filter affiliate', options=['0', '1'], default=['0', '1'])
    dead_filter = st.multiselect('Filter dead_account', options=['0', '1'], default=['0', '1'])

filtered_df = features_df.copy()
if selected_languages:
    filtered_df = filtered_df[filtered_df['language'].isin(selected_languages)]
filtered_df = filtered_df[filtered_df['mature'].astype('Int64').astype(str).isin(mature_filter)]
filtered_df = filtered_df[filtered_df['affiliate'].astype('Int64').astype(str).isin(affiliate_filter)]
filtered_df = filtered_df[filtered_df['dead_account'].astype('Int64').astype(str).isin(dead_filter)]

if filtered_df.empty:
    st.warning('No rows match the current filters.')
    st.stop()

row1 = st.columns(4)
row1[0].metric('Feature rows', f"{len(filtered_df):,}")
row1[1].metric('Avg views', f"{filtered_df['views'].mean():,.0f}")
row1[2].metric('Median views', f"{filtered_df['views'].median():,.0f}")
row1[3].metric('Avg lifetime', f"{filtered_df['life_time'].mean():,.0f}")

row2 = st.columns(3)
row2[0].metric('Languages', f"{filtered_df['language'].nunique():,}")
row2[1].metric('Mature share', f"{filtered_df['mature'].mean() * 100:.1f}%")
row2[2].metric('Edge rows loaded', f"{edge_count:,}" if edge_count is not None else 'Unavailable')

st.divider()
st.subheader('Views by Category')

col1, col2 = st.columns(2)
with col1:
    st.markdown(f'**Views by mature ({aggregation})**')
    mature_chart = aggregate_views_by_category(filtered_df, 'mature', agg=aggregation)
    st.bar_chart(mature_chart.set_index('category'))
    st.dataframe(mature_chart, use_container_width=True, hide_index=True)

with col2:
    st.markdown(f'**Views by affiliate ({aggregation})**')
    affiliate_chart = aggregate_views_by_category(filtered_df, 'affiliate', agg=aggregation)
    st.bar_chart(affiliate_chart.set_index('category'))
    st.dataframe(affiliate_chart, use_container_width=True, hide_index=True)

col3, col4 = st.columns(2)
with col3:
    st.markdown(f'**Views by dead_account ({aggregation})**')
    dead_chart = aggregate_views_by_category(filtered_df, 'dead_account', agg=aggregation)
    st.bar_chart(dead_chart.set_index('category'))
    st.dataframe(dead_chart, use_container_width=True, hide_index=True)

with col4:
    st.markdown(f'**Views by language ({aggregation}, top {top_languages})**')
    language_chart = aggregate_views_by_category(filtered_df, 'language', agg=aggregation, top_n=top_languages)
    st.bar_chart(language_chart.set_index('category'))
    st.dataframe(language_chart, use_container_width=True, hide_index=True)

st.divider()
st.subheader('Views by Lifetime Bin')
lifetime_agg = aggregation if aggregation in {'mean', 'sum'} else 'mean'
if aggregation == 'median':
    st.caption('Lifetime-bin chart uses mean because the notebook only supported mean or sum for lifetime bins.')

lifetime_chart = aggregate_views_by_lifetime_bins(filtered_df, bins=lifetime_bins, agg=lifetime_agg)
st.line_chart(lifetime_chart.set_index('bin_label'))
st.dataframe(lifetime_chart, use_container_width=True, hide_index=True)

st.divider()
st.subheader('Filtered Data Preview')
st.dataframe(filtered_df.head(200), use_container_width=True)
