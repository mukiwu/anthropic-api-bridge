from fastapi import FastAPI, HTTPException, Header, Request
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Union
import requests
import json
import uvicorn
from datetime import datetime
import uuid

app = FastAPI(title="Anthropic API Compatible Endpoint")

# Pydantic model definitions (mimicking Anthropic API format)
class Message(BaseModel):
  role: str  # "user", "assistant", "system"
  content: Union[str, List[Dict[str, Any]]]

class CreateMessageRequest(BaseModel):
  model: str
  max_tokens: int
  messages: List[Message]
  temperature: Optional[float] = 1.0
  top_p: Optional[float] = None
  top_k: Optional[int] = None
  stop_sequences: Optional[List[str]] = None
  stream: Optional[bool] = False
  system: Optional[Union[str, List[Dict[str, Any]]]] = None

class Usage(BaseModel):
  input_tokens: int
  output_tokens: int

class Content(BaseModel):
  type: str = "text"
  text: str

class CreateMessageResponse(BaseModel):
  id: str
  type: str = "message"
  role: str = "assistant"
  content: List[Content]
  model: str
  stop_reason: Optional[str] = "end_turn"
  stop_sequence: Optional[str] = None
  usage: Usage

# Configure your local model endpoint
LOCAL_MODEL_CONFIG = {
  "endpoint": "http://localhost:11434/api/generate",  # Ollama example
  # "endpoint": "http://localhost:1234/v1/chat/completions",  # LM Studio example
  "model_name": "Qwen2.5-Coder:7B",  # Change to your actual model name
  "api_type": "ollama"  # "ollama", "openai", "custom"
}

# Model name mapping (optional)
MODEL_MAPPING = {
  "claude-3-sonnet-20240229": "Qwen2.5-Coder:7B",
  "claude-3-haiku-20240307": "Qwen2.5-Coder:7B",
  "Qwen2.5-Coder:7B": "Qwen2.5-Coder:7B",  # Support direct use of local model name
  "llama2": "llama2:7b"
}

class LocalModelClient:
  def __init__(self, config: dict):
    self.config = config
  
  def generate(self, messages: List[Message], model_name: str, **kwargs) -> str:
    """Call local model to generate response"""
    
    if self.config["api_type"] == "ollama":
      return self._call_ollama(messages, model_name, **kwargs)
    elif self.config["api_type"] == "openai":
      return self._call_openai_compatible(messages, model_name, **kwargs)
    else:
      return self._call_custom(messages, model_name, **kwargs)
  
  def _call_ollama(self, messages: List[Message], model_name: str, **kwargs) -> str:
    """Call Ollama API (no API key required)"""
    # Convert messages to a single prompt
    prompt = self._messages_to_prompt(messages)
    
    # Use mapped model name or default model
    actual_model = MODEL_MAPPING.get(model_name, self.config["model_name"])
    
    payload = {
      "model": actual_model,
      "prompt": prompt,
      "stream": False,
      "options": {
        "temperature": kwargs.get("temperature", 1.0),
        "top_p": kwargs.get("top_p", 0.9),
        "top_k": kwargs.get("top_k", 40),
      }
    }
    
    print(f"🔍 Request model: {model_name}")
    print(f"🎯 Actual model: {actual_model}")
    print(f"📝 Endpoint: {self.config['endpoint']}")
    print(f"💭 Prompt: {prompt[:100]}...")
    
    try:
      # Ollama does not require authentication headers
      response = requests.post(
        self.config["endpoint"],
        json=payload,
        timeout=60
      )
      
      print(f"📊 HTTP Status: {response.status_code}")
      
      response.raise_for_status()
      result = response.json()
      return result.get("response", "No response from model")
    except requests.exceptions.RequestException as e:
      print(f"❌ Request Error: {e}")
      print(f"❌ Response: {getattr(e.response, 'text', 'No response')}")
      raise HTTPException(status_code=500, detail=f"Ollama connection error: {str(e)}")
    except Exception as e:
      print(f"❌ General Error: {e}")
      raise HTTPException(status_code=500, detail=f"Local model error: {str(e)}")
  
  def _call_openai_compatible(self, messages: List[Message], **kwargs) -> str:
    """Call OpenAI-compatible API (e.g., LM Studio)"""
    # Convert messages format
    openai_messages = []
    for msg in messages:
      content = msg.content
      if isinstance(content, list):
        # Handle multimodal content, simplified to text only
        content = " ".join([item.get("text", "") for item in content if item.get("type") == "text"])
      openai_messages.append({"role": msg.role, "content": content})
    
    payload = {
      "model": self.config["model_name"],
      "messages": openai_messages,
      "temperature": kwargs.get("temperature", 1.0),
      "max_tokens": kwargs.get("max_tokens", 1000),
    }
    
    try:
      response = requests.post(
        self.config["endpoint"],
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=60
      )
      response.raise_for_status()
      return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Local model error: {str(e)}")
  
  def _call_custom(self, messages: List[Message], **kwargs) -> str:
    """Call custom API"""
    # Implement your custom model API call here
    prompt = self._messages_to_prompt(messages)
    
    payload = {
      "prompt": prompt,
      "max_tokens": kwargs.get("max_tokens", 1000),
      "temperature": kwargs.get("temperature", 1.0),
    }
    
    try:
      response = requests.post(
        self.config["endpoint"],
        json=payload,
        timeout=60
      )
      response.raise_for_status()
      # return by your API response format
      return response.json()["generated_text"]
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"Local model error: {str(e)}")
  
  def _messages_to_prompt(self, messages: List[Message]) -> str:
    """Convert messages to a single prompt"""
    prompt_parts = []
    
    for msg in messages:
      role = msg.role
      content = msg.content
      
      if isinstance(content, list):
        # Handle multimodal content
        text_content = " ".join([item.get("text", "") for item in content if item.get("type") == "text"])
        content = text_content
      
      if role == "system":
        prompt_parts.append(f"System: {content}")
      elif role == "user":
        prompt_parts.append(f"Human: {content}")
      elif role == "assistant":
        prompt_parts.append(f"Assistant: {content}")
    
    prompt_parts.append("Assistant:")  # Prompt model to start response
    return "\n\n".join(prompt_parts)

# Initialize local model client
local_model = LocalModelClient(LOCAL_MODEL_CONFIG)

@app.post("/v1/messages", response_model=CreateMessageResponse)
async def create_message(
  request: CreateMessageRequest,
  x_api_key: Optional[str] = Header(None),
  anthropic_version: Optional[str] = Header(None)
):
  """Simulate Anthropic Messages API"""
    
  # For Ollama, we can set up simple authentication or skip it entirely
  # You can set any key you want, or disable authentication completely
  VALID_KEYS = ["your-local-key", "ollama-key", "local"]
    
  if x_api_key and x_api_key not in VALID_KEYS:
    raise HTTPException(status_code=401, detail="Invalid API key")
  
  try:
    # Handle system message
    system_message = None
    messages = request.messages.copy()
    
    if request.system:
      system_message = Message(role="system", content=request.system)
      messages.insert(0, system_message)
    
    # Call local model
    response_text = local_model.generate(
      messages=messages,
      model_name=request.model,  # Pass requested model name
      max_tokens=request.max_tokens,
      temperature=request.temperature,
      top_p=request.top_p,
      top_k=request.top_k
    )
    
    # Build response (mimicking Anthropic format)
    response = CreateMessageResponse(
      id=f"msg_{uuid.uuid4().hex[:24]}",
      content=[Content(text=response_text)],
      model=request.model,
      usage=Usage(
        input_tokens=len(" ".join([str(msg.content) for msg in messages])) // 4,  # Rough estimation
        output_tokens=len(response_text) // 4
      )
    )
    
    return response
      
  except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/models")
async def list_models():
  """List available models"""
  return {
    "data": [
      {
        "id": LOCAL_MODEL_CONFIG["model_name"],
        "object": "model",
        "created": int(datetime.now().timestamp()),
        "owned_by": "local"
      }
    ],
    "object": "list"
  }

@app.get("/health")
async def health_check():
  """Health check endpoint"""
  return {"status": "healthy", "model": LOCAL_MODEL_CONFIG["model_name"]}

if __name__ == "__main__":
  PORT = 2255  # Change to your desired port
  print("🚀 Starting Anthropic API compatible endpoint...")
  print(f"📍 Endpoint: http://localhost:{PORT}/v1/messages")
  print(f"🤖 Local model: {LOCAL_MODEL_CONFIG['model_name']}")
  print("🔑 API Key: your-local-key")
  
  uvicorn.run(app, host="0.0.0.0", port=PORT)
