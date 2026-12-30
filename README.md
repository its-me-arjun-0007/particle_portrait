# ✨ Glowing Particle Portrait Experience

A romantic, cinematic web application that transforms a simple photograph into a stunning animated particle portrait. Thousands of glowing particles swirl organically before assembling into a high-definition reconstruction of your uploaded photo, finished with a personalized glowing message.

## 🌟 Key Features
- **Cinematic Animation**: Dark-screen emergence → Swirling organic flow → High-precision assembly.
- **Premium Rendering**: Gaussian bloom, Specular highlights, and 3D depth-mapped particles.
- **Web-Based Interface**: Simple, elegant dark interface built with Streamlit.
- **Personalization**: Custom text overlays with animated fade-in.
- **Easy Sharing**: Download results as high-quality animated GIFs or MP4 videos.

## 🚀 Quick Start (Local Run)

### 1. Install Dependencies
Ensure you have Python 3.10+ installed. Navigate to the project folder and run:
```bash
pip install -r requirements.txt
```

### 2. Run the Web Application
```bash
streamlit run app.py
```
This will open the application in your default web browser (usually at `http://localhost:8501`).

## 🖥️ Command Line Rendering
If you want to generate animations directly via script:
```bash
# Generate a high-quality GIF from a photo
python standalone_render.py --image path/to/your_photo.jpg --output my_portrait.gif --particles 10000 --message "I Love You"
```

## ☁️ How to Share with a Public URL
To share the experience with a recipient via a public HTTPS link (like `https://particle-portrait.streamlit.app`):

1. **Upload to GitHub**: Create a new private or public repository and upload these files.
2. **Deploy to Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io/).
   - Connect your GitHub account.
   - Select your repository and `app.py` as the main file.
   - Click **Deploy**.
3. **Share the Link**: Once deployed, you'll receive a custom URL that anyone can visit to use the experience in their browser on mobile or desktop—no Python installation required for them!

## 📂 Project Structure
- `app.py`: Main Streamlit web application.
- `particle_engine.py`: High-performance particle physics & rendering engine.
- `standalone_render.py`: CLI tool for rendering animations.
- `requirements.txt`: Python dependencies.
