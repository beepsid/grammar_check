# 📖 Local AI Grammar Fixer

A privacy-focused offline grammar checker that runs entirely on your computer using Ollama. No cloud calls, no data sharing - your text stays private.

## ✨ Features

- **100% Offline**: Uses local AI models via Ollama
- **Privacy First**: Your text never leaves your computer
- **Multiple Editing Modes**: From basic grammar fixes to style polishing
- **File Support**: Upload .txt, .md, or .docx files
- **Diary Mode**: Preserves informal tone and personal style
- **Chunking**: Handles long texts by processing in chunks
- **Download Results**: Export corrected text as .txt or .docx

## 🚀 Quick Start

### 1. Install Ollama

**Windows:**
- Download from [ollama.com](https://ollama.com)
- Or use winget: `winget install Ollama.Ollama`

**macOS:**
- Download from [ollama.com](https://ollama.com)
- Or use Homebrew: `brew install ollama`

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Start Ollama Service

Open a terminal and run:
```bash
ollama serve
```
Keep this terminal open while using the app.

### 3. Download AI Models

In a **new terminal**, download a model:

**For most systems (recommended):**
```bash
ollama pull llama3:8b
```

**For low-spec systems (faster, less accurate):**
```bash
ollama pull phi3:mini
```

**Alternative models:**
```bash
ollama pull qwen2:7b
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the App

```bash
streamlit run fixer.py
```

Open your browser to `http://localhost:8501`

## 💻 System Requirements

### Minimum Requirements
- **RAM**: 8GB (for phi3:mini model)
- **Storage**: 2GB free space
- **CPU**: Any modern processor

### Recommended Requirements
- **RAM**: 16GB+ (for llama3:8b model)
- **Storage**: 5GB free space
- **CPU**: Multi-core processor for faster processing

### Model Performance Guide

| Model | Size | RAM Needed | Speed | Quality |
|-------|------|------------|-------|---------|
| `phi3:mini` | ~2GB | 8GB | Fast | Good |
| `llama3:8b` | ~4.7GB | 16GB | Medium | Excellent |
| `qwen2:7b` | ~4.4GB | 16GB | Medium | Very Good |

## 🎯 How to Use

1. **Start Ollama**: Run `ollama serve` in terminal
2. **Launch App**: Run `streamlit run fixer.py`
3. **Choose Model**: Select from dropdown (use what you've downloaded)
4. **Set Editing Style**:
   - **Grammar Only**: Minimal fixes, preserve original style
   - **Light Polish**: Small improvements for flow
   - **Firm Polish**: Better clarity while keeping your tone
5. **Add Text**: Paste text or upload a file
6. **Optional Settings**:
   - Add style preferences (e.g., "keep casual", "UK spelling")
   - Enable Diary Mode for personal writing
7. **Click "Fix Grammar"**
8. **Download Results**: Save as .txt or .docx

## 🔧 Troubleshooting

### "Ollama is not running" Error
- Make sure `ollama serve` is running in a terminal
- Check if Ollama is installed: `ollama --version`
- Try restarting Ollama service

### "Model not found" Error
- Pull the model first: `ollama pull llama3:8b`
- Check available models: `ollama list`
- Make sure the model name matches exactly

### Slow Performance
- Use `phi3:mini` for faster processing
- Close other heavy applications
- Process shorter text chunks
- Consider upgrading RAM

### Connection Issues
- Check if port 11434 is blocked by firewall
- Try changing OLLAMA_URL in the code if needed
- Restart Ollama: Stop with Ctrl+C, then `ollama serve`

## 🛠️ Advanced Configuration

### Custom Ollama URL
Set environment variable:
```bash
export OLLAMA_URL="http://localhost:11434"
```

### Model Parameters
Edit the `ollama_generate` function to add custom parameters:
```python
options = {
    "temperature": 0.1,  # Lower = more consistent
    "top_p": 0.9,       # Creativity control
}
```

## 📁 Project Structure

```
grammar_check/
├── fixer.py           # Main application
├── requirements.txt   # Python dependencies
├── README.md         # This file
└── .gitignore        # Git ignore rules
```

## 🔒 Privacy & Security

- **No Internet Required**: Everything runs locally
- **No Data Collection**: Your text is never sent anywhere
- **No Logging**: Text is not saved or logged
- **Open Source**: Code is transparent and auditable

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source. Feel free to use, modify, and distribute.

## 🆘 Support

If you encounter issues:

1. Check this README first
2. Verify Ollama is running: `ollama list`
3. Try a different model
4. Check system requirements
5. Restart both Ollama and the app

## 🎉 Tips for Best Results

- **Be Specific**: Use style hints like "keep it casual" or "formal tone"
- **Diary Mode**: Enable for personal writing to preserve your voice
- **Chunk Large Texts**: The app automatically handles long documents
- **Experiment**: Try different models to find what works best for you
- **Keep Ollama Running**: Don't close the `ollama serve` terminal

---

**Happy writing! 📝✨**