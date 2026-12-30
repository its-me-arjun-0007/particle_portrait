"""
Particle Portrait - Streamlit Web Application
Transforms photos into romantic glowing animated particle portraits.
"""

import streamlit as st
import numpy as np
import cv2
from PIL import Image
import io
import time
import tempfile
import os
from particle_engine import ParticlePortraitEngine

# Set page config
st.set_page_config(
    page_title="Glowing Particle Portrait",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Dark Romantic Theme CSS
st.markdown("""
<style>
    /* Dark luxury background */
    .stApp {
        background: linear-gradient(135deg, #090a0f 0%, #121824 50%, #050608 100%);
        color: #e0e6ed;
    }

    /* Elegant Title */
    .main-title {
        font-family: 'Georgia', serif;
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, #ff9a9e 0%, #fecfef 50%, #a1c4fd 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2rem;
    }

    .sub-title {
        font-family: 'Helvetica', sans-serif;
        font-size: 1.1rem;
        color: #8a99ad;
        text-align: center;
        margin-bottom: 2rem;
        letter-spacing: 1px;
    }

    /* Card Container */
    .css-1r6594b, .stCard {
        background-color: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 1.5rem;
    }

    /* Custom Button */
    .stButton > button {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        font-weight: 600;
        border-radius: 25px;
        border: none;
        padding: 0.6rem 2rem;
        box-shadow: 0 4px 15px rgba(37, 117, 252, 0.3);
        transition: all 0.3s ease;
        width: 100%;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(37, 117, 252, 0.5);
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #566579;
        font-size: 0.85rem;
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # Header
    st.markdown('<div class="main-title">✨ Animated Particle Portrait</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Transform your precious memory into a glowing animated masterpiece</div>', unsafe_allow_html=True)

    # Sidebar controls
    st.sidebar.header("🎨 Customization")

    uploaded_file = st.sidebar.file_uploader("Choose a Portrait Photo", type=["jpg", "jpeg", "png"])

    message = st.sidebar.text_input("Personalized Message", value="Forever & Always ✨")

    st.sidebar.subheader("⚙️ Particle & Render Settings")
    num_particles = st.sidebar.slider("Number of Particles", min_value=3000, max_value=15000, value=8000, step=1000)
    total_frames = st.sidebar.slider("Animation Duration (frames)", min_value=60, max_value=240, value=120, step=20)
    fps = st.sidebar.slider("Frame Rate (FPS)", min_value=15, max_value=60, value=30, step=5)

    # Layout
    col1, col2 = st.columns([1, 1])

    if uploaded_file is not None:
        image = Image.open(uploaded_file)

        with col1:
            st.subheader("📷 Original Image")
            st.image(image, use_column_width=True)

        with col2:
            st.subheader("✨ Animated Particle Preview")

            generate_btn = st.button("🚀 Transform Photo into Particles")

            if generate_btn:
                with st.spinner("Planting glowing particles & calculating organic movement..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    # Process image
                    status_text.text("Extracting image features & color dynamics...")
                    engine = ParticlePortraitEngine(target_width=600, target_height=750, num_particles=num_particles)
                    processed_data = engine.process_image(image)
                    progress_bar.progress(30)

                    # Generate frames
                    status_text.text("Simulating particle assembly physics...")
                    frames = engine.generate_animation_frames(processed_data, total_frames=total_frames, message=message)
                    progress_bar.progress(80)

                    status_text.text("Finalizing glow & rendering high-quality output...")

                    # Save animation to temporary GIF file for smooth web playback
                    tmp_gif = tempfile.NamedTemporaryFile(delete=False, suffix='.gif')
                    pil_frames = [Image.fromarray(f) for f in frames]

                    pil_frames[0].save(
                        tmp_gif.name,
                        save_all=True,
                        append_images=pil_frames[1:],
                        duration=int(1000 / fps),
                        loop=0
                    )
                    progress_bar.progress(100)
                    status_text.empty()
                    progress_bar.empty()

                    st.success("✨ Animation Complete!")
                    st.image(tmp_gif.name, use_column_width=True)

                    # Download button for the generated GIF
                    with open(tmp_gif.name, "rb") as gif_file:
                        btn = st.download_button(
                            label="📥 Download Animated GIF",
                            data=gif_file,
                            file_name="particle_portrait.gif",
                            mime="image/gif"
                        )
    else:
        with col1:
            st.info("👆 Upload a portrait photo from the sidebar to get started.")
            # Display sample placeholder graphic
            placeholder_img = np.zeros((500, 400, 3), dtype=np.uint8)
            cv2.putText(placeholder_img, "Upload a Photo to Begin", (50, 250),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 170, 200), 2)
            st.image(placeholder_img, use_column_width=True)

        with col2:
            st.subheader("💡 Features & Effects")
            st.markdown("""
            - **Glowing Particle Assembly**: Thousands of radiant light points coalesce into your portrait.
            - **Depth Luminance**: Pixels are mapped into 3D space with specular bloom and dark contrast.
            - **Cinematic Flow**: Organic physics-based motion transitions dark canvas into crystal-clear detail.
            - **Personalized Text**: Elegant animated message reveal to complete the experience.
            - **One-Click Export**: Easily download high-quality animated GIFs to share with loved ones.
            """)

    st.markdown('<div class="footer">Created with Python, NumPy & Streamlit | Glowing Particle Portrait Experience</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
