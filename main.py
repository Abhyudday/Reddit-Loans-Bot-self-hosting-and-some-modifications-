#!/usr/bin/env python3
"""
Reddit Loans Bot - Main Entry Point
Manages loan tracking for subreddit
"""

import os
import time
import logging
from datetime import datetime
import praw
from prawcore.exceptions import ResponseException, RequestException
from bot.loan_tracker import LoanTracker
from bot.database import Database
from bot.config import Config
from keep_alive import keep_alive

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class RedditLoansBot:
    """Main bot class that handles Reddit interactions"""
    
    def __init__(self):
        """Initialize the bot with configuration and database"""
        self.config = Config()
        self.db = Database()
        self.loan_tracker = LoanTracker(self.db)
        self.reddit = None
        self.subreddit = None
        self.running = True
        
    def authenticate(self):
        """Authenticate with Reddit API"""
        try:
            logger.info("Authenticating with Reddit...")
            self.reddit = praw.Reddit(
                client_id=self.config.REDDIT_CLIENT_ID,
                client_secret=self.config.REDDIT_CLIENT_SECRET,
                user_agent=self.config.USER_AGENT,
                username=self.config.REDDIT_USERNAME,
                password=self.config.REDDIT_PASSWORD
            )
            
            # Test authentication
            username = self.reddit.user.me().name
            logger.info(f"Successfully authenticated as u/{username}")
            
            # Get subreddit
            self.subreddit = self.reddit.subreddit(self.config.SUBREDDIT)
            logger.info(f"Monitoring r/{self.config.SUBREDDIT}")
            
            return True
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def process_comment(self, comment):
        """Process a comment for loan commands"""
        try:
            # Skip if comment is from the bot itself
            if comment.author.name == self.reddit.user.me().name:
                return
            
            body = comment.body.lower().strip()
            
            # Check for $loan command
            if body.startswith('$loan'):
                self.handle_loan_command(comment)
            
            # Check for $paid command
            elif body.startswith('$paid'):
                self.handle_paid_command(comment)
            
            # Check for $check command
            elif body.startswith('$check'):
                self.handle_check_command(comment)
            
            # Check for $confirm command
            elif body.startswith('$confirm'):
                self.handle_confirm_command(comment)
            
            # Check for $unpaid command
            elif body.startswith('$unpaid'):
                self.handle_unpaid_command(comment)
                
        except Exception as e:
            logger.error(f"Error processing comment {comment.id}: {e}")
    
    def handle_loan_command(self, comment):
        """Handle $loan command - Record a new loan"""
        try:
            # Parse: $loan <amount> <currency> <borrower>
            parts = comment.body.split()
            if len(parts) < 3:
                comment.reply("Invalid loan format. Use: $loan <amount> <currency> <borrower>")
                return
            
            amount = float(parts[1].replace('$', '').replace(',', ''))
            currency = parts[2].upper() if len(parts) > 3 else 'USD'
            
            # If borrower not specified, check if this is a reply to a request
            if comment.parent_id.startswith('t1_'):
                parent = self.reddit.comment(comment.parent_id.split('_')[1])
                borrower = parent.author.name
            else:
                borrower = parts[3] if len(parts) > 3 else None
            
            if not borrower:
                comment.reply("Could not determine borrower. Please specify username or reply to their request.")
                return
            
            lender = comment.author.name
            
            # Record loan
            loan_id = self.loan_tracker.create_loan(
                lender=lender,
                borrower=borrower,
                amount=amount,
                currency=currency,
                post_id=comment.link_id,
                comment_id=comment.id
            )
            
            response = (
                f"$loan {amount} {currency} to u/{borrower} recorded!\n\n"
                f"Loan ID: {loan_id}\n\n"
                f"u/{borrower}, please reply with $confirm to confirm this loan."
            )
            
            reply = comment.reply(response)
            logger.info(f"Loan recorded: {loan_id} - {lender} -> {borrower}: {amount} {currency}")
            
        except ValueError:
            comment.reply("Invalid amount format. Please use a number.")
        except Exception as e:
            logger.error(f"Error handling loan command: {e}")
            comment.reply(f"Error processing loan: {str(e)}")
    
    def handle_paid_command(self, comment):
        """Handle $paid command - Mark loan as paid"""
        try:
            # Parse: $paid <borrower> <amount>
            parts = comment.body.split()
            if len(parts) < 2:
                comment.reply("Invalid paid format. Use: $paid <borrower> [amount]")
                return
            
            borrower = parts[1].replace('u/', '').replace('/u/', '')
            amount = float(parts[2]) if len(parts) > 2 else None
            lender = comment.author.name
            
            # Mark loan as paid
            result = self.loan_tracker.mark_paid(
                lender=lender,
                borrower=borrower,
                amount=amount
            )
            
            if result:
                response = f"$paid confirmed! Loan to u/{borrower} marked as paid."
                if amount:
                    response += f" Amount: {amount}"
            else:
                response = f"No active loan found between u/{lender} and u/{borrower}"
            
            comment.reply(response)
            logger.info(f"Paid recorded: {lender} <- {borrower}")
            
        except ValueError:
            comment.reply("Invalid amount format. Please use a number.")
        except Exception as e:
            logger.error(f"Error handling paid command: {e}")
            comment.reply(f"Error processing paid: {str(e)}")
    
    def handle_check_command(self, comment):
        """Handle $check command - Check user's loan history"""
        try:
            # Parse: $check <username>
            parts = comment.body.split()
            username = parts[1].replace('u/', '').replace('/u/', '') if len(parts) > 1 else comment.author.name
            
            # Get user history
            history = self.loan_tracker.get_user_history(username)
            
            response = f"**Loan History for u/{username}**\n\n"
            response += f"Total Loans as Borrower: {history['total_borrowed']}\n"
            response += f"Active Loans: {history['active_loans']}\n"
            response += f"Completed Loans: {history['completed_loans']}\n"
            response += f"Unpaid Loans: {history['unpaid_loans']}\n\n"
            
            if history['active_loans'] > 0:
                response += "**Active Loans:**\n\n"
                for loan in history['active_loan_details']:
                    response += f"- {loan['amount']} {loan['currency']} from u/{loan['lender']} on {loan['date']}\n"
            
            comment.reply(response)
            logger.info(f"Check performed for: {username}")
            
        except Exception as e:
            logger.error(f"Error handling check command: {e}")
            comment.reply(f"Error checking history: {str(e)}")
    
    def handle_confirm_command(self, comment):
        """Handle $confirm command - Borrower confirms loan"""
        try:
            # Check if this is a reply to a loan comment
            if not comment.parent_id.startswith('t1_'):
                comment.reply("Please reply to the loan comment with $confirm")
                return
            
            parent = self.reddit.comment(comment.parent_id.split('_')[1])
            
            # Verify parent is from bot
            if parent.author.name != self.reddit.user.me().name:
                comment.reply("Please reply to the bot's loan confirmation with $confirm")
                return
            
            borrower = comment.author.name
            
            # Confirm loan
            result = self.loan_tracker.confirm_loan(
                borrower=borrower,
                comment_id=parent.id
            )
            
            if result:
                comment.reply("Loan confirmed! Good luck with your loan.")
                logger.info(f"Loan confirmed by borrower: {borrower}")
            else:
                comment.reply("Could not find loan to confirm.")
                
        except Exception as e:
            logger.error(f"Error handling confirm command: {e}")
            comment.reply(f"Error confirming loan: {str(e)}")
    
    def handle_unpaid_command(self, comment):
        """Handle $unpaid command - Mark loan as unpaid"""
        try:
            # Parse: $unpaid <borrower>
            parts = comment.body.split()
            if len(parts) < 2:
                comment.reply("Invalid unpaid format. Use: $unpaid <borrower>")
                return
            
            borrower = parts[1].replace('u/', '').replace('/u/', '')
            lender = comment.author.name
            
            # Mark loan as unpaid
            result = self.loan_tracker.mark_unpaid(
                lender=lender,
                borrower=borrower
            )
            
            if result:
                response = f"Loan to u/{borrower} marked as unpaid. This will be reflected in their history."
                comment.reply(response)
                logger.info(f"Unpaid recorded: {lender} -> {borrower}")
            else:
                comment.reply(f"No active loan found between u/{lender} and u/{borrower}")
                
        except Exception as e:
            logger.error(f"Error handling unpaid command: {e}")
            comment.reply(f"Error processing unpaid: {str(e)}")
    
    def run(self):
        """Main bot loop"""
        if not self.authenticate():
            logger.error("Failed to authenticate. Exiting.")
            return
        
        logger.info("Bot started successfully!")
        logger.info(f"Monitoring r/{self.config.SUBREDDIT} for commands...")
        
        # Track processed comments to avoid duplicates
        processed_comments = set()
        
        while self.running:
            try:
                # Stream comments from subreddit
                for comment in self.subreddit.stream.comments(skip_existing=True):
                    if comment.id in processed_comments:
                        continue
                    
                    processed_comments.add(comment.id)
                    
                    # Keep only last 1000 processed comments in memory
                    if len(processed_comments) > 1000:
                        processed_comments.pop()
                    
                    self.process_comment(comment)
                    
            except ResponseException as e:
                logger.error(f"Reddit API error: {e}")
                time.sleep(60)
            except RequestException as e:
                logger.error(f"Network error: {e}")
                time.sleep(30)
            except KeyboardInterrupt:
                logger.info("Shutting down bot...")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                time.sleep(10)


if __name__ == "__main__":
    # Start keep-alive server for Replit
    keep_alive()
    
    # Start the bot
    bot = RedditLoansBot()
    bot.run()
