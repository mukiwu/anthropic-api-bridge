# Anthropic API Bridge

![Screenshot](screenshot.png)

一個基於 FastAPI 的伺服器，提供與 Anthropic Claude API 相容的端點，用於本地語言模型。這個橋接器讓你可以使用本地模型（如運行在 Ollama 或 LM Studio 上的模型）來執行原本設計給 Anthropic Claude API 的工具和應用程式。

## 功能特點

- 🔄 Anthropic API 相容性
- 🤖 支援通過 Ollama、LM Studio 或自定義端點使用本地模型
- 🎯 模型名稱映射，實現無縫整合
- 🛠️ 可配置的認證機制
- 📊 Token 使用量估算
- 🌊 支援系統訊息
- 🔌 健康檢查端點
- 📝 多模態內容支援（簡化為文字）

## 系統需求

- Python 3.12+
- 本地模型伺服器（Ollama、LM Studio 或自定義）
- pip（Python 套件管理器）

## 安裝步驟

1. 複製專案：
```bash
git clone https://github.com/mukiwu/anthropic-api-bridge.git
cd anthropic-api-bridge
```

2. 建立並啟動虛擬環境：
```bash
python -m venv venv
source venv/bin/activate  # Windows 使用：venv\Scripts\activate
```

3. 安裝依賴套件：
```bash
pip install -r requirements.txt
```

## 配置設定

編輯 `anthropic_api_server.py` 中的 `LOCAL_MODEL_CONFIG` 以符合你的設置：

```python
LOCAL_MODEL_CONFIG = {
    "endpoint": "http://localhost:11434/api/generate",  # Ollama 範例
    # "endpoint": "http://localhost:1234/v1/chat/completions",  # LM Studio 範例
    "model_name": "Qwen2.5-Coder:7B",  # 改為你實際使用的模型名稱
    "api_type": "ollama"  # "ollama", "openai", "custom"
}
```

你也可以在 `MODEL_MAPPING` 字典中配置模型名稱映射，將 Anthropic 模型名稱對應到你的本地模型。

## 使用方法

1. 啟動伺服器：
```bash
python anthropic_api_server.py
```

伺服器預設會在 2255 端口啟動。你可以在程式碼中修改端口。

2. 向端點發送 API 請求：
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
        "content": "你好，最近好嗎？"
      }
    ]
  }'
```

## API 端點

- `POST /v1/messages` - 主要的訊息生成端點
- `GET /v1/models` - 列出可用模型
- `GET /health` - 健康檢查端點

## 認證機制

伺服器支援簡單的 API 金鑰認證。可以在 `VALID_KEYS` 列表中配置有效的金鑰：

```python
VALID_KEYS = ["your-local-key", "ollama-key", "local"]
```

在請求中使用 `x-api-key` 標頭包含 API 金鑰。

## 支援的模型類型

- Ollama 模型
- OpenAI 相容模型（如 LM Studio 提供的模型）
- 自定義 API 端點

## 錯誤處理

伺服器包含全面的錯誤處理機制，涵蓋：
- 無效的 API 金鑰
- 模型連接問題
- 請求格式問題
- 回應處理錯誤

## 貢獻指南

歡迎提交貢獻！請隨時提交 Pull Request。

## 授權條款

本專案採用 MIT 授權 - 詳見 [LICENSE](LICENSE) 檔案。

## 免責聲明

本專案與 Anthropic 公司沒有任何關係。這是一個相容性轉接層，讓你可以使用本地模型來執行原本設計給 Anthropic API 的應用程式。
