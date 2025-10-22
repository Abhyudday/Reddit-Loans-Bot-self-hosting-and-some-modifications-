"""
Loan tracking logic for Reddit Loans Bot
"""

import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class LoanTracker:
    """Handles loan tracking business logic"""
    
    def __init__(self, database):
        """Initialize with database connection"""
        self.db = database
    
    def create_loan(self, lender, borrower, amount, currency='USD', post_id=None, comment_id=None):
        """
        Create a new loan record
        
        Args:
            lender: Reddit username of lender
            borrower: Reddit username of borrower
            amount: Loan amount
            currency: Currency code (default USD)
            post_id: Reddit post ID
            comment_id: Reddit comment ID
            
        Returns:
            loan_id: ID of created loan
        """
        try:
            loan_id = self.db.create_loan(
                lender=lender,
                borrower=borrower,
                amount=amount,
                currency=currency,
                post_id=post_id,
                comment_id=comment_id
            )
            
            logger.info(f"Loan created: {loan_id} - {lender} -> {borrower}: {amount} {currency}")
            return loan_id
            
        except Exception as e:
            logger.error(f"Error creating loan: {e}")
            raise
    
    def confirm_loan(self, borrower, comment_id):
        """
        Confirm a loan (borrower accepts)
        
        Args:
            borrower: Reddit username of borrower
            comment_id: Comment ID of the loan post
            
        Returns:
            bool: True if confirmed, False otherwise
        """
        try:
            result = self.db.confirm_loan(borrower=borrower, comment_id=comment_id)
            
            if result:
                logger.info(f"Loan confirmed by borrower: {borrower}")
            else:
                logger.warning(f"No pending loan found for confirmation: {borrower}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error confirming loan: {e}")
            raise
    
    def mark_paid(self, lender, borrower, amount=None):
        """
        Mark a loan as paid
        
        Args:
            lender: Reddit username of lender
            borrower: Reddit username of borrower
            amount: Amount paid (optional, defaults to full loan amount)
            
        Returns:
            bool: True if marked paid, False otherwise
        """
        try:
            result = self.db.mark_paid(
                lender=lender,
                borrower=borrower,
                amount=amount
            )
            
            if result:
                logger.info(f"Loan marked as paid: {lender} <- {borrower}")
            else:
                logger.warning(f"No active loan found: {lender} <- {borrower}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error marking loan as paid: {e}")
            raise
    
    def mark_unpaid(self, lender, borrower):
        """
        Mark a loan as unpaid
        
        Args:
            lender: Reddit username of lender
            borrower: Reddit username of borrower
            
        Returns:
            bool: True if marked unpaid, False otherwise
        """
        try:
            result = self.db.mark_unpaid(
                lender=lender,
                borrower=borrower
            )
            
            if result:
                logger.info(f"Loan marked as unpaid: {lender} -> {borrower}")
            else:
                logger.warning(f"No active loan found: {lender} -> {borrower}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error marking loan as unpaid: {e}")
            raise
    
    def get_user_history(self, username):
        """
        Get complete loan history for a user
        
        Args:
            username: Reddit username
            
        Returns:
            dict: User's loan history and statistics
        """
        try:
            history = self.db.get_user_history(username)
            logger.info(f"History retrieved for: {username}")
            return history
            
        except Exception as e:
            logger.error(f"Error getting user history: {e}")
            raise
    
    def get_active_loans(self, username=None):
        """
        Get all active loans
        
        Args:
            username: Optional username to filter by
            
        Returns:
            list: List of active loans
        """
        try:
            loans = self.db.get_active_loans(username)
            return loans
            
        except Exception as e:
            logger.error(f"Error getting active loans: {e}")
            raise
    
    def validate_loan_request(self, lender, borrower, amount):
        """
        Validate if a loan request is valid
        
        Args:
            lender: Reddit username of lender
            borrower: Reddit username of borrower
            amount: Loan amount
            
        Returns:
            tuple: (is_valid, error_message)
        """
        # Check if borrower has too many active loans
        active_loans = self.db.get_active_loans(borrower)
        borrower_active = [l for l in active_loans if l['borrower'] == borrower]
        
        if len(borrower_active) >= 5:
            return False, f"u/{borrower} has too many active loans ({len(borrower_active)})"
        
        # Check if borrower has unpaid loans
        history = self.db.get_user_history(borrower)
        if history['unpaid_loans'] > 0:
            return False, f"u/{borrower} has {history['unpaid_loans']} unpaid loan(s)"
        
        # Check if amount is reasonable
        if amount <= 0:
            return False, "Loan amount must be positive"
        
        if amount > 10000:
            return False, "Loan amount exceeds maximum (10,000)"
        
        return True, None
