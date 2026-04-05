import logging
import asyncio
import os
import json
import re
from telegram import Update, BotCommand
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup 
import scraper_async 
import outreach # NEW: HR Outreach tools

# SETTINGS
TOKEN = "8744511988:AAFtNy5XB5sQblDdQ_Y_b--ZFWe6ZXPs4VY"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# SECURITY SETTINGS
ADMIN_PASSWORD = "UMAR786" # Change this!
authorized_users = set() # Store chat IDs

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in authorized_users:
        await update.message.reply_text("🔒 *Access Locked!* \n\nThis is a private AI Job Agent. Please provide the secret key to unlock commands.\n\nType: `/login YOUR_PASSWORD`", parse_mode='Markdown')
    else:
        await update.message.reply_text("🚀 *Live AI Job Hunter is ONLINE!*\n\nYou're already logged in. Type `/search` to find real jobs.")

async def login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if len(context.args) > 0 and context.args[0] == ADMIN_PASSWORD:
        authorized_users.add(chat_id)
        await update.message.reply_text("✅ *ACCESS GRANTED!* \n\nYou can now use /search, /find_hr, and /get_cv. Happy hunting, Umar!")
    else:
        await update.message.reply_text("❌ *Incorrect Password!* Access denied.")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in authorized_users:
        await update.message.reply_text("🔒 *Unauthorized!* Please /login first.")
        return
    await update.message.reply_text("🔍 *Performing Deep Pass (Naukri + Indeed + LinkedIn + YC) across Gulf & India...*\n\nThis might take a minute...")
    # ... rest of search logic ...
    try:
        jobs = await scraper_async.scrape_live_jobs()
        if not jobs:
            await update.message.reply_text("😔 *No new live jobs; try again in few hours.*")
            return
        
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        # Show more jobs (Up to 15)
        for job in jobs[:15]:
            company_name = job.get('company', job['site'])
            hr_link = outreach.get_hr_search_link(company_name)
            senior_link = outreach.get_senior_search_link(company_name)
            
            # Button that pre-fills the command
            keyboard = [[InlineKeyboardButton("🎯 Tailor My CV", switch_inline_query_current_chat=f"/tailor {job['title']}")]]
            reply_markup = InlineKeyboardMarkup(keyboard)

            msg = (
                f"🚨 *LIVE JOB FOUND!*\n\n"
                f"🏢 *Role:* {job['title']}\n"
                f"🏢 *Company:* {company_name}\n"
                f"🌐 *Site:* {job['site']}\n"
                f"🔗 [Apply Here]({job['url']})\n\n"
                f"👩‍💼 *Outreach:* \n"
                f"• [🔍 Find HR Managers]({hr_link})\n"
                f"• [🛠️ Find Senior Engineers]({senior_link})\n\n"
                f"💡 *Taps 'Tailor' button below to auto-fill command!*"
            )
            await update.message.reply_text(msg, parse_mode='Markdown', disable_web_page_preview=True, reply_markup=reply_markup)
    except Exception as e:
        await update.message.reply_text(f"❌ *Scraper Error:* {str(e)}")

async def find_hr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in authorized_users:
        await update.message.reply_text("🔒 *Unauthorized!* Please /login first.")
        return
    if not context.args:
        await update.message.reply_text("❌ Please provide a company name or LinkedIn URL.")
        return
    # ... logic ...
    company_input = " ".join(context.args)
    if "linkedin.com/company/" in company_input:
        company_name = company_input.split("/company/")[1].split("/")[0].replace("-", " ").title()
    else:
        company_name = company_input
    hr_link = outreach.get_hr_search_link(company_name)
    senior_link = outreach.get_senior_search_link(company_name)
    msg = (f"🔍 *Direct LinkedIn Search for:* {company_name}\n\n• [👩‍💼 HR/Recruiters]({hr_link})\n• [👨‍💻 Senior Devs]({senior_link})")
    await update.message.reply_text(msg, parse_mode='Markdown', disable_web_page_preview=True)

async def tailor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in authorized_users:
        await update.message.reply_text("🔒 Please /login first.")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Please provide a job title. Example: `/tailor Java Developer`")
        return
    
    job_title = " ".join(context.args)
    cv_path = r"c:/Users/minha/OneDrive/Desktop/job-hunting/styled_cv/index.html"
    pdf_path = r"c:/Users/minha/OneDrive/Desktop/job-hunting/styled_cv/Umar_Tailored_CV.pdf"
    
    await update.message.reply_text(f"🎯 *Tailoring CV for:* {job_title}...")
    
    try:
        # 1. Update HTML with BeautifulSoup
        with open(cv_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'html.parser')
        
        summary_el = soup.find('p', id='objective-text') or soup.find('p', class_='objective-text')
        if summary_el:
            new_text = f"Highly motivated Software Engineer specializing in {job_title}. I bring strong expertise in Java, Spring Boot, and React to build high-performance, scalable web solutions. Eager to contribute to the technical excellence at your organization."
            summary_el.string = new_text
            
            with open(cv_path, 'w', encoding='utf-8') as f:
                f.write(str(soup))
        
        # 2. Generate PDF
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.goto(f'file:///{cv_path}')
            await page.wait_for_load_state('networkidle')
            await page.pdf(path=pdf_path, format="A4", print_background=True)
            await browser.close()
            
        # 3. Send to user
        with open(pdf_path, 'rb') as f:
            await context.bot.send_document(
                chat_id=chat_id, 
                document=f, 
                filename=f"Umar_CV_{job_title.replace(' ', '_')}.pdf",
                caption=f"✅ Finished! Here is your tailored CV for {job_title}."
            )
    except Exception as e:
        await update.message.reply_text(f"❌ *Tailoring Failed:* {str(e)}")

async def get_cv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in authorized_users:
        await update.message.reply_text("🔒 Please /login first.")
        return
    
    pdf_path = r"c:/Users/minha/OneDrive/Desktop/job-hunting/styled_cv/Umar_CV.pdf"
    await update.message.reply_text("📄 *Sending Master CV...*")
    try:
        if os.path.exists(pdf_path):
            with open(pdf_path, 'rb') as f:
                await context.bot.send_document(chat_id=chat_id, document=f, filename="Umar_CV.pdf")
        else:
            await update.message.reply_text("❌ Master PDF not found. Run `/tailor` once to generate it.")
    except Exception as e:
        await update.message.reply_text(f"❌ *Fail:* {str(e)}")

async def post_init(application):
    await application.bot.set_my_commands([
        BotCommand("start", "🚀 Start"),
        BotCommand("login", "🔑 Unlock Bot"),
        BotCommand("search", "🔍 Find Jobs"),
        BotCommand("tailor", "🎯 Tailor CV for Job"),
        BotCommand("find_hr", "👩‍💼 Find HR"),
        BotCommand("get_cv", "📄 Download CV"),
    ])

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('login', login))
    application.add_handler(CommandHandler('search', search))
    application.add_handler(CommandHandler('tailor', tailor))
    application.add_handler(CommandHandler('find_hr', find_hr))
    application.add_handler(CommandHandler('get_cv', get_cv))
    print("Locked AI Bot is starting...")
    application.run_polling()
