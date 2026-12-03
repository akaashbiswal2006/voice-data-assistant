# 🎤 Voice Data Assistant

> **Talk to your data naturally** - A professional, accessible voice-enabled data analysis tool for everyone.

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Accessibility](https://img.shields.io/badge/Accessibility-WCAG_2.1_AA-purple.svg)](https://www.w3.org/WAI/WCAG21/quickref/)

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎤 **Voice Commands** | Speak naturally: "Show me average sales by region" |
| 🗣️ **Voice Responses** | Hear answers spoken back to you |
| 📊 **Auto Visualizations** | Bar, line, pie, scatter, histogram, box plots |
| 🧠 **Natural Language** | Understands plain English queries |
| ♿ **Accessible** | High contrast, large text, screen reader support |
| 📁 **Multi-format** | CSV, Excel, JSON support |
| 🔒 **Privacy First** | All processing local, no cloud required |

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Microphone (for voice features)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/voice-data-assistant.git
cd voice-data-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

### Voice Setup (Optional)
```bash
# Linux
sudo apt-get install portaudio19-dev
pip install pyaudio

# macOS
brew install portaudio
pip install pyaudio

# Windows
pip install pyaudio
```

## 💡 Example Commands

```
"Load sample data"              → Load built-in dataset
"Show me the data"              → View first 10 rows
"How many rows?"                → Count total records
"Average of sales"              → Calculate mean
"Total of revenue"              → Calculate sum
"Filter where sales > 1000"     → Filter rows
"Group by region"               → Group and aggregate
"Make a bar chart of products"  → Create visualization
"Show pie chart of category"    → Pie chart
"Sort by date descending"       → Sort data
"Clear"                         → Reset to original
"Export as csv"                 → Download data
"Help"                          → Show all commands
```

## 🎯 Use Cases

- **Business Users**: Quick insights without SQL/Excel skills
- **Students**: Learn data analysis naturally
- **Accessibility**: Voice-first for motor/vision impairments
- **Presentations**: Live data exploration during meetings
- **Field Work**: Hands-free data queries

## 🏗️ Architecture

```
app.py                 # Main Streamlit application
├── config/
│   └── settings.py    # Configuration
├── src/
│   ├── voice_processor.py   # Speech recognition & TTS
│   ├── nlp_engine.py        # Natural language parsing
│   ├── data_analyzer.py     # Data operations
│   ├── visualizer.py        # Plotly charts
│   └── utils.py             # Helpers
├── data/              # Data files
└── assets/            # CSS, images
```

## ♿ Accessibility Features

- **WCAG 2.1 AA** compliant color contrast
- **Screen reader** compatible (ARIA labels)
- **Keyboard navigation** support
- **High contrast mode** toggle
- **Large text** option
- **Reduced motion** support
- **Voice feedback** for all actions
- **Focus indicators** for keyboard users

## 🐳 Docker Deployment

```dockerfile
# Dockerfile included
docker build -t voice-data-assistant .
docker run -p 8501:8501 voice-data-assistant
```

## ☁️ Streamlit Cloud Deploy

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repository
4. Deploy!

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io) for the amazing framework
- [Plotly](https://plotly.com) for beautiful charts
- [SpeechRecognition](https://github.com/Uberi/speech_recognition) for voice input
- [pyttsx3](https://github.com/nateshmbhat/pyttsx3) for text-to-speech

---

**Made with ❤️ for accessible data analysis**