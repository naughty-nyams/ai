import streamlit as st
import os
from groq import Groq
from gtts import gTTS
import tempfile
import matplotlib.pyplot as plt
import numpy as np
import io

# Set page configuration
st.set_page_config(page_title="AI Learning Platform", page_icon="🎓", layout="wide")

# Initialize Groq client
# In a production environment, use environment variables for keys
api_key = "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"
client = Groq(api_key=api_key)

def get_explanation(topic, style):
    """Generates an explanation using Groq based on users learning style."""
    prompt = f"""
    Explain the concept of '{topic}' to a student who prefers a '{style}' learning style.
    Keep the explanation clear, engaging, and suitable for the selected style.
    Structure the response with markdown.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful and knowledgeable AI tutor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating explanation: {e}"

def get_code_snippet(topic):
    """Generates a code snippet for the topic using Groq."""
    prompt = f"""
    Provide a simple, well-commented Python code example that demonstrates the concept of '{topic}'.
    Put the code inside a python code block.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful coding tutor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5, # Lower temperature for code
            max_tokens=512,
            top_p=1,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating code: {e}"

def generate_audio(text):
    """Converts text to audio using gTTS."""
    try:
        # Create a temporary file
        tts = gTTS(text=text, lang='en')
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
            tts.save(temp_audio.name)
            return temp_audio.name
    except Exception as e:
        st.error(f"Error generating audio: {e}")
        return None

def generate_plot_code(topic):
    """Generates Python code to create a matplotlib plot for the topic."""
    prompt = f"""
    Write a Python script using matplotlib and numpy to visualize the concept of '{topic}'.
    IMPORTANT: The code MUST define a function named 'create_plot()' that returns a matplotlib Figure object (fig).
    Do NOT use plt.show().
    Do NOT include explanatory text outside the code block.
    Only return the python code block.
    """
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", # Use a stronger model for code generation
            messages=[
                {"role": "system", "content": "You are a data visualization expert. You only output executable python code."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=1024,
            top_p=1,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return None

# --- UI Layout ---

st.title("🧠 AI Personalized Learning Platform")
st.markdown("### Master Machine Learning with Adaptive Content")


# Session State Management
if 'content' not in st.session_state:
    st.session_state.content = None

with st.sidebar:
    st.header("Customize Your Learning")
    topic = st.text_input("Enter a Topic to Learn", "Linear Regression")
    style = st.selectbox("Select Your Learning Style", 
                         ["Theoretical (In-depth explanations)", 
                          "Practical (Real-world examples)", 
                          "Visual (Focus on imagery/descriptions)", 
                          "Code-Oriented (Code-first approach)", 
                          "Socratic (Q&A style)"])
    
    if st.button("Generate Lesson"):
        with st.spinner(f"Generating personalized content for '{topic}'..."):
            try:
                # 1. Text Explanation
                explanation = get_explanation(topic, style)
                
                # 2. Code Snippet
                code_snippet = get_code_snippet(topic)
                
                # 3. Visuals (Plot)
                plot_code_raw = generate_plot_code(topic)
                
                # 4. Audio
                # Clean text for audio
                clean_text = explanation.replace('*', '').replace('#', '').replace('`', '')
                audio_file = generate_audio(clean_text[:1000])
                
                st.session_state.content = {
                    "topic": topic,
                    "style": style,
                    "explanation": explanation,
                    "code_snippet": code_snippet,
                    "plot_code_raw": plot_code_raw,
                    "audio_file": audio_file
                }
            except Exception as e:
                st.error(f"An error occurred: {e}")

if st.session_state.content:
    content = st.session_state.content
    st.success(f"Lesson Generated for: {content['topic']} ({content['style']})")

    # Display Content in Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📖 Explanation", "💻 Code", "📊 Visualization", "🎧 Audio Lesson"])

    with tab1:
        st.markdown(content['explanation'])
    
    with tab2:
        st.markdown("### Code Example")
        st.code(content['code_snippet'], language='python')
    
    with tab3:
        st.markdown("### Visual Representation")
        if content['plot_code_raw']:
            try:
                # Extract code from markdown block if present
                import re
                match = re.search(r'```python(.*?)```', content['plot_code_raw'], re.DOTALL)
                if match:
                    code_to_exec = match.group(1).strip()
                else:
                    code_to_exec = content['plot_code_raw']

                # Execute the code to get the figure
                local_scope = {}
                # Add necessary imports for the exec scope just in case
                exec("import matplotlib.pyplot as plt\nimport numpy as np", globals(), local_scope)
                exec(code_to_exec, globals(), local_scope)
                
                if 'create_plot' in local_scope:
                    fig = local_scope['create_plot']()
                    st.pyplot(fig)
                else:
                    st.warning("Could not generate a plot for this specific topic automatically.")
                    with st.expander("Show generated code"):
                        st.code(code_to_exec)
            except Exception as e:
                st.error(f"Could not render the plot visualization. Error: {e}")
                with st.expander("Show generated code"):
                     st.code(content['plot_code_raw'])
        else:
            st.info("No visualization available for this topic.")

    with tab4:
        st.markdown("### Listen to the Lesson")
        if content['audio_file']:
            st.audio(content['audio_file'])
            st.caption("Audio generated from the explanation.")
else:
    st.info("👈 Enter a topic and select your style in the sidebar to start!")

st.markdown("---")
st.markdown("Powered by **Groq** & **Streamlit**")
