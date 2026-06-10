import streamlit as st
import folium
from streamlit_folium import st_folium
from dotenv import load_dotenv
from agents import Agent, Runner
import os

load_dotenv()

# ── Data ────────────────────────────────────────────────────────────────────

SANDWICHES = [
    {"name": "BLT", "region": "United States", "city": "New York", "lat": 40.71, "lon": -74.01,
     "description": "Bacon, lettuce, and tomato on toasted white bread. An American classic since the early 1900s."},
    {"name": "Club Sandwich", "region": "United States", "city": "Saratoga Springs, NY", "lat": 43.08, "lon": -73.78,
     "description": "Triple-decker with turkey, bacon, lettuce, tomato, and mayo. First served at the Saratoga Club House ~1894."},
    {"name": "Philly Cheesesteak", "region": "United States", "city": "Philadelphia", "lat": 39.95, "lon": -75.17,
     "description": "Thinly sliced ribeye with melted cheese on a hoagie roll. Created by Pat Olivieri in 1930."},
    {"name": "Po'Boy", "region": "United States", "city": "New Orleans", "lat": 29.95, "lon": -90.07,
     "description": "Crispy French bread with fried seafood or roast beef. Born in 1929 during a streetcar workers' strike."},
    {"name": "Lobster Roll", "region": "United States", "city": "Connecticut", "lat": 41.60, "lon": -72.69,
     "description": "Fresh lobster with mayo or butter in a split-top bun. A New England summer staple."},
    {"name": "Cubano", "region": "Cuba / Florida", "city": "Tampa / Havana", "lat": 23.13, "lon": -82.38,
     "description": "Ham, roasted pork, Swiss cheese, pickles, mustard on Cuban bread — pressed flat."},
    {"name": "Cemita", "region": "Mexico", "city": "Puebla", "lat": 19.04, "lon": -98.20,
     "description": "Sesame-seeded roll with milanesa, avocado, chipotle, and Oaxacan string cheese."},
    {"name": "Choripán", "region": "Argentina", "city": "Buenos Aires", "lat": -34.60, "lon": -58.38,
     "description": "Grilled chorizo in crusty bread with chimichurri. Argentina's favourite street food."},
    {"name": "Chivito", "region": "Uruguay", "city": "Montevideo", "lat": -34.90, "lon": -56.19,
     "description": "Steak with ham, mozzarella, bacon, egg, olives, and peppers. Uruguay's national sandwich."},
    {"name": "Croque Monsieur", "region": "France", "city": "Paris", "lat": 48.85, "lon": 2.35,
     "description": "Hot ham and Gruyère on buttered bread with béchamel. Parisian café staple since 1910."},
    {"name": "Bocadillo de Jamón", "region": "Spain", "city": "Madrid", "lat": 40.42, "lon": -3.70,
     "description": "Jamón ibérico in a crusty baguette. Spain's most beloved everyday sandwich."},
    {"name": "Tramezzino", "region": "Italy", "city": "Venice", "lat": 45.44, "lon": 12.32,
     "description": "Soft crustless triangular sandwich with various fillings. Invented in Turin in 1925."},
    {"name": "Smørrebrød", "region": "Denmark", "city": "Copenhagen", "lat": 55.68, "lon": 12.57,
     "description": "Open-faced rye bread with pickled herring, eggs, or cold cuts. Danish tradition since the 1800s."},
    {"name": "Döner Kebab", "region": "Turkey / Germany", "city": "Berlin", "lat": 52.52, "lon": 13.40,
     "description": "Rotating spit-roasted meat in flatbread with veggies and sauce. Popularised in Berlin in the 1970s."},
    {"name": "Bánh Mì", "region": "Vietnam", "city": "Ho Chi Minh City", "lat": 10.82, "lon": 106.63,
     "description": "French baguette with Vietnamese pâté, pickled daikon, cilantro, and chili. A colonial fusion classic."},
    {"name": "Katsu Sando", "region": "Japan", "city": "Tokyo", "lat": 35.68, "lon": 139.69,
     "description": "Panko-breaded pork cutlet with tonkatsu sauce in fluffy milk bread. A Tokyo convenience store staple."},
    {"name": "Vada Pav", "region": "India", "city": "Mumbai", "lat": 19.08, "lon": 72.88,
     "description": "Spiced potato fritter in a soft bun with chutneys. Mumbai's iconic street food since the 1960s."},
    {"name": "Bunny Chow", "region": "South Africa", "city": "Durban", "lat": -29.86, "lon": 31.02,
     "description": "Hollowed-out bread loaf filled with curry. Created by Indian workers in Durban in the 1940s."},
    {"name": "Shawarma", "region": "Lebanon / Middle East", "city": "Beirut", "lat": 33.89, "lon": 35.50,
     "description": "Spiced meat shaved from a vertical rotisserie, wrapped in flatbread with tahini and pickles."},
    {"name": "Falafel Pita", "region": "Israel / Levant", "city": "Tel Aviv", "lat": 32.09, "lon": 34.79,
     "description": "Deep-fried chickpea balls in pita with hummus, tahini, and Israeli salad."},
    {"name": "Pepito", "region": "Venezuela", "city": "Caracas", "lat": 10.49, "lon": -66.88,
     "description": "Beef tenderloin with avocado, fried egg, and cheese in a crusty roll. Venezuelan street food staple."},
    {"name": "Medianoche", "region": "Cuba", "city": "Havana", "lat": 23.50, "lon": -80.00,
     "description": "Like a Cubano on sweet egg bread — traditionally eaten at midnight after dancing."},
    {"name": "Francesinha", "region": "Portugal", "city": "Porto", "lat": 41.15, "lon": -8.61,
     "description": "Stacked meat sandwich smothered in a spicy beer-tomato sauce with melted cheese. Porto's pride."},
]

ETYMOLOGY = """
The word **sandwich** was born from a scandal. In 1762, John Montagu — the **4th Earl of Sandwich** —
refused to leave the gambling table for dinner. He reportedly ordered his meat tucked between two slices
of bread so he could eat without pausing the game. His companions, impressed, began ordering *"the same
as Sandwich"* — and the name stuck.

But Montagu didn't invent the concept. Humans have been stuffing fillings between bread for millennia:

- **Ancient Rome** had *ofella* — meat between flatbread sold by street vendors
- **Medieval Jewish Passover** included *hillel sandwich* — bitter herbs between matzo, documented in the Talmud (1st century BCE)
- **Ottoman Empire** had flatbread wraps long before Montagu sat down to his cards
- **17th-century England** had "bread and meat" snacks common among labourers

What Montagu gave us wasn't the food — he gave us the **word**.
"""

# ── Agents ───────────────────────────────────────────────────────────────────

@st.cache_resource
def get_agents():
    trivia = Agent(
        name="Sandwich Trivia Master",
        instructions="""You are an enthusiastic sandwich trivia quiz master. Your job:
1. Ask ONE multiple-choice trivia question about sandwiches (history, ingredients, origins, etymology, culture).
2. Give 4 options labeled A, B, C, D.
3. Wait for the user's answer (A/B/C/D or the full text).
4. Tell them if they got it right or wrong, reveal the correct answer, and share a fun fact about it.
5. Ask if they want another question.

Keep it fun, energetic, and educational. Questions should vary in difficulty.""",
        model="gpt-4o-mini",
    )
    funfact = Agent(
        name="Sandwich Historian",
        instructions="You are a sandwich historian. Given a topic, produce a single fascinating paragraph (3-4 sentences) of trivia. Be surprising and specific — avoid generic facts.",
        model="gpt-4o-mini",
    )
    return trivia, funfact

# ── App ──────────────────────────────────────────────────────────────────────

st.set_page_config(page_title="sandwich.wiki", page_icon="🥪", layout="wide")

st.markdown(
    "<h1 style='font-size:2.5rem; margin-bottom:0'>🥪 sandwich.wiki</h1>"
    "<p style='color:gray; margin-top:0'>Everything you never knew you needed to know about sandwiches</p>",
    unsafe_allow_html=True,
)

tab_about, tab_map, tab_trivia = st.tabs(["📖 About & Etymology", "🗺️ World Map", "🎯 Trivia Bot"])

# ── Tab 1: About ─────────────────────────────────────────────────────────────
with tab_about:
    st.header("The Origin of the Word")
    st.markdown(ETYMOLOGY)

    st.divider()
    st.subheader("Quick Facts")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Sandwiches on the map", len(SANDWICHES))
    col2.metric("Countries represented", len({s["region"] for s in SANDWICHES}))
    col3.metric("Earl of Sandwich's gambling debt", "£500,000+")
    col4.metric("Sandwiches eaten in the US daily", "~300 million")

    st.divider()
    st.subheader("AI Fun Fact Generator")
    topic = st.text_input("Enter a sandwich topic (e.g. 'club sandwich', 'bread history', 'banh mi'):", placeholder="club sandwich")
    if st.button("Generate Fun Fact", type="primary") and topic:
        _, funfact_agent = get_agents()
        with st.spinner("Digging through sandwich history..."):
            result = Runner.run_sync(funfact_agent, f"Tell me a surprising fact about: {topic}")
            st.info(result.final_output)

# ── Tab 2: World Map ──────────────────────────────────────────────────────────
with tab_map:
    st.header("Sandwiches of the World")
    st.caption(f"Explore {len(SANDWICHES)} sandwiches across {len({s['region'] for s in SANDWICHES})} regions. Click a pin for details.")

    m = folium.Map(location=[20, 10], zoom_start=2, tiles="CartoDB positron")

    for s in SANDWICHES:
        popup_html = f"""
        <div style="font-family:sans-serif; max-width:200px">
            <h4 style="margin:0 0 4px 0">{s['name']}</h4>
            <p style="color:#666; margin:0 0 6px 0; font-size:12px">{s['city']} · {s['region']}</p>
            <p style="margin:0; font-size:13px">{s['description']}</p>
        </div>
        """
        folium.Marker(
            location=[s["lat"], s["lon"]],
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=s["name"],
            icon=folium.Icon(color="orange", icon="cutlery", prefix="fa"),
        ).add_to(m)

    st_folium(m, width="100%", height=520, returned_objects=[])

    st.subheader("All Sandwiches")
    cols = st.columns(3)
    for i, s in enumerate(SANDWICHES):
        with cols[i % 3]:
            with st.expander(f"**{s['name']}** — {s['region']}"):
                st.write(s["description"])

# ── Tab 3: Trivia Bot ─────────────────────────────────────────────────────────
with tab_trivia:
    st.header("Sandwich Trivia Bot")
    st.caption("Test your sandwich knowledge! The bot will quiz you with multiple-choice questions.")

    if "trivia_messages" not in st.session_state:
        st.session_state.trivia_messages = []
    if "trivia_agent_input" not in st.session_state:
        st.session_state.trivia_agent_input = None

    # Display chat history
    for msg in st.session_state.trivia_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Start button if no conversation yet
    if not st.session_state.trivia_messages:
        if st.button("🎯 Start Trivia!", type="primary"):
            trivia_agent, _ = get_agents()
            with st.spinner("Preparing your first question..."):
                result = Runner.run_sync(trivia_agent, "Start the trivia game! Ask me a sandwich question.")
                bot_msg = result.final_output
                st.session_state.trivia_agent_input = result.to_input_list()
            st.session_state.trivia_messages.append({"role": "assistant", "content": bot_msg})
            st.rerun()

    # Chat input
    if st.session_state.trivia_messages:
        if user_input := st.chat_input("Your answer..."):
            st.session_state.trivia_messages.append({"role": "user", "content": user_input})

            trivia_agent, _ = get_agents()
            prev_input = st.session_state.trivia_agent_input or []
            next_input = prev_input + [{"role": "user", "content": user_input}]

            with st.spinner("Judging your answer..."):
                result = Runner.run_sync(trivia_agent, next_input)
                bot_msg = result.final_output
                st.session_state.trivia_agent_input = result.to_input_list()

            st.session_state.trivia_messages.append({"role": "assistant", "content": bot_msg})
            st.rerun()

        if st.button("🔄 Reset Trivia"):
            st.session_state.trivia_messages = []
            st.session_state.trivia_agent_input = None
            st.rerun()
