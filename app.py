import streamlit as st
import requests
import time
from datetime import datetime
import os
from dotenv import load_dotenv

# ============================================================================
# CONFIGURATION
# ============================================================================
load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Campaign Generator",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Campaign Generator - AI-Powered Content & Image Creator"}
)

# ============================================================================
# CUSTOM CSS - Animations & Styling
# ============================================================================
st.markdown("""
<style>
    /* Root Colors & Variables */
    :root {
        --primary: #FF6B6B;
        --primary-dark: #FF5252;
        --primary-light: #FF8E8E;
        --accent: #4ECDC4;
        --accent-dark: #45B8AF;
        --success: #95E1D3;
        --warning: #FFE66D;
        --error: #FF6B6B;
        --dark-bg: #0F1419;
        --light-bg: #F8FAFC;
        --card-bg: #FFFFFF;
        --text-primary: #1A202C;
        --text-secondary: #718096;
        --border: #E2E8F0;
    }
    
    /* Global Styles */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    html, body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-attachment: fixed;
    }
    
    /* Main Container */
    .main {
        background: transparent !important;
    }
    
    .stMainBlockContainer {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        padding: 2rem !important;
    }
    
    /* Header Section */
    .header-section {
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 2rem;
        animation: slideDown 0.8s ease-out;
    }
    
    .header-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        text-shadow: 0 10px 30px rgba(255, 107, 107, 0.2);
    }
    
    .header-subtitle {
        font-size: 1.2rem;
        color: #FFFFFF;
        font-weight: 300;
        letter-spacing: 0.5px;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    /* Form Card */
    .form-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 2.5rem;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
        margin-bottom: 2rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: scaleIn 0.6s ease-out 0.2s both;
    }
    
    .form-label {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.75rem;
        display: block;
        letter-spacing: 0.3px;
    }
    
    .form-hint {
        font-size: 0.9rem;
        color: var(--text-secondary);
        margin-top: 0.5rem;
        font-style: italic;
    }
    
    /* Textarea Styling */
    textarea {
        border-radius: 12px !important;
        border: 2px solid var(--border) !important;
        padding: 1rem !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        font-family: 'Segoe UI', sans-serif !important;
    }
    
    textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px rgba(255, 107, 107, 0.1) !important;
    }
    
    /* Button Styling */
    .stButton button {
        background: linear-gradient(135deg, var(--primary), var(--primary-dark)) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 1rem 2.5rem !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 10px 30px rgba(255, 107, 107, 0.3) !important;
        text-transform: uppercase !important;
        width: 100% !important;
    }
    
    .stButton button:hover:not(:disabled) {
        transform: translateY(-3px) !important;
        box-shadow: 0 15px 40px rgba(255, 107, 107, 0.4) !important;
    }
    
    .stButton button:active:not(:disabled) {
        transform: translateY(-1px) !important;
    }
    
    .stButton button:disabled {
        opacity: 0.6 !important;
        cursor: not-allowed !important;
    }
    
    /* Asset Cards */
    .asset-card {
        background: rgba(255, 255, 255, 0.98);
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.1);
        margin-bottom: 1.5rem;
        border-left: 5px solid var(--primary);
        backdrop-filter: blur(10px);
        animation: fadeInUp 0.6s ease-out;
        transition: all 0.3s ease;
    }
    
    .asset-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    }
    
    .asset-card-image {
        border-left-color: var(--accent) !important;
    }
    
    .asset-card-blog {
        border-left-color: var(--primary) !important;
    }
    
    .asset-card-tweets {
        border-left-color: var(--warning) !important;
    }
    
    .asset-card-seo {
        border-left-color: var(--success) !important;
    }
    
    .asset-card-title {
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--text-primary);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .asset-icon {
        font-size: 1.8rem;
    }
    
    /* Status Indicator */
    .status-badge {
        display: inline-block;
        padding: 0.5rem 1.2rem;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .status-idle {
        background: rgba(113, 128, 150, 0.2);
        color: #4A5568;
    }
    
    .status-loading {
        background: rgba(255, 230, 109, 0.2);
        color: #D97706;
        animation: pulse 1.5s ease-in-out infinite;
    }
    
    .status-done {
        background: rgba(149, 225, 211, 0.2);
        color: #0F766E;
    }
    
    .status-error {
        background: rgba(255, 107, 107, 0.2);
        color: #991B1B;
    }
    
    /* Image Placeholder */
    .image-placeholder {
        background: linear-gradient(135deg, #E0E7FF 0%, #F3E8FF 100%);
        border-radius: 12px;
        padding: 3rem 2rem;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .placeholder-text {
        color: #6B7280;
        font-size: 1rem;
        font-weight: 500;
    }
    
    .placeholder-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    /* SEO Tags */
    .seo-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-top: 1rem;
    }
    
    .seo-pill {
        background: linear-gradient(135deg, var(--accent), var(--accent-dark));
        color: white;
        padding: 0.6rem 1.2rem;
        border-radius: 50px;
        font-size: 0.9rem;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(78, 205, 196, 0.25);
        animation: popIn 0.4s ease-out;
    }
    
    /* Sidebar */
    .sidebar-header {
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--primary);
        margin-bottom: 0.5rem;
    }
    
    .sidebar-desc {
        color: var(--text-secondary);
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 1.5rem;
    }
    
    .status-indicator {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 1rem;
        background: rgba(255, 107, 107, 0.1);
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    
    .status-dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: var(--primary);
        animation: blink 1.5s ease-in-out infinite;
    }
    
    .reset-button {
        background: linear-gradient(135deg, var(--text-secondary), #4A5568) !important;
    }
    
    .reset-button:hover {
        background: linear-gradient(135deg, #2D3748, var(--text-secondary)) !important;
    }
    
    /* Animations */
    @keyframes slideDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes popIn {
        from {
            opacity: 0;
            transform: scale(0.8);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.7;
        }
    }
    
    @keyframes blink {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.3;
        }
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Spinner */
    .spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(255, 107, 107, 0.3);
        border-radius: 50%;
        border-top-color: var(--primary);
        animation: spin 1s ease-in-out infinite;
    }
    
    /* Error Message */
    .error-message {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.1), rgba(255, 107, 107, 0.05));
        border: 2px solid var(--error);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        color: #991B1B;
    }
    
    .error-icon {
        font-size: 1.5rem;
        margin-right: 0.75rem;
    }
    
    /* Loading State */
    .loading-container {
        text-align: center;
        padding: 2rem;
    }
    
    .loading-text {
        font-size: 1.1rem;
        color: white;
        font-weight: 500;
        margin-top: 1rem;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
    }
    
    /* Results Section */
    .results-header {
        font-size: 1.8rem;
        font-weight: 800;
        color: white;
        margin: 2rem 0 1.5rem 0;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
def init_session_state():
    """Initialize all session state variables"""
    if "brief" not in st.session_state:
        st.session_state.brief = ""
    if "task_id" not in st.session_state:
        st.session_state.task_id = None
    if "status" not in st.session_state:
        st.session_state.status = "idle"  # idle, loading, done, error
    if "result" not in st.session_state:
        st.session_state.result = None
    if "error_message" not in st.session_state:
        st.session_state.error_message = None
    if "use_mock" not in st.session_state:
        st.session_state.use_mock = True  # Start with mock data
    if "start_time" not in st.session_state:
        st.session_state.start_time = None

init_session_state()

# ============================================================================
# MOCK DATA FOR DEVELOPMENT
# ============================================================================
MOCK_RESULT = {
    "blog_post": """# Eco-Friendly Sneakers: The Future of Sustainable Fashion

In an era where environmental consciousness is no longer optional, the footwear industry is undergoing a remarkable transformation. Eco-friendly sneakers represent more than just a trend—they embody a commitment to preserving our planet while maintaining style and performance.

## Why Eco-Friendly Matters

Traditional sneaker production generates enormous amounts of waste and carbon emissions. From leather tanning to synthetic rubber manufacturing, the environmental cost is substantial. Eco-friendly alternatives dramatically reduce this impact through innovative materials and ethical manufacturing practices.

## Innovation in Materials

Modern sustainable sneakers utilize:
- Recycled plastics and ocean waste
- Plant-based leather alternatives
- Organic cotton and hemp
- Biodegradable rubber compounds

These materials perform just as well as conventional options, proving that sustainability doesn't require compromise.

## The Impact on Fashion

Eco-friendly sneakers have influenced mainstream fashion, pushing major brands to adopt sustainable practices. This shift demonstrates consumer power—when people vote with their wallets, industries listen and evolve.

## Making the Switch

Choosing eco-friendly sneakers is easier than ever. With countless brands now offering sustainable options at various price points, there's something for everyone. Each purchase supports the transition toward a more sustainable future.""",
    "tweets": [
        "🌍 Did you know? Traditional sneaker production creates massive waste. Eco-friendly alternatives use recycled materials & reduce carbon emissions. Time to step into sustainability! 👟💚 #SustainableFashion #EcoFriendly",
        "The sneaker revolution is here! 🚀 From ocean plastic to plant-based leather, sustainable shoes prove you don't need to compromise style for conscience. Make your next step count 👟✨ #GreenFashion",
        "🌱 Every eco-friendly sneaker purchase supports brands leading the fashion revolution. Comfortable, stylish, AND good for the planet? That's a win-win! 💚👟 #SustainableStyle"
    ],
    "seo_tags": ["eco-friendly sneakers", "sustainable fashion", "green footwear", "recycled materials", "ethical clothing"],
    "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80"
}

# ============================================================================
# API FUNCTIONS
# ============================================================================
def post_generate(brief):
    """Send brief to backend and get task_id"""
    try:
        response = requests.post(
            f"{API_URL}/generate",
            json={"brief": brief},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        return data.get("task_id"), None
    except requests.exceptions.ConnectionError:
        return None, "Could not connect to the server"
    except Exception as e:
        return None, f"Error: {str(e)}"

def get_status(task_id):
    """Poll backend for task status"""
    try:
        response = requests.get(
            f"{API_URL}/status/{task_id}",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        return data.get("status"), data.get("result"), None
    except requests.exceptions.ConnectionError:
        return None, None, "Could not connect to the server"
    except Exception as e:
        return None, None, f"Error: {str(e)}"

# ============================================================================
# UI COMPONENTS
# ============================================================================
def render_header():
    """Render animated header"""
    st.markdown("""
    <div class="header-section">
        <div class="header-title">✨ Campaign Generator</div>
        <div class="header-subtitle">AI-Powered Content & Image Creation</div>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render sidebar with status and controls"""
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">📊 Campaign Generator</div>
        <div class="sidebar-desc">
        Create stunning marketing campaigns with AI-generated content, images, tweets, and SEO tags in seconds.
        </div>
        """, unsafe_allow_html=True)
        
        # Status Indicator
        status_colors = {
            "idle": "#6B7280",
            "loading": "#F59E0B",
            "done": "#10B981",
            "error": "#EF4444"
        }
        
        status_texts = {
            "idle": "Ready to generate",
            "loading": "Generating campaign...",
            "done": "Campaign complete!",
            "error": "Generation failed"
        }
        
        st.markdown(f"""
        <div class="status-indicator">
            <span class="status-dot" style="background-color: {status_colors.get(st.session_state.status, '#6B7280')}"></span>
            <span>{status_texts.get(st.session_state.status, 'Unknown')}</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Mock vs Real Toggle
        st.markdown("**🔄 Data Source**")
        if st.checkbox("Use Mock Data (Dev Mode)", value=st.session_state.use_mock):
            st.session_state.use_mock = True
        else:
            st.session_state.use_mock = False
        
        st.info("🔌 Mock mode: UI renders with sample data instantly. Great for design & testing!")
        
        st.divider()
        
        # Reset Button
        if st.button("🔄 Start Over", key="reset_btn", use_container_width=True):
            st.session_state.brief = ""
            st.session_state.task_id = None
            st.session_state.status = "idle"
            st.session_state.result = None
            st.session_state.error_message = None
            st.rerun()

def render_input_form():
    """Render input form"""
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    
    st.markdown('<label class="form-label">✍️ Describe Your Campaign</label>', unsafe_allow_html=True)
    brief = st.text_area(
        "Enter campaign brief",
        value=st.session_state.brief,
        placeholder="E.g., 'Create a marketing campaign for eco-friendly sneakers targeting Gen Z environmentally conscious consumers'",
        height=150,
        label_visibility="collapsed"
    )
    st.session_state.brief = brief
    
    st.markdown('<div class="form-hint">💡 Tips: Be specific about your product, target audience, and tone. The more details, the better the results!</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Generate Button
    col1, col2 = st.columns([3, 1])
    with col1:
        btn_disabled = len(brief.strip()) == 0 or st.session_state.status == "loading"
        if st.button(
            "🚀 Generate Campaign",
            disabled=btn_disabled,
            use_container_width=True,
            key="generate_btn"
        ):
            if st.session_state.use_mock:
                # Mock mode - instant results
                st.session_state.status = "done"
                st.session_state.result = MOCK_RESULT
                st.session_state.task_id = "mock-12345"
                st.session_state.error_message = None
            else:
                # Real API mode
                task_id, error = post_generate(brief)
                if error:
                    st.session_state.status = "error"
                    st.session_state.error_message = error
                else:
                    st.session_state.task_id = task_id
                    st.session_state.status = "loading"
                    st.session_state.start_time = datetime.now()
            
            st.rerun()

def render_loading_state():
    """Render loading spinner"""
    st.markdown("""
    <div class="loading-container">
        <div style="font-size: 3rem; animation: spin 2s linear infinite;">⚙️</div>
        <div class="loading-text">Generating your amazing campaign...</div>
        <div class="loading-text" style="font-size: 0.9rem; margin-top: 0.5rem; opacity: 0.9;">This usually takes 10-15 seconds</div>
    </div>
    """, unsafe_allow_html=True)

def render_error_state():
    """Render error message"""
    error_msg = st.session_state.error_message or "Something went wrong. Please try again."
    
    st.markdown(f"""
    <div class="error-message">
        <span class="error-icon">⚠️</span>
        <strong>Generation Failed</strong><br>
        {error_msg}
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Try Again", use_container_width=True):
            st.session_state.status = "idle"
            st.session_state.error_message = None
            st.rerun()
    with col2:
        if st.button("🏠 Reset", use_container_width=True):
            st.session_state.brief = ""
            st.session_state.task_id = None
            st.session_state.status = "idle"
            st.session_state.result = None
            st.session_state.error_message = None
            st.rerun()

def render_image_card(image_url):
    """Render image card"""
    st.markdown('<div class="asset-card asset-card-image">', unsafe_allow_html=True)
    st.markdown('<div class="asset-card-title"><span class="asset-icon">🖼️</span> Generated Image</div>', unsafe_allow_html=True)
    
    if image_url:
        st.image(image_url, use_column_width=True)
    else:
        st.markdown("""
        <div class="image-placeholder">
            <div class="placeholder-icon">🎨</div>
            <div class="placeholder-text">Image generation failed — try regenerating with a different brief</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_blog_card(blog_post):
    """Render blog post card"""
    st.markdown('<div class="asset-card asset-card-blog">', unsafe_allow_html=True)
    st.markdown('<div class="asset-card-title"><span class="asset-icon">📝</span> Blog Post</div>', unsafe_allow_html=True)
    
    st.text_area(
        "Edit blog post",
        value=blog_post,
        height=300,
        label_visibility="collapsed",
        key="blog_edit"
    )
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_tweets_card(tweets):
    """Render tweets card"""
    st.markdown('<div class="asset-card asset-card-tweets">', unsafe_allow_html=True)
    st.markdown('<div class="asset-card-title"><span class="asset-icon">𝕏</span> Social Media Posts</div>', unsafe_allow_html=True)
    
    for i, tweet in enumerate(tweets[:3], 1):
        st.text_area(
            f"Tweet {i}",
            value=tweet,
            height=80,
            label_visibility="collapsed",
            key=f"tweet_{i}"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_seo_card(seo_tags):
    """Render SEO tags card"""
    st.markdown('<div class="asset-card asset-card-seo">', unsafe_allow_html=True)
    st.markdown('<div class="asset-card-title"><span class="asset-icon">🏷️</span> SEO Tags</div>', unsafe_allow_html=True)
    
    tags_html = ""
    for tag in seo_tags[:5]:
        tags_html += f'<span class="seo-pill">{tag}</span>'
    
    st.markdown(f'<div class="seo-pills">{tags_html}</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_results():
    """Render all result cards"""
    st.markdown('<div class="results-header">📦 Your Campaign Assets</div>', unsafe_allow_html=True)
    
    if st.session_state.result:
        # Image card
        image_url = st.session_state.result.get("image_url")
        render_image_card(image_url)
        
        # Blog post card
        blog_post = st.session_state.result.get("blog_post", "")
        render_blog_card(blog_post)
        
        # Tweets card
        tweets = st.session_state.result.get("tweets", [])
        render_tweets_card(tweets)
        
        # SEO tags card
        seo_tags = st.session_state.result.get("seo_tags", [])
        render_seo_card(seo_tags)

# ============================================================================
# POLLING LOGIC
# ============================================================================
def poll_status():
    """Poll for task status if in loading state"""
    if st.session_state.status == "loading" and st.session_state.task_id:
        status, result, error = get_status(st.session_state.task_id)
        
        if error:
            st.session_state.status = "error"
            st.session_state.error_message = error
        elif status == "done":
            st.session_state.status = "done"
            st.session_state.result = result
        elif status == "error":
            st.session_state.status = "error"
            st.session_state.error_message = "Generation failed — try a different brief"
        
        # Schedule next poll
        time.sleep(3)
        st.rerun()

# ============================================================================
# MAIN LAYOUT
# ============================================================================
def main():
    render_header()
    render_sidebar()
    
    if st.session_state.status == "idle":
        render_input_form()
    
    elif st.session_state.status == "loading":
        render_input_form()
        render_loading_state()
        poll_status()
    
    elif st.session_state.status == "error":
        render_input_form()
        render_error_state()
    
    elif st.session_state.status == "done":
        render_input_form()
        render_results()

if __name__ == "__main__":
    main()
