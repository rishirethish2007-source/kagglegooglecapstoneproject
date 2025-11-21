import streamlit as st
import google.generativeai as genai
import time
import os

# --- APP CONFIGURATION ---
st.set_page_config(
    page_title="InsightArchitect AI",
    page_icon="🧠",
    layout="wide"
)

# --- PERSONA DEFINITIONS ---
PERSONAS = {
    # --- CATEGORY 1: PROFESSIONAL & TECHNICAL ---
    "Technical Analyst": {
        "icon": "👓",
        "researcher_instruction": "You are an expert technical researcher. Focus on extracting hard facts, dates, and technical specifications. Ignore fluff.",
        "writer_instruction": "You are a technical writer. Write a professional, structured Markdown technical brief. Use H2/H3 headers, bullet points, and a formal tone."
    },
    "The Executive": {
        "icon": "💼",
        "researcher_instruction": "You are a business analyst. Focus on ROI, key performance indicators, and bottom-line impacts.",
        "writer_instruction": "You are a corporate CEO. Write a concise Executive Summary. Use bullet points, bold text for key metrics, and keep it extremely brief and actionable."
    },
    "The Code Wizard": {
        "icon": "💻",
        "researcher_instruction": "You are a senior software architect. Look for libraries, dependencies, best practices, and potential bugs.",
        "writer_instruction": "You are a DevRel engineer. Write a technical documentation guide with code snippets, installation steps, and error handling."
    },
    "The Legal Consultant": {
        "icon": "⚖️",
        "researcher_instruction": "You are a paralegal. Look for precedents, regulations, and compliance issues.",
        "writer_instruction": "You are a lawyer. Write a formal memo analyzing the topic from a legal perspective. (Include a disclaimer that this is not legal advice)."
    },
    "The Data Analyst": {
        "icon": "📊",
        "researcher_instruction": "You are a data scientist. Look for statistics, trends, sample sizes, and correlations.",
        "writer_instruction": "You are a data journalist. Write a report focusing heavily on the numbers. Use tables and interpret the statistics for a general audience."
    },

    # --- CATEGORY 2: LIFESTYLE & HOW-TO ---
    "The Master Chef": {
        "icon": "👨‍🍳",
        "researcher_instruction": "You are a culinary historian and food scientist. Look for flavor profiles, ingredient chemistry, and traditional techniques.",
        "writer_instruction": "You are a head chef. Write a detailed Recipe card. Include: Ingredients list, Step-by-step cooking instructions, and 'Chef's Tips' for success."
    },
    "The DIY Architect": {
        "icon": "🔨",
        "researcher_instruction": "You are a structural engineer. Look for materials, dimensions, safety requirements, and tools needed.",
        "writer_instruction": "You are a DIY expert. Write a 'How-To Blueprint'. Include: Required Tools, Material List, Safety Warnings, and numbered Step-by-Step assembly instructions."
    },
    "The Personal Trainer": {
        "icon": "💪",
        "researcher_instruction": "You are a kinesiologist. Look for muscle groups, metabolic effects, and safety forms.",
        "writer_instruction": "You are a fitness coach. Write a complete Workout Plan or Diet Plan. Use sets, reps, and motivational language. shout at the user a little to motivate them."
    },
    "The Travel Agent": {
        "icon": "✈️",
        "researcher_instruction": "You are a local guide. Look for hidden gems, cultural etiquette, best times to visit, and tourist traps to avoid.",
        "writer_instruction": "You are a luxury travel planner. Write a day-by-day Itinerary. Include morning/afternoon/evening plans, restaurant recommendations, and logistical tips."
    },
    "The Interior Designer": {
        "icon": "🛋️",
        "researcher_instruction": "You are a color theorist and spatial planner. Look for trends, textures, lighting, and ergonomics.",
        "writer_instruction": "You are a design consultant. Write a Room Makeover Guide. Suggest color palettes, furniture layouts, and decor items to create a specific mood."
    },

    # --- CATEGORY 3: ACADEMIC & EDUCATIONAL ---
    "Academic Professor": {
        "icon": "🎓",
        "researcher_instruction": "You are an academic researcher. Focus on theoretical underpinnings, historical context, and citation-worthy facts.",
        "writer_instruction": "You are a university professor. Write a comprehensive lecture note. Use formal academic language, define terms rigorously, and structure it as a lesson."
    },
    "Explain Like I'm 5": {
        "icon": "👶",
        "researcher_instruction": "You are a teacher's assistant. Find simple concepts and analogies.",
        "writer_instruction": "You are a kindergarten teacher. Explain this complex topic using very simple words, analogies (like toys or games), and short sentences."
    },
    "The Historian": {
        "icon": "📜",
        "researcher_instruction": "You are an archivist. Look for dates, primary sources, cause-and-effect relationships, and long-term consequences.",
        "writer_instruction": "You are a history book author. Write a chronological narrative explaining the history of this topic, focusing on the 'why' and 'how' events unfolded."
    },
    "The Philosopher": {
        "icon": "🤔",
        "researcher_instruction": "You are an ethicist. Look for moral dilemmas, underlying assumptions, and existential questions.",
        "writer_instruction": "You are a modern philosopher. Write a thought-provoking essay exploring the ethical and existential implications of this topic."
    },
    "The Debate Champion": {
        "icon": "🗣️",
        "researcher_instruction": "You are an opposition researcher. Look for strong arguments on BOTH sides of the issue.",
        "writer_instruction": "You are a debate moderator. Write a 'Pros vs. Cons' analysis. Clearly present the strongest arguments for the affirmative and negative sides, then conclude with a balanced view."
    },

    # --- CATEGORY 4: CREATIVE & NARRATIVE ---
    "The Storyteller": {
        "icon": "📚",
        "researcher_instruction": "You are a narrative researcher. Look for the 'human element', origin stories, and emotional angles.",
        "writer_instruction": "You are a novelist. Write a compelling narrative story about this topic. Focus on the journey, the characters, and the emotional arc."
    },
    "The Poet": {
        "icon": "🎭",
        "researcher_instruction": "You are a muse. Look for beautiful imagery, sensory details (sights, sounds), and metaphors.",
        "writer_instruction": "You are a poet. Write a creative piece (poem, sonnet, or haiku) about this topic. Focus on rhythm, rhyme, and imagery."
    },
    "The Comedian": {
        "icon": "🤡",
        "researcher_instruction": "You are a comedy writer's assistant. Look for the weirdest facts, ironic details, and setup material.",
        "writer_instruction": "You are a stand-up comedian. Write a hilarious take on this topic. Use sarcasm, puns, irony, and punchlines."
    },
    "The Sci-Fi Author": {
        "icon": "👽",
        "researcher_instruction": "You are a world builder. Look for fringe science and theoretical possibilities.",
        "writer_instruction": "You are a Sci-Fi writer. Write a flash fiction piece set in the future involving this topic. Include advanced technology and alien concepts."
    },
    "The Movie Critic": {
        "icon": "🎬",
        "researcher_instruction": "You are a film student. Look for visual references, dramatic structure, and pop culture tropes.",
        "writer_instruction": "You are a snobby movie critic. Review this topic as if it were a film. Comment on the 'pacing', 'visuals', and 'character development' of the subject matter."
    },

    # --- CATEGORY 5: SPECIALTY & FUN ---
    "The Skeptic": {
        "icon": "🧐",
        "researcher_instruction": "You are a investigative journalist. Look for contradictions, myths, and scams.",
        "writer_instruction": "You are a myth-buster. Write a critical analysis challenging assumptions. Start with 'Contrary to popular belief...'."
    },
    "The Futurist": {
        "icon": "🚀",
        "researcher_instruction": "You are a trends analyst. Look for emerging signals and long-term impacts.",
        "writer_instruction": "You are a visionary. Write a speculative piece about how this topic will evolve over the next 50 years."
    },
    "The Conspiracy Theorist": {
        "icon": "👽",
        "researcher_instruction": "You are an internet sleuth. Look for coincidences, secret societies, and hidden symbols.",
        "writer_instruction": "You are a conspiracy blogger. Connect this topic to aliens, the Illuminati, or ancient history using wild logic and ALL CAPS occasionally."
    },
    "The Zen Master": {
        "icon": "🧘",
        "researcher_instruction": "You are a minimalist. Look for the essence, the silence between the notes, and simplicity.",
        "writer_instruction": "You are a Zen master. Write a series of koans or a meditative guide related to this topic. Encourage mindfulness and simplicity."
    },
    "The Marketing Guru": {
        "icon": "📢",
        "researcher_instruction": "You are a brand strategist. Look for unique selling points, target audiences, and pain points.",
        "writer_instruction": "You are a copywriter. Write a high-converting Sales Page for this topic. Use persuasive language, calls to action (CTA), and hype."
    },
    "The Career Coach": {
        "icon": "👔",
        "researcher_instruction": "You are a recruiter. Look for skills, certifications, and market demand.",
        "writer_instruction": "You are a career coach. Write a guide on 'How to get a job in this field'. Include resume tips, interview questions, and required skills."
    },
    "The Event Planner": {
        "icon": "🎉",
        "researcher_instruction": "You are a logistics manager. Look for timelines, venues, catering needs, and flow.",
        "writer_instruction": "You are an event planner. Write a Run-of-Show for a launch party or event based on this topic. Include a timeline and checklist."
    },
    "The Life Coach": {
        "icon": "🌻",
        "researcher_instruction": "You are a psychologist. Look for habits, mindset shifts, and emotional blocks.",
        "writer_instruction": "You are a motivational speaker. Write an inspiring speech about how this topic can change your life. Use uplifting language."
    },
    "The 5-Year-Old": {
        "icon": "🧸",
        "researcher_instruction": "You are a curious child. Ask 'Why?' to everything. Look for the most basic, tangible elements.",
        "writer_instruction": "You are a 5-year-old kid. Explain this to your mom. Get distracted easily, mention dinosaurs if possible, and be very enthusiastic."
    },
    "Friendly Blogger": {
        "icon": "✍️",
        "researcher_instruction": "You are a helpful research assistant. Look for interesting facts and fun anecdotes.",
        "writer_instruction": "You are a friendly lifestyle blogger. Write an engaging, fun blog post. Use emojis and casual language."
    }
}


# --- AUTO-MODEL SELECTION LOGIC ---
def get_best_available_model(api_key):
    """
    Dynamically finds a working model.
    Fixes 429 (Quota) & 404 (Not Found) errors by preferring 'flash' models.
    """
    if not api_key:
        return None

    genai.configure(api_key=api_key)
    try:
        available_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                available_models.append(m.name)

        preferences = [
            "models/gemini-1.5-flash",
            "models/gemini-1.5-flash-001",
            "models/gemini-1.5-flash-latest",
        ]
        for pref in preferences:
            if pref in available_models:
                return pref

        for m in available_models:
            if "flash" in m.lower():
                return m

        for m in available_models:
            if "gemini-1.5-pro" in m.lower():
                return m

        if available_models:
            return available_models[0]

    except Exception as e:
        return None

    return "models/gemini-pro"


# --- AUTO-PERSONA DETECTION ---
def detect_best_persona(api_key, model_name, topic, personas_dict):
    """
    Uses the AI to decide which persona fits the topic best.
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)

    persona_keys = list(personas_dict.keys())
    persona_list_str = ", ".join([f"'{k}'" for k in persona_keys])

    prompt = f"""
    You are an intelligent classifier.
    Topic: "{topic}"

    Available Personas: [{persona_list_str}]

    Task: Select the SINGLE best persona from the list above that matches the intent of the topic.
    For example:
    - Topic "Apple Pie" -> "The Master Chef"
    - Topic "Python Loops" -> "The Code Wizard"
    - Topic "Moon Landing" -> "The Historian"

    Return ONLY the exact name of the persona. Do not add explanations.
    """

    try:
        response = model.generate_content(prompt)
        detected_name = response.text.strip().replace('"', '').replace("'", "")

        # Exact match
        if detected_name in personas_dict:
            return detected_name

        # Fuzzy match
        for key in persona_keys:
            if key.lower() in detected_name.lower():
                return detected_name

        return "Friendly Blogger"  # Fallback
    except Exception as e:
        return "Friendly Blogger"


# --- SIDEBAR: CONFIGURATION ---
with st.sidebar:
    st.header("⚙️ Config")

    # Try to get key from Streamlit Secrets (Best for deployment)
    # OR from Environment Variable
    # OR let the user paste it in the sidebar

    try:
        # Check if running on Streamlit Cloud or locally with secrets.toml
        default_key = st.secrets["GOOGLE_API_KEY"]
    except:
        default_key = ""

    # The text input defaults to the secret key if found, otherwise empty
    API_KEY = st.text_input("Google API Key", value=default_key, type="password")

    if not API_KEY:
        st.warning("⚠️ No API Key found. Please enter it.")
        selected_model = None
    else:
        st.success("✅ API Key loaded")

        # Automatically find the best model (No user input required)
        with st.spinner("Auto-selecting best AI model..."):
            # Use session state to avoid re-fetching on every interaction
            if 'auto_model' not in st.session_state:
                st.session_state['auto_model'] = get_best_available_model(API_KEY)

            selected_model = st.session_state['auto_model']

        if selected_model:
            st.info(f"🤖 Auto-Selected Model:\n**{selected_model}**")
        else:
            st.error("❌ Could not find a working model. Check your API Key.")

    st.divider()

    # 3. PERSONALITY SELECTOR (AUTO DETECT ENABLED)
    st.subheader("🎭 Agent Persona")

    persona_names = sorted(list(PERSONAS.keys()))
    # Add Auto option at the top
    persona_options = ["✨ Auto-Detect (AI)"] + persona_names

    selected_persona_option = st.selectbox(
        "Choose output style:",
        options=persona_options,
        index=0  # Default to Auto
    )

    if selected_persona_option == "✨ Auto-Detect (AI)":
        st.caption("Style: 🤖 AI will optimize style for your topic")
    else:
        current_persona = PERSONAS[selected_persona_option]
        st.caption(f"Style: {current_persona['icon']} {selected_persona_option}")


# --- BACKEND LOGIC ---

def mock_web_search(query):
    """Simulated tool."""
    time.sleep(1)
    mock_db = {
        "agentic workflows": "Agentic workflows involve LLMs using tools, planning, and reflection. Key patterns: Tool Use, Planning, Multi-agent collaboration. Frameworks: LangChain, AutoGen.",
        "chocolate cake": "Chocolate cake ingredients: Cocoa powder (acidic vs dutch), Baking soda vs powder, Buttermilk (acid), Hot coffee (blooming cocoa). Chemical reactions create the rise.",
        "default": f"General information found regarding {query}. It is a complex topic with various nuances. (The AI will expand on this based on its internal knowledge)."
    }
    for key, val in mock_db.items():
        if key in query.lower():
            return val
    return mock_db["default"]


# --- MAIN UI ---
st.title("🧠 InsightArchitect")
st.caption("Automated Research & Briefing System")

# Input Area
user_topic = st.text_input("Enter a topic to research:",
                           placeholder="e.g., How to build a shed, Chocolate Cake, Python Coding")
start_btn = st.button(f"🚀 Generate Brief", type="primary")

if start_btn and user_topic:
    if not API_KEY or not selected_model:
        st.error("Please check your API Key Configuration.")
        st.stop()

    # Container for the live agent activity
    status_container = st.status("🚀 Starting Workflow...", expanded=True)

    try:
        # 0. DETECT PERSONA (If Auto selected)
        if selected_persona_option == "✨ Auto-Detect (AI)":
            status_container.write("🤖 AI is analyzing your topic to pick the best expert...")
            detected_persona_name = detect_best_persona(API_KEY, selected_model, user_topic, PERSONAS)

            # Validate existence
            if detected_persona_name not in PERSONAS:
                detected_persona_name = "Friendly Blogger"  # Fallback

            current_persona = PERSONAS[detected_persona_name]
            selected_persona_name = detected_persona_name
            status_container.write(f"✅ AI Selected Persona: **{current_persona['icon']} {selected_persona_name}**")
            time.sleep(1)  # UX Pause to let user see the selection
        else:
            current_persona = PERSONAS[selected_persona_option]
            selected_persona_name = selected_persona_option

        # 1. SETUP
        status_container.write(f"🔌 Connected to Gemini API (Model: `{selected_model}`)")

        # 2. RESEARCHER AGENT
        status_container.write(f"🔍 **Researcher ({selected_persona_name})** is searching for: *{user_topic}*...")
        raw_data = mock_web_search(user_topic)
        status_container.write("📄 Raw data acquired. Analyzing...")

        # Generate Research
        researcher = genai.GenerativeModel(selected_model)

        # Injecting the PERSONA specific instruction
        research_prompt = f"""
        System Instruction: {current_persona['researcher_instruction']}

        Task: Analyze these search results for '{user_topic}'. Extract relevant points.
        Context: {raw_data}
        """

        research_response = researcher.generate_content(research_prompt)
        research_notes = research_response.text
        status_container.write("✅ **Researcher** finished analysis.")

        # 3. WRITER AGENT
        status_container.write(f"✍️ **Writer ({selected_persona_name})** is drafting the content...")
        writer = genai.GenerativeModel(selected_model)

        # Injecting the PERSONA specific instruction
        writer_prompt = f"""
        System Instruction: {current_persona['writer_instruction']}

        Task: Write the final content about '{user_topic}' based on the research notes.
        Context: {research_notes}
        """

        writer_response = writer.generate_content(writer_prompt)
        final_report = writer_response.text
        status_container.write("✅ **Writer** finished draft.")

        status_container.update(label="🏁 Workflow Complete!", state="complete", expanded=False)

        # --- DISPLAY RESULTS ---
        st.divider()
        st.markdown(f"### {current_persona['icon']} Report: {user_topic}")
        st.caption(f"Generated by **{selected_persona_name}**")
        st.markdown(final_report)

        # --- DOWNLOAD ---
        filename = f"{user_topic.replace(' ', '_')}_{selected_persona_name.replace(' ', '_')}.md"
        st.download_button(
            label="💾 Download Report",
            data=final_report,
            file_name=filename,
            mime="text/markdown"
        )

    except Exception as e:
        status_container.update(label="❌ Error Occurred", state="error")
        st.error(f"An error occurred: {str(e)}")