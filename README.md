
# 💰 Smart Finance Bot

A **Telegram-based Financial Assistant** designed to help students and young professionals with **budget planning, savings strategies, expense management, and financial goal setting**.

The bot uses **semantic search with embeddings** for a knowledge base, integrates **budget planning workflows**, and leverages **Ollama (Mistral model)** for AI-powered responses.

---

## 🚀 Features

* 📊 **Personalized Budget Planner** (50/30/20 allocation rule)
* 💡 **Saving & Money Management Tips**
* 🔍 **Semantic Search over Knowledge Base (KB)**
* 🤖 **AI-powered contextual financial advice**
* 🛠️ **Multi-step conversations for budget planning**
* 📱 **Runs directly on Telegram**

---

## ⚙️ Tech Stack

* **Python**
* **Telegram Bot API** (`python-telegram-bot`)
* **Sentence Transformers** (for semantic search)
* **NumPy**
* **Ollama + Mistral** (AI model for generating responses)
* **Logging & Error Handling**

---

## 📂 Project Structure

```
.
├── KB/                  # Knowledge base text files
├── bot.py               # Main bot implementation
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

---

## 🖥️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/smart-finance-bot.git
cd smart-finance-bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment

* Replace `TELEGRAM_TOKEN` in the code with your own bot token (from [@BotFather](https://t.me/botfather)).
* Ensure **Ollama** is running locally with the `mistral` model.

### 4. Run the bot

```bash
python bot.py
```

---

## 👥 Team Members & Roles

| Team Member   | Role & Contribution                                                                                                              |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **Devu Uday** | *Backend Developer* – Implemented semantic search, embeddings, and Ollama API integration.                                       |
| **Meenakshi** | *Project Lead & Documentation* – Coordinated development, wrote documentation, and handled deployment setup.                     |
| **Surya**     | *Bot Developer* – Built Telegram bot workflows, budget planning logic, and session management.                                   |
| **Varshini**  | *Knowledge Base & Testing* – Curated financial KB content, tested end-to-end functionality, and ensured user-friendly responses. |

---

## 📸 Demo

(You can add screenshots of your Telegram bot here after testing.)

---

## 🔮 Future Improvements

* 📈 Expense tracking with charts
* ☁️ Cloud deployment
* 🔔 Reminders for savings goals
* 💳 Expense categorization using OCR receipts

---

## 📜 License

This project is licensed under the **MIT License** – feel free to use and modify.


