# 🛒 BuyBuddy - Intelligent Shopping Agent

Say what you want to buy. BuyBuddy searches online shops and puts the cheapest matching offer first.

**Live:** https://buybuddy.rayyanoumlil.com

![BuyBuddy: a search, the offers with the cheapest first, the price with tax, then saved offers](docs/demo.gif)

| Results | Phone |
|---|---|
| <img src="docs/screenshot.png" alt="Offers ranked by price with tax, the cheapest highlighted and saved" width="640"> | <img src="docs/screenshot-phone.png" alt="The same results on a phone" width="200"> |

The shops, prices, product drawings and account in these pictures are made-up examples.

## ✨ Features

- 🔍 **Plain-language search** in English or French: a product, a budget, a condition, a country
- ✅ **Offers are checked before they are shown**: a model is told to drop straps, cases, wrong models, phone-plan prices and shops that ship from abroad. It can miss some, and unless you ask for new only, the cheapest offer may be used
- 💬 **Follow-ups**: "something cheaper", "show me others", a new colour or budget, or a question about the offers shown
- 🛍️ **Links to the shop's own page** when it can be identified, otherwise to Google
- 🏷️ **"Our pick"** next to the best price, and one-tap **new only / used only**
- ❤️ **Saved offers** in your account, kept even when their search is deleted
- 🧾 **Price with tax** for any Canadian province or territory, and a note comparing the best price with the usual one, once there are prices from three earlier days
- 🔗 **Share a search** by a read-only link, frozen as it was
- 👤 **Optional accounts**: the same searches on every device. Sign in with Google, or with email and password (no email is sent: a recovery code replaces the reset link)
- 🌍 **English and French interface**, desktop and phone

## 🧠 How it works

A LangGraph workflow with three steps:

1. **Understand** (LLM): is it a search, "cheaper", "others", or something to simply answer?
2. **Search**: Google Shopping through serper.dev, filtered to the budget
3. **Choose** (LLM): keep the offers that really are the product, and say which one it would pick and why

Sorting by price is plain code, not the model.

The follow-up buttons skip step 1. An opening question of two to eight words is searched while step 1 still runs, and the result is used when the guess was right. A search is asked in three wordings (two for "something cheaper" and "others") and merged with offers checked in the last six hours, because Google shows different ones each time.

Offers are saved with each answer, so a reload shows exactly what was shown, and a repeated opening question is answered from the last six hours.

## 🚀 Tech Stack

- **Backend**: FastAPI, LangGraph, SQLite
- **Frontend**: React + Vite
- **LLM**: Claude (API or subscription token), OpenAI, DeepSeek or Ollama
- **Hosting**: web app on Vercel, API in Docker on a VPS

## 🏃 Quick Start

### Prerequisites

- Python 3.12+
- Node.js 22+
- An API key from [SerperDev](https://serper.dev/)
- An LLM: Ollama locally, or a key for Claude, OpenAI or DeepSeek

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create and activate a virtual environment:
```bash
# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the `backend` directory:
```env
# Search API (Required)
SERPER_API_KEY=your_serper_api_key

# LLM Provider (choose one)
LLM_PROVIDER=ollama  # Options: ollama, deepseek, openai, anthropic, claude

# Ollama (if LLM_PROVIDER=ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

# DeepSeek (if LLM_PROVIDER=deepseek)
DEEPSEEK_API_KEY=your_deepseek_api_key

# Anthropic (if LLM_PROVIDER=anthropic)
ANTHROPIC_API_KEY=your_anthropic_api_key
ANTHROPIC_MODEL=claude-opus-5-6

# OpenAI (if LLM_PROVIDER=openai)
OPENAI_API_KEY=your_openai_api_key

# Claude subscription, for private use (if LLM_PROVIDER=claude)
CLAUDE_CODE_OAUTH_TOKEN=your_token

# Sign in with Google (optional, set both)
# GOOGLE_CLIENT_ID=
# GOOGLE_CLIENT_SECRET=
# PUBLIC_URL=https://your-domain

# Limits (optional)
DAILY_REQUEST_LIMIT=200
VISITOR_MINUTE_LIMIT=10
```

5. Start the backend server:
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Main Endpoints

- `POST /api/v1/chat` - Ask for a product, or follow up with the returned `session_id`
- `GET /api/v1/go/{session}/{turn}/{offer}` - Redirect to the shop
- `GET /api/v1/history?ids=` - Titles of the given sessions; `GET`, `PATCH` and `DELETE /api/v1/history/{session}` for one
- `POST /api/v1/history/{session}/share` - A read-only link; `GET /api/v1/shared/{id}` reads it
- `/api/v1/account` - Who is signed in; `POST` to create, and `/sign-in`, `/sign-out`, `/recover`, `/password`, `/delete`
- `GET /api/v1/saved` - Saved offers; `POST` on an offer's shop link plus `/save` keeps it, `DELETE /api/v1/saved/{id}` removes it
- `GET /api/v1/account/google` - Sign in with Google, offered when `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set (redirect address: `PUBLIC_URL` + `/api/v1/account/google/callback`)
- `GET /api/v1/health` - Health check

## 🧪 Testing

```bash
cd backend && python -m unittest discover -s tests -t .
cd frontend && npm test
```

## 🏗️ Architecture

```
backend/
├── app/
│   ├── agents/          # understand.py and choose.py, the two LLM steps
│   ├── workflows/       # shopping.py, the LangGraph workflow
│   ├── infrastructure/  # Shop search, saved conversations, LLM providers
│   ├── api/             # FastAPI routes
│   ├── core/            # Settings, database, quotas
│   └── models/          # Data models
└── main.py

frontend/src/
├── components/          # React components
├── hooks/               # Conversation, history and routing
└── lib/                 # Texts in both languages, API calls, price formatting
```

## 🔧 Configuration

**Switching LLM Providers**: Simply change the `LLM_PROVIDER` value in your `.env` file. No code changes required!

Supported providers:
- **Claude**: `anthropic` with an API key, or `claude` with a subscription token for private use
- **Ollama**: a model running on your machine
- **DeepSeek** and **OpenAI**: with an API key

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or support, please open an issue on GitHub.

