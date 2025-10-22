# 🤖 Reddit Loans Bot - Complete Guide

**Your bot is ready to deploy!** This guide will walk you through everything step-by-step.

---

## 📋 Table of Contents

1. [What This Bot Does](#what-this-bot-does)
2. [Quick Start (5 Minutes)](#quick-start-5-minutes)
3. [Detailed Setup Instructions](#detailed-setup-instructions)
4. [Bot Commands](#bot-commands)
5. [Keep Bot Running 24/7](#keep-bot-running-247)
6. [Troubleshooting](#troubleshooting)
7. [Understanding Your Bot](#understanding-your-bot)

---

## What This Bot Does

Your Reddit Loans Bot automatically manages loans in your subreddit:

✅ **Tracks loans** - Records when someone lends money  
✅ **Records payments** - Marks when loans are repaid  
✅ **Maintains history** - Keeps complete records for all users  
✅ **Calculates reputation** - Tracks completed and unpaid loans  
✅ **Responds automatically** - Monitors your subreddit 24/7  

### Your Credentials (Already Configured!)

From your Reddit app screenshot, I've already set up:
- **Client ID**: `P91x6-zOW7WmKnK4-NwUBA`
- **Client Secret**: `V4fbIV4TzlqZIr8kn9y8HFqbPiCC1A`
- **Username**: `After_Editor7034`
- **App Name**: SecuredLoans

**You only need to add 2 things:**
1. Your Reddit password
2. Your subreddit name

---

## Quick Start (5 Minutes)

### Step 1: Go to Replit

1. Open your browser and go to: **https://replit.com**
2. Sign up for a free account (or log in if you have one)
3. Click the big **"+ Create Repl"** button
4. Choose **"Python"** from the templates
5. Name it: `reddit-loans-bot`
6. Click **"Create Repl"**

### Step 2: Upload Your Bot Files

1. Look at the left side of Replit - you'll see "Files"
2. Click the **three dots (⋮)** next to "Files"
3. Select **"Upload folder"**
4. Choose the entire `reddit_loans_bot` folder from your computer
5. Wait for the upload to finish (should take 10-30 seconds)

### Step 3: Add Your Secrets

1. On the left sidebar, click the **🔒 Lock icon** (it says "Secrets")
2. You'll see a form to add secrets
3. Add these **5 secrets** exactly as shown:

**Secret 1:**
- Key: `REDDIT_CLIENT_ID`
- Value: `P91x6-zOW7WmKnK4-NwUBA`

**Secret 2:**
- Key: `REDDIT_CLIENT_SECRET`
- Value: `V4fbIV4TzlqZIr8kn9y8HFqbPiCC1A`

**Secret 3:**
- Key: `REDDIT_USERNAME`
- Value: `After_Editor7034`

**Secret 4:**
- Key: `REDDIT_PASSWORD`
- Value: **[Type your actual Reddit password here]**

**Secret 5:**
- Key: `SUBREDDIT`
- Value: **[Your subreddit name WITHOUT the r/]**

**Example for Secret 5:**
- If your subreddit is `r/testloans`, just type: `testloans`
- If your subreddit is `r/borrow`, just type: `borrow`

### Step 4: Run Your Bot!

1. Click the big green **"Run"** button at the top
2. Wait 10-20 seconds while it sets up
3. Watch the console (black screen) for these messages:

```
✅ Keep-alive server started on port 8080
Authenticating with Reddit...
Successfully authenticated as u/After_Editor7034
Bot started successfully!
Monitoring r/your_subreddit for commands...
```

**If you see these messages, you're done!** 🎉

### Step 5: Test Your Bot

1. Go to your subreddit on Reddit
2. Make any post or find an existing post
3. Write a comment: `$check`
4. Wait a few seconds
5. **The bot should reply with your loan history!**

---

## Detailed Setup Instructions

### What You Need Before Starting

- [ ] A Reddit account (the bot account: `After_Editor7034`)
- [ ] The password for that Reddit account
- [ ] A subreddit where you're a moderator
- [ ] A computer with internet access
- [ ] 10 minutes of time

### Understanding Replit

**Replit** is a website where you can run code without installing anything on your computer. It's perfect for running bots!

- **Free tier**: Your bot will run, but stops after ~1 hour of inactivity
- **Paid tier** ($7/month): Bot runs 24/7 without stopping
- **Workaround**: Use UptimeRobot (free) to keep it awake (explained later)

### File Structure

After uploading, you should see these files in Replit:

```
📁 reddit_loans_bot/
├── main.py                  ← Main bot code
├── keep_alive.py            ← Keeps bot awake
├── requirements.txt         ← Python packages needed
├── .replit                  ← Replit configuration
├── replit.nix              ← Environment setup
├── bot/
│   ├── __init__.py         ← Package file
│   ├── config.py           ← Configuration
│   ├── database.py         ← Database code
│   └── loan_tracker.py     ← Loan logic
└── GUIDE.md                ← This file!
```

**Don't worry if you don't understand these files** - they're already configured and ready to go!

### Installing Dependencies

Replit should automatically install everything needed. You'll see messages like:

```
Installing dependencies...
Collecting praw==7.7.1
Collecting python-dotenv==1.0.0
...
Successfully installed
```

If it doesn't auto-install, you can manually install:

1. Click the **"Shell"** tab at the bottom
2. Type: `pip install -r requirements.txt`
3. Press Enter
4. Wait for installation to complete

---

## Bot Commands

Once your bot is running, people in your subreddit can use these commands:

### 💰 $loan - Record a New Loan

**Who uses it:** Lenders (people giving money)

**How to use:**
```
$loan <amount> <currency> <borrower>
```

**Examples:**
```
$loan 100 USD u/borrower_name
$loan 50 EUR borrower_name
$loan 25 GBP u/someone
```

**What happens:**
1. Bot records the loan in the database
2. Bot replies with a confirmation message
3. Bot asks the borrower to confirm with `$confirm`

**You can also reply to someone's request:**
If someone posts "I need $100", you can reply to their comment with:
```
$loan 100 USD
```
The bot automatically knows who the borrower is!

---

### ✅ $paid - Mark Loan as Paid

**Who uses it:** Lenders (when they get their money back)

**How to use:**
```
$paid <borrower>
$paid <borrower> <amount>
```

**Examples:**
```
$paid u/borrower_name
$paid borrower_name 100
```

**What happens:**
1. Bot finds the active loan to that borrower
2. Bot marks it as paid
3. Bot updates both users' statistics
4. Bot replies with confirmation

---

### 📊 $check - Check Loan History

**Who uses it:** Anyone

**How to use:**
```
$check
$check <username>
```

**Examples:**
```
$check
$check u/someone
$check borrower_name
```

**What happens:**
Bot replies with a summary showing:
- Total loans as borrower
- Active loans (currently unpaid)
- Completed loans (paid back)
- Unpaid loans (defaults)
- Details of active loans

**Example response:**
```
Loan History for u/borrower_name

Total Loans as Borrower: 3
Active Loans: 1
Completed Loans: 2
Unpaid Loans: 0

Active Loans:
- 100 USD from u/lender_name on 2024-10-23
```

---

### ✓ $confirm - Confirm Loan Receipt

**Who uses it:** Borrowers (people receiving money)

**How to use:**
Reply to the bot's loan message with:
```
$confirm
```

**What happens:**
1. Bot changes loan status from "pending" to "active"
2. Bot confirms the loan is official
3. Loan now counts in both users' histories

**Important:** You must reply directly to the bot's loan confirmation message!

---

### ❌ $unpaid - Mark Loan as Unpaid

**Who uses it:** Lenders (when borrower doesn't pay back)

**How to use:**
```
$unpaid <borrower>
```

**Example:**
```
$unpaid u/borrower_name
```

**What happens:**
1. Bot marks the loan as unpaid/defaulted
2. Bot updates the borrower's reputation (adds to unpaid count)
3. This will show up when people check the borrower's history

---

## Keep Bot Running 24/7

Your bot works great, but Replit's free tier stops it after inactivity. Here are your options:

### Option 1: UptimeRobot (FREE - Recommended!)

**What it does:** Pings your bot every 5 minutes to keep it awake

**Setup (takes 3 minutes):**

1. Go to **https://uptimerobot.com**
2. Click **"Sign Up"** (it's free!)
3. Verify your email
4. Click **"Add New Monitor"**
5. Fill in the form:
   - **Monitor Type**: HTTP(s)
   - **Friendly Name**: Reddit Loans Bot
   - **URL**: Your Repl URL (see below)
   - **Monitoring Interval**: 5 minutes
6. Click **"Create Monitor"**

**How to find your Repl URL:**
1. In Replit, click the **"Run"** button
2. Look at the top right - you'll see a small window open
3. Click the **"Open in new tab"** button (↗️)
4. Copy the URL from your browser (looks like: `https://reddit-loans-bot.yourname.repl.co`)
5. Use this URL in UptimeRobot

**Done!** Your bot will now stay awake 24/7 for free! 🎉

### Option 2: Replit Always On (PAID - $7/month)

**What it does:** Keeps your bot running 24/7 automatically

**Setup:**
1. In Replit, upgrade to **Replit Hacker** plan
2. Go to your Repl settings
3. Toggle **"Always On"** to enabled
4. Done!

**Pros:** Super simple, no setup needed  
**Cons:** Costs $7/month

### Option 3: Manual (FREE but inconvenient)

**What it does:** You manually start the bot when needed

**How:**
- Just click **"Run"** in Replit whenever you need the bot
- Bot stops after ~1 hour of no activity
- You'll need to restart it manually

**Good for:** Testing or occasional use  
**Not good for:** Running a real subreddit

---

## Troubleshooting

### Problem: "Authentication failed" Error

**What you see:**
```
Authentication failed: ...
```

**Why it happens:**
- Wrong password in Secrets
- Extra spaces in password
- Reddit account locked

**How to fix:**
1. Go to Secrets (🔒 icon)
2. Delete the `REDDIT_PASSWORD` secret
3. Add it again (make sure no extra spaces!)
4. Click "Run" again

**Still not working?**
- Check if you can log into Reddit normally
- Make sure your account isn't suspended
- Try resetting your Reddit password

---

### Problem: "Subreddit not found" Error

**What you see:**
```
Subreddit not found: ...
```

**Why it happens:**
- Wrong subreddit name in Secrets
- Included "r/" in the name
- Subreddit is private

**How to fix:**
1. Go to Secrets (🔒 icon)
2. Check the `SUBREDDIT` value
3. Make sure it's just the name (no "r/")
   - ✅ Correct: `testloans`
   - ❌ Wrong: `r/testloans`
4. Make sure the subreddit exists
5. Click "Run" again

---

### Problem: Bot Not Responding to Commands

**What you see:**
- You post `$check` but bot doesn't reply
- No error messages

**Why it happens:**
- Bot isn't running
- Bot doesn't have permission to post
- Command format is wrong

**How to fix:**
1. Check if bot is running (green "Running" indicator in Replit)
2. Check console for errors
3. Make sure bot account can post in your subreddit:
   - Go to your subreddit settings
   - Add `After_Editor7034` as approved submitter
4. Try the command again with correct format

---

### Problem: "Module not found" Error

**What you see:**
```
ModuleNotFoundError: No module named 'praw'
```

**Why it happens:**
- Dependencies didn't install automatically

**How to fix:**
1. Click the **"Shell"** tab at the bottom of Replit
2. Type: `pip install -r requirements.txt`
3. Press Enter
4. Wait for installation to complete
5. Click "Run" again

---

### Problem: Bot Keeps Stopping

**What you see:**
- Bot works for a while then stops
- Have to keep clicking "Run"

**Why it happens:**
- Replit free tier sleeps after inactivity

**How to fix:**
- Use **UptimeRobot** (see "Keep Bot Running 24/7" section above)
- Or upgrade to Replit Always On

---

### Problem: Database Locked Error

**What you see:**
```
database is locked
```

**Why it happens:**
- Multiple processes trying to access database
- Corrupted database file

**How to fix:**
1. Click "Stop" in Replit
2. In the Files panel, find `loans.db`
3. Right-click it and select "Delete"
4. Click "Run" again
5. Database will recreate automatically (but all data will be lost)

---

### Problem: Can't Upload Files to Replit

**What you see:**
- Upload button doesn't work
- Files won't upload

**How to fix:**
1. Try a different browser (Chrome works best)
2. Make sure you're uploading the folder, not individual files
3. Try uploading files one by one if folder upload fails
4. Check your internet connection

---

## Understanding Your Bot

### How It Works (Simple Explanation)

1. **Bot watches your subreddit** - It reads every new comment
2. **Looks for commands** - When it sees `$loan`, `$paid`, etc.
3. **Processes the command** - Creates loan, marks paid, etc.
4. **Saves to database** - Stores everything in `loans.db` file
5. **Replies to user** - Posts a confirmation message

### What Gets Saved

**For each loan:**
- Who lent the money (lender)
- Who borrowed the money (borrower)
- How much ($100, $50, etc.)
- What currency (USD, EUR, etc.)
- When it was created
- Current status (pending, active, paid, unpaid)
- Link to the Reddit post

**For each user:**
- Total loans as lender
- Total loans as borrower
- How many completed successfully
- How many unpaid/defaulted
- When first seen
- Last activity date

### Files Explained

**main.py** - The main bot code. This is what runs when you click "Run". It:
- Logs into Reddit
- Watches for comments
- Processes commands
- Replies to users

**keep_alive.py** - A tiny web server that keeps Replit from sleeping. It runs in the background.

**bot/database.py** - Handles saving and loading data from the SQLite database.

**bot/config.py** - Loads your secrets (password, subreddit name, etc.)

**bot/loan_tracker.py** - The business logic for creating loans, marking them paid, etc.

**requirements.txt** - List of Python packages needed:
- `praw` - Reddit API library
- `python-dotenv` - For loading environment variables
- `flask` - Web server for keep-alive

**loans.db** - The database file (created automatically). Contains all your loan data.

**bot.log** - Log file showing everything the bot does. Useful for debugging.

### Database Structure

Your bot uses SQLite (a simple database) with 3 tables:

**loans table:**
```
- id (unique number for each loan)
- lender (username)
- borrower (username)
- amount (100, 50, etc.)
- currency (USD, EUR, etc.)
- status (pending, active, paid, unpaid)
- created_at (date/time)
- confirmed_at (date/time)
- paid_at (date/time)
```

**users table:**
```
- id (unique number for each user)
- username
- total_borrowed (total number of loans as borrower)
- total_lent (total number of loans as lender)
- completed_as_borrower (paid back successfully)
- completed_as_lender (received payment)
- unpaid_as_borrower (defaulted loans)
- unpaid_as_lender (loans not paid back)
```

**transactions table:**
```
- id (unique number)
- loan_id (which loan this is for)
- amount (payment amount)
- transaction_type (payment, etc.)
- created_at (date/time)
```

### Security & Privacy

**Your credentials are safe:**
- Stored in Replit Secrets (encrypted)
- Never visible in code
- Not committed to any repository

**Best practices:**
- ✅ Use a dedicated bot account (not your personal account)
- ✅ Use a strong password
- ✅ Never share your password
- ✅ Monitor bot activity regularly
- ✅ Keep Secrets private

---

## Example Workflow

Here's a complete example of how a loan works:

### Step 1: Borrower Requests Loan

User `u/needmoney` posts in your subreddit:
```
[REQ] ($100) - (#CityName, State, Country) (Repay $120 on 11/1/2024)
```

### Step 2: Lender Offers Loan

User `u/helper` replies to that post:
```
$loan 100 USD u/needmoney
```

### Step 3: Bot Records Loan

Bot replies:
```
$loan 100 USD to u/needmoney recorded!

Loan ID: 1

u/needmoney, please reply with $confirm to confirm this loan.
```

### Step 4: Borrower Confirms

User `u/needmoney` replies to the bot's message:
```
$confirm
```

Bot replies:
```
Loan confirmed! Good luck with your loan.
```

### Step 5: Check History

Anyone can now check the history:
```
$check u/needmoney
```

Bot replies:
```
Loan History for u/needmoney

Total Loans as Borrower: 1
Active Loans: 1
Completed Loans: 0
Unpaid Loans: 0

Active Loans:
- 100 USD from u/helper on 2024-10-23
```

### Step 6: Loan Gets Repaid

Later, when the borrower pays back, lender posts:
```
$paid u/needmoney
```

Bot replies:
```
$paid confirmed! Loan to u/needmoney marked as paid.
```

### Step 7: Updated History

Now checking history shows:
```
$check u/needmoney
```

Bot replies:
```
Loan History for u/needmoney

Total Loans as Borrower: 1
Active Loans: 0
Completed Loans: 1
Unpaid Loans: 0
```

**Perfect! The loan is complete.** ✅

---

## Customization Ideas

Want to make your bot better? Here are some ideas:

### Easy Customizations

**Change the bot's replies:**
- Edit `main.py`
- Find the response text
- Change it to whatever you want

**Add more currencies:**
- Bot already supports any currency
- Just use: `$loan 100 EUR u/someone`

**Change check interval:**
- Bot checks Reddit every few seconds
- This is automatic and doesn't need changing

### Advanced Customizations

**Add interest calculations:**
- Modify `bot/loan_tracker.py`
- Add interest rate field to database
- Calculate interest in responses

**Add email notifications:**
- Install email library
- Add email sending code
- Send email when loan created

**Add loan limits:**
- Modify `validate_loan_request()` in `bot/loan_tracker.py`
- Check if amount exceeds limit
- Reject if too high

**Export to spreadsheet:**
- Add command like `$export`
- Query database for all loans
- Generate CSV file
- Upload to file host

---

## Monitoring Your Bot

### Daily Checks

Every day, quickly check:
- [ ] Bot is still running (check Replit)
- [ ] No errors in console
- [ ] Commands are working (test with `$check`)

### Weekly Checks

Once a week:
- [ ] Review `bot.log` file for any issues
- [ ] Check database is growing (loans being recorded)
- [ ] Verify loan records are accurate
- [ ] Make sure UptimeRobot is still pinging

### Monthly Maintenance

Once a month:
- [ ] Update Python packages if needed
- [ ] Backup database (download `loans.db`)
- [ ] Review security (change password if needed)
- [ ] Check for Reddit API changes

---

## Getting Help

### If Something Goes Wrong

1. **Check the console** - Look for error messages in Replit
2. **Check bot.log** - Open the file and read recent entries
3. **Try restarting** - Click Stop, then Run again
4. **Check this guide** - Look in the Troubleshooting section
5. **Test with simple command** - Try `$check` first

### Useful Resources

- **PRAW Documentation**: https://praw.readthedocs.io/
  (PRAW is the Reddit library the bot uses)

- **Reddit API Docs**: https://www.reddit.com/dev/api/
  (Official Reddit API documentation)

- **Replit Docs**: https://docs.replit.com/
  (How to use Replit)

- **Python SQLite Tutorial**: https://docs.python.org/3/library/sqlite3.html
  (Understanding the database)

### Common Questions

**Q: Can I use this bot on multiple subreddits?**
A: Not currently, but you could modify the code to support it.

**Q: What happens if I lose my database?**
A: All loan history is lost. Make backups by downloading `loans.db`!

**Q: Can I change the bot's username?**
A: Yes, but you'll need to create a new Reddit app and update all credentials.

**Q: Is this bot safe to use?**
A: Yes, if you keep your credentials secure and monitor it regularly.

**Q: Can others see my password?**
A: No, Replit Secrets are encrypted and private to your account.

**Q: What if someone deletes their comment?**
A: The bot has already recorded the loan, so it stays in the database.

---

## Quick Reference Card

### Upload to Replit
```
1. Go to replit.com
2. Create Python Repl
3. Upload reddit_loans_bot folder
4. Add 5 Secrets
5. Click Run
```

### Secrets to Add
```
REDDIT_CLIENT_ID     = P91x6-zOW7WmKnK4-NwUBA
REDDIT_CLIENT_SECRET = V4fbIV4TzlqZIr8kn9y8HFqbPiCC1A
REDDIT_USERNAME      = After_Editor7034
REDDIT_PASSWORD      = [your password]
SUBREDDIT            = [your subreddit]
```

### Test Commands
```
$check                    # Check your history
$loan 100 USD u/testuser  # Create test loan
$paid u/testuser          # Mark as paid
```

### Keep Bot Awake
```
UptimeRobot.com → Add Monitor → Your Repl URL → 5 min interval
```

---

## Success Checklist

Before you finish, make sure:

- [ ] Bot uploaded to Replit
- [ ] All 5 Secrets added correctly
- [ ] Bot runs without errors
- [ ] Bot authenticates successfully
- [ ] Test `$check` command works
- [ ] Test `$loan` command works
- [ ] UptimeRobot set up (or Always On enabled)
- [ ] Bot account is approved submitter in subreddit
- [ ] You understand how to use all commands
- [ ] You know how to restart if needed

**If all boxes are checked, you're ready to go!** 🎉

---

## Final Notes

**Congratulations!** You now have a fully functional Reddit Loans Bot managing your subreddit.

**Remember:**
- Monitor your bot regularly
- Keep your password secure
- Backup your database monthly
- Be patient with users learning the commands
- Update this guide if you make changes

**Your bot is tracking loans 24/7, so you can focus on building your community!**

---

**Version**: 1.0.0  
**Platform**: Replit (Python 3.11)  
**Status**: ✅ Production Ready  
**Created**: October 2024

**Need help?** Re-read the Troubleshooting section or check the console logs!

Good luck with your Reddit Loans Bot! 🚀
