# ViskaDraft

[![Deploy to Hugging Face](https://img.shields.io/badge/🤗%20Hugging%20Face-Spaces-blue)](https://huggingface.co/spaces/loyaltaurus/ViskaDraft)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

AI-powered tool for updating Standard Operating Procedures (SOPs) while preserving structure and security. Built for any industry - from manufacturing to healthcare to tech companies.

## Features

- **Secure Input**: Automatic PII redaction (emails, IP addresses)
- **AI Drafting**: Choose between Groq (free, fast) or DashScope (China-only)
- **Professional UI**: Theme-aware design (Dark/Light mode support)
- **Diff Visualization**: Side-by-side comparison with color-coded changes
- **Debug Panel**: Technical details for troubleshooting and improvement
- **Feedback System**: Built-in feedback collection for V1.2 improvements
- **Change Log**: AI-generated summary of modifications
- **Copy to Clipboard**: Easy export of updated content

## Setup

### Prerequisites
- Python 3.8+
- Internet connection for API calls

### Installation
1. Install dependencies: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`
3. Add your API key (see provider sections below)

### Providers

### Providers

#### Groq (Primary - Free & Fast)
- **API**: [console.groq.com](https://console.groq.com)
- **Model**: Llama 3.1 8B Instant
- **Benefits**: Generous free tier, global access, lightning-fast inference
- **Setup**: Add `GROQ_API_KEY` to your environment variables

#### DashScope (Alternative - China Only)
- **API**: [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com/)
- **Models**: Qwen series
- **Note**: Regionally restricted, use only if Groq is unavailable

## 🤝 Contributing

This is an open source project! Here's how to contribute:

1. **Fork** the repository
2. **Duplicate** on Hugging Face Spaces with your own API key
3. **Star** ⭐ the original repo to show support
4. **Share** with your network - the more users, the better the feedback for V1.2!

### Feedback System

ViskaDraft includes a built-in feedback collection system for continuous improvement:

- **Access**: Expand "Help Improve ViskaDraft" in the results section
- **Types**: General feedback, AI accuracy issues, UI problems, performance, feature requests
- **Debug Info**: Optionally include technical details to help fix issues
- **Storage**: Feedback saved locally in `feedback_log.json` for analysis

1. **Configure Provider**: Select Groq or DashScope in the sidebar
2. **Input SOP**: Paste original document in left panel
3. **Describe Changes**: Specify modifications in right panel
4. **Clean Text**: Remove PII automatically
5. **Generate**: Click "Generate Draft" for AI-powered updates
6. **Review**: Use diff view and change log to validate changes
7. **Feedback**: Help improve V1.2 by submitting feedback with debug info

## Feedback System

ViskaDraft includes a built-in feedback collection system for continuous improvement:

- **Access**: Expand "Help Improve ViskaDraft" in the results section
- **Types**: General feedback, AI accuracy issues, UI problems, performance, feature requests
- **Debug Info**: Optionally include technical details to help fix issues
- **Storage**: Feedback saved locally in `feedback_log.json` for analysis

## Deployment

### 🚀 Hugging Face Spaces (Recommended - 100% Free)

1. **Fork this repository** to your GitHub account
2. **Create a Hugging Face account** at [huggingface.co](https://huggingface.co)
3. **Create a new Space**:
   - Go to [huggingface.co/spaces](https://huggingface.co/spaces)
   - Click "New Space"
   - Select **Streamlit** as the SDK
   - Choose **Public** visibility
   - Connect your forked GitHub repository
4. **Add API Key Secret**:
   - Go to your Space → Settings → Variables and Secrets
   - Add: `GROQ_API_KEY` = `your_groq_api_key_here`
5. **Deploy**: Your app will automatically deploy and be live!

### 🐙 Duplicate for Your Company

Other developers can "Duplicate" your Hugging Face Space to create their own instances:
- They use their own API keys
- Your code gets credit and "Likes"
- Helps the project go viral in the AI community

### 💻 Local Development

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your API keys
4. Run: `streamlit run app.py`

### ☁️ Other Options

- **Streamlit Cloud**: Connect GitHub repo, add API keys to secrets
- **Docker**: Build from included Dockerfile for containerized deployment

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Powered by [Groq](https://groq.com/) and [DashScope](https://dashscope.aliyun.com/)
- Hosted on [Hugging Face Spaces](https://huggingface.co/spaces)