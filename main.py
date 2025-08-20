from typing import Final
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import ollama
import requests
import json

# importing os module for environment variables
import os
# importing necessary functions from dotenv library
from dotenv import load_dotenv, dotenv_values

# Set up the base URL for the local Ollama API
url = "http://127.0.0.1:8000/ask"

#install package $ pip install -r requirements.txt --no-index --find-links file:///tmp/packages

ollamaClient = ollama.Client()
load_dotenv()

TOKEN: Final = os.getenv("BOT_TOKEN")
BOT_USERNAME: Final = os.getenv("BOT_USERNAME")

# Commands
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Hello! Thanks for chatting with me! I am aliencheck_official_bot!')

# # Responses
# def handle_response(text: str,user: str) -> str:

#     model = "aliencheckbot"
#     response = ollamaClient.generate(model=model,prompt=text)

#     return ""+response.response

def handle_req_response(text: str,user: str) -> str:
    payload = {
        "question":text
    }

    res = requests.post(url,json=payload,stream=True)

    if res.status_code == 200:
        json = res.json()


    return json['answer']
    # Check the response status
    # if res.status_code == 200:
    #     # print("Streaming response from Ollama:")
    #     # for line in res.iter_lines(decode_unicode=True):
    #     #     if line:  # Ignore empty lines
    #     #         try:
    #     #             # Parse each line as a JSON object
    #     #             json_data = json.loads(line)
    #     #             # Extract and print the assistant's message content
    #     #             if "answer" in json_data :
    #     #                 print(json_data["answer"], end="")
    #     #                 return ""+json_data["answer"]
    #     #         except json.JSONDecodeError:
    #     #             return ""+{line}

    #     print("req",res)
    # else:
    #     return "error: "+res.status_code+":"+res.text
        
    

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_type: str = update.message.chat.type
    print("msg type="+message_type)
    text: str = update.message.text
    username = update.message.chat.username if update.message.chat.username else update.message.from_user.username
    print(f'User ({update.message.chat.id}) in {message_type}: "{text}"')

    if message_type == 'group':
        if BOT_USERNAME in text:
            new_text: str = text.replace(BOT_USERNAME, '').strip()
            print("new text = "+new_text)
            # Show "trping..." while processing
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
            response: str = handle_req_response(new_text,username)
        else:
            return
    else:
        # Show "trping..." while processing
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        response: str = handle_req_response(text,username)
        

    print('Bot:', response)
    msgs = [response[i:i + 4096] for i in range(0, len(response), 4096)]
    username = update.message.chat.username if update.message.chat.username else update.message.from_user.username #provide default username if none is found.
    for text in msgs:
        await update.message.reply_text(text)

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    response: str = " Error 404: Perfect response not found. But I’m trying my best! 🚫🚫🚫🚫!!!!"
    msgs = [response[i:i + 4096] for i in range(0, len(response), 4096)]
    username = update.message.chat.username if update.message.chat.username else update.message.from_user.username #provide default username if none is found.
    for text in msgs:
        await update.message.reply_text(text)
    print(f'Update {update} caused error {context.error}')


if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler('start',start_command))

    # Messages
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    # Errors
    app.add_error_handler(error)

    # Polls the bot
    print('Polling...')
    app.run_polling(poll_interval=3)

