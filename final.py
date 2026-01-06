import requests
import os
import logging
import re
from telegram import Update
import numpy as np
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackContext
from sentence_transformers import SentenceTransformer

# Your telegram bot token
TELEGRAM_TOKEN = "8378558329:AAEQ3zyctQ_rEInoqfKEhkL7wD5aBYenq4E"

# Setup logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Load the embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Give the path to the file
kb_path = r"KB"

# Load and chunk all the .txt files in the folder
def load_kb(folder_path=kb_path, chunk_size=500):
    """To access files from the folders"""
    all_chunks = []
    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            path = os.path.join(folder_path, filename)
            with open(path, 'r', encoding='utf-8') as f:
                text = f.read()
            chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
            all_chunks.extend(chunks)
            logging.info(f"Loaded {filename} with {len(chunks)} chunks.")
    
    embeddings = embedder.encode(all_chunks, convert_to_numpy=True)
    logging.info(f'Total KB chunks: {len(all_chunks)}')
    return all_chunks, embeddings

kb_chunks, kb_embeddings = load_kb(kb_path)

# Budget planner function
def create_budget_plan(income, expenses, goals):
    """Create a personalized budget plan based on user input"""
    try:
        income = float(income)
        needs_percent = 50
        wants_percent = 30
        savings_percent = 20
        
        needs_amount = income * needs_percent / 100
        wants_amount = income * wants_percent / 100
        savings_amount = income * savings_percent / 100
        
        plan = f"""
📊 PERSONALIZED BUDGET PLAN 📊

Monthly Income: ₹{income:,.2f}

RECOMMENDED ALLOCATION:
• Needs (50%): ₹{needs_amount:,.2f}
  - Rent, groceries, utilities, essential expenses

• Wants (30%): ₹{wants_amount:,.2f}  
  - Entertainment, eating out, hobbies

• Savings (20%): ₹{savings_amount:,.2f}
  - Emergency fund, investments, goals

YOUR EXPENSES: {expenses}
YOUR GOALS: {goals}

TIPS:
1. Track daily expenses
2. Review budget weekly
3. Adjust as needed
4. Automate savings transfer
5. Cook meals at home to save

Would you like me to help track your actual spending vs this plan?
        """
        return plan
    except ValueError:
        return "Please provide valid numerical values for income."

# Define semantic search
def find_relevant_chunk(query):
    '''Semantic search'''
    query_embedding = embedder.encode(query, convert_to_numpy=True)
    scores = np.dot(kb_embeddings, query_embedding)
    best_idx = np.argmax(scores)
    logging.info(f'Best KB match score: {scores[best_idx]:.2f}')
    return kb_chunks[best_idx]

# Enhanced query function with budget planning
user_sessions = {}

def query_ollama(user_input, user_id):
    """Enhanced query function with budget planning capability"""
    
    # Check if user is in budget planning mode
    if user_id in user_sessions and user_sessions[user_id].get('budget_planning', False):
        return handle_budget_planning(user_input, user_id)
    
    # Check for budget planning trigger
    if any(phrase in user_input.lower() for phrase in ['budget plan', 'create budget', 'make budget', 'budget planner']):
        user_sessions[user_id] = {'budget_planning': True, 'step': 0, 'data': {}}
        return "🤑 BUDGET PLANNER ACTIVATED 🤑\n\nI'll help you create a personalized budget plan.\n\nStep 1: What is your total monthly income (pocket money, job, etc.)?"
    
    context = find_relevant_chunk(user_input)
    full_prompt = ("You are a helpful and knowledgeable Financial Assistant for college students. "
                   "Use the following context to answer the user's questions about budgeting, saving, and financial planning:\n\n"
                   f"Context:\n{context}\n\n"
                   f"Question: {user_input}\n\n"
                   "Provide practical, actionable advice suitable for students. Keep responses concise but helpful.")
    
    try:
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={"model": "mistral", "prompt": full_prompt, "stream": False}
        )
        reply = response.json().get('response', 'Sorry I could not generate a response')
        logging.info(f'Bot Reply: {reply}')
        return reply
    except Exception as e:
        logging.error(f"Ollama error: {e}")
        return "Sorry, I couldn't reach the financial assistant right now."

def handle_budget_planning(user_input, user_id):
    """Handle multi-step budget planning conversation"""
    session = user_sessions[user_id]
    step = session['step']
    
    if step == 0:  # Get income
        session['data']['income'] = user_input
        session['step'] = 1
        return "Great! Step 2: What are your main expense categories and approximate amounts? (e.g., Rent: ₹5000, Food: ₹3000, Transport: ₹1000)"
    
    elif step == 1:  # Get expenses
        session['data']['expenses'] = user_input
        session['step'] = 2
        return "Good! Step 3: What are your saving goals? (e.g., Save ₹10000 for new laptop, ₹5000 for emergency fund)"
    
    elif step == 2:  # Get goals and create plan
        session['data']['goals'] = user_input
        session['budget_planning'] = False
        
        # Extract numbers from income
        income_text = session['data']['income']
        numbers = re.findall(r'\d+', income_text)
        income = float(numbers[0]) if numbers else 10000  # Default if no number found
        
        plan = create_budget_plan(income, session['data']['expenses'], session['data']['goals'])
        return plan

# Telegram handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = """💰 Welcome to Smart Finance Bot! 💰

I can help you with:
• Budget planning & tracking
• Saving strategies  
• Expense management
• Investment basics
• Financial goal setting

Try asking:
- "How do I create a budget?"
- "Help me save money"
- "Create a budget plan for me"
- "Student saving tips"

Or type /budget to start personalized budget planning!"""
    logging.info("User started the bot.")
    await update.message.reply_text(welcome)

async def budget_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start budget planning via command"""
    user_id = update.effective_user.id
    user_sessions[user_id] = {'budget_planning': True, 'step': 0, 'data': {}}
    await update.message.reply_text("🤑 BUDGET PLANNER ACTIVATED 🤑\n\nI'll help you create a personalized budget plan.\n\nStep 1: What is your total monthly income (pocket money, job, etc.)?")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text
    user_id = update.effective_user.id
    logging.info(f"📝 Text received from user {user_id}: {user_input}")
    
    reply = query_ollama(user_input, user_id)
    await update.message.reply_text(reply)

# Main bot setup
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("budget", budget_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logging.info("✅ Smart Finance Bot with Budget Planning is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
