import streamlit as st

st.set_page_config(page_title='Findings Overview', layout='wide')
st.title('General Overview of Findings')
st.write("This page presents a general overview of our findings.")
st.write("You can compare these to your own insights using the interactive features on the previous two pages.")
st.markdown("""
- **Mutual Connections**: We observed that the average degree of connections among Twitch users is relatively low, indicating that 
            most users have a limited number of mutual connections. 
- **Degree Distribution**: The degree distribution represents a power-law pattern, where a small number of users have a large number of connections, 
            while the majority have very few. 
- **User Engagement**: Users with higher degrees of connections tend to be more engaged on the platform, 
            participating in more streams and interacting with a wider variety of content.
""")