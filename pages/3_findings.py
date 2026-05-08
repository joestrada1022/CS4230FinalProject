import streamlit as st

st.set_page_config(page_title='Findings Overview', layout='wide')
st.title('General Overview of Findings')
st.write("This page summarizes our final conclusions, limitations, and ethical considerations based on our Twitch network analysis.")

st.header("1. Project Recap & Main Research Questions")
st.markdown("""
Our goal was to analyze the structure of the Twitch Gamers network (168k streamers, 6.7M mutual connections) and understand how streamer attributes relate to their network connectivity. 
* **RQ1:** How does the network degree distribution behave? 
* **RQ2:** Do specific attributes (e.g., being an affiliate or speaking a certain language) correlate with higher network centrality?
""")

st.header("2. Key Findings & Network Patterns")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Network Structure")
    st.markdown("""
    * **Heavy-Tailed Distribution:** Like many social networks, the Twitch network exhibits a power-law degree distribution. The median streamer has 32 mutual connections, but the network is heavily skewed by a tiny fraction of "hub" streamers who have up to 35,000 mutuals.
    * **Density:** Despite having nearly 6.8 million edges, the network is relatively sparse compared to a fully connected graph, highlighting that communities are clustered.
    """)

with col2:
    st.subheader("Attributes vs. Connectivity")
    st.markdown("""
    * **Affiliate Status:** Counterintuitively, streamers who are **not** affiliates generally have a higher average degree (~89 mutuals) than affiliates (~72 mutuals). This might suggest that non-affiliates engage more heavily in "follow-for-follow" networking, or that affiliate status requires organic viewership rather than just raw connection counts.
    * **Language Communities:** English (EN) and Swedish (SV) speakers form the most densely connected communities (averaging 93 and 60 mutuals respectively), whereas Russian (RU) streamers have the lowest average connectivity (~27 mutuals).
    * **Mature Status:** Interestingly, accounts flagged as mature have **higher connectivity** (88 vs 74 mutuals) but **significantly lower average views** (113k vs 254k) than non-mature accounts. They are more tightly networked but reach a smaller broadcast audience.
    * **Account Activity:** Active accounts maintain nearly 5x the mutual connections of dead accounts (82 vs 17), indicating that network ties decay or fail to form for inactive users.
    """)

st.header("3. Limitations")
st.info("""
**Data Constraints:**
* **Static Snapshot:** The dataset represents a single point in time. We cannot observe how network ties form or decay over time.
* **Mutuals Only:** The dataset only includes mutual connections. Unidirectional interactions (like typical viewers following a big streamer) are missing, which hides the true broadcast reach.
* **Missing Data:** Some user properties like language or lifetime had missing values which were excluded from certain aggregations, potentially introducing bias.
""")

st.header("4. Ethical Issues")
st.warning("""
**Data Scraping & Privacy:**
* Although Twitch data is technically public, aggregating massive amounts of data into a social graph can surface insights that users did not explicitly consent to be analyzed for research.
* **Deanonymization Risk:** Even though the users are identified by numeric IDs, overlaying exact view counts, lifetimes, and connection numbers could potentially be used to re-identify specific real-world streamers.
* **Algorithmic Bias:** Analyzing what makes a streamer "successful" (high views/high connections) might inadvertently promote certain demographics (e.g., English-speaking) as a baseline, ignoring marginalized communities.
""")
