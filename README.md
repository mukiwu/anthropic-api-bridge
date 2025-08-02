# Anthropic API Bridge

![Screenshot](screenshot.png)

[繁體中文](README_ZH-TW.md)

A FastAPI-based server that provides an Anthropic Claude API-compatible endpoint for local language models. This bridge allows you to use local models (like those running on Ollama or LM Studio) with tools and applications designed for Anthropic's Claude API.

## Features

- 🔄 Anthropic API compatibility
- 🤖 Support for local models via Ollama, LM Studio, or custom endpoints
- 🎯 Model name mapping for seamless integration
- 🛠️ Configurable authentication
- 📊 Token usage estimation
- 🌊 Support for system messages
- 🔌 Health check endpoint
- 📝 Multimodal content support (simplified to text)

## Prerequisites

- Python 3.12+
- Local model server (Ollama, LM Studio, or custom)
- pip (Python package manager)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/mukiwu/anthropic-api-bridge.git
cd anthropic-api-bridge
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows, use: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Edit the `LOCAL_MODEL_CONFIG` in `anthropic_api_server.py` to match your setup:

```python
LOCAL_MODEL_CONFIG = {
    "endpoint": "http://localhost:11434/api/generate",  # Ollama example
    # "endpoint": "http://localhost:1234/v1/chat/completions",  # LM Studio example
    "model_name": "Qwen2.5-Coder:7B",  # Change to your actual model name
    "api_type": "ollama"  # "ollama", "openai", "custom"
}
```

You can also configure model name mapping in the `MODEL_MAPPING` dictionary to map Anthropic model names to your local models.

## Usage

1. Start the server:
```bash
python anthropic_api_server.py
```

The server will start on port 2255 by default. You can modify the port in the code if needed.

2. Make API requests to the endpoint:
```bash
curl -X POST "http://localhost:2255/v1/messages" \
  -H "x-api-key: your-local-key" \
  -H "content-type: application/json" \
  -d '{
    "model": "claude-3-sonnet-20240229",
    "max_tokens": 1000,
    "messages": [
      {
        "role": "user",
        "content": "Hello, how are you?"
      }
    ]
  }'
```

## API Endpoints

- `POST /v1/messages` - Main endpoint for message generation
- `GET /v1/models` - List available models
- `GET /health` - Health check endpoint

## Authentication

The server supports simple API key authentication. Valid keys can be configured in the `VALID_KEYS` list:

```python
VALID_KEYS = ["your-local-key", "ollama-key", "local"]
```

Include the API key in requests using the `x-api-key` header.

## Supported Model Types

- Ollama models
- OpenAI-compatible models (like those served by LM Studio)
- Custom API endpoints

## Error Handling

The server includes comprehensive error handling for:
- Invalid API keys
- Model connection issues
- Request formatting problems
- Response processing errors

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This project is not affiliated with Anthropic. It is a compatibility layer for using local models with Anthropic API-compatible applications.
