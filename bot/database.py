"""
Database management for Reddit Loans Bot
Uses SQLite for persistence
"""

import sqlite3
import logging
from datetime import datetime
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager for loan tracking"""
    
    def __init__(self, db_path='loans.db'):
        """Initialize database connection"""
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def init_database(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Loans table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS loans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lender TEXT NOT NULL,
                    borrower TEXT NOT NULL,
                    amount REAL NOT NULL,
                    currency TEXT DEFAULT 'USD',
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    confirmed_at TIMESTAMP,
                    paid_at TIMESTAMP,
                    post_id TEXT,
                    comment_id TEXT,
                    paid_amount REAL,
                    notes TEXT
                )
            ''')
            
            # Users table for tracking reputation
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    total_borrowed REAL DEFAULT 0,
                    total_lent REAL DEFAULT 0,
                    loans_as_borrower INTEGER DEFAULT 0,
                    loans_as_lender INTEGER DEFAULT 0,
                    completed_as_borrower INTEGER DEFAULT 0,
                    completed_as_lender INTEGER DEFAULT 0,
                    unpaid_as_borrower INTEGER DEFAULT 0,
                    unpaid_as_lender INTEGER DEFAULT 0,
                    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Transactions table for payment history
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    loan_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    transaction_type TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (loan_id) REFERENCES loans(id)
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_loans_lender ON loans(lender)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_loans_borrower ON loans(borrower)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_loans_status ON loans(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)')
            
            logger.info("Database initialized successfully")
    
    def create_loan(self, lender, borrower, amount, currency='USD', post_id=None, comment_id=None):
        """Create a new loan record"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO loans (lender, borrower, amount, currency, post_id, comment_id, status)
                VALUES (?, ?, ?, ?, ?, ?, 'pending')
            ''', (lender, borrower, amount, currency, post_id, comment_id))
            
            loan_id = cursor.lastrowid
            
            # Update user stats
            self._update_user_stats(cursor, lender, 'lender')
            self._update_user_stats(cursor, borrower, 'borrower')
            
            return loan_id
    
    def confirm_loan(self, loan_id=None, borrower=None, comment_id=None):
        """Confirm a loan (borrower accepts)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if loan_id:
                cursor.execute('''
                    UPDATE loans 
                    SET status = 'active', confirmed_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND status = 'pending'
                ''', (loan_id,))
            elif borrower and comment_id:
                cursor.execute('''
                    UPDATE loans 
                    SET status = 'active', confirmed_at = CURRENT_TIMESTAMP
                    WHERE borrower = ? AND comment_id = ? AND status = 'pending'
                ''', (borrower, comment_id))
            
            return cursor.rowcount > 0
    
    def mark_paid(self, lender, borrower, amount=None):
        """Mark a loan as paid"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Find active loan
            cursor.execute('''
                SELECT id, amount, currency FROM loans
                WHERE lender = ? AND borrower = ? AND status IN ('pending', 'active')
                ORDER BY created_at DESC LIMIT 1
            ''', (lender, borrower))
            
            loan = cursor.fetchone()
            if not loan:
                return False
            
            loan_id = loan['id']
            paid_amount = amount if amount else loan['amount']
            
            # Update loan status
            cursor.execute('''
                UPDATE loans 
                SET status = 'paid', paid_at = CURRENT_TIMESTAMP, paid_amount = ?
                WHERE id = ?
            ''', (paid_amount, loan_id))
            
            # Record transaction
            cursor.execute('''
                INSERT INTO transactions (loan_id, amount, transaction_type)
                VALUES (?, ?, 'payment')
            ''', (loan_id, paid_amount))
            
            # Update user stats
            cursor.execute('''
                UPDATE users 
                SET completed_as_lender = completed_as_lender + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE username = ?
            ''', (lender,))
            
            cursor.execute('''
                UPDATE users 
                SET completed_as_borrower = completed_as_borrower + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE username = ?
            ''', (borrower,))
            
            return True
    
    def mark_unpaid(self, lender, borrower):
        """Mark a loan as unpaid"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Find active loan
            cursor.execute('''
                SELECT id FROM loans
                WHERE lender = ? AND borrower = ? AND status IN ('pending', 'active')
                ORDER BY created_at DESC LIMIT 1
            ''', (lender, borrower))
            
            loan = cursor.fetchone()
            if not loan:
                return False
            
            loan_id = loan['id']
            
            # Update loan status
            cursor.execute('''
                UPDATE loans 
                SET status = 'unpaid'
                WHERE id = ?
            ''', (loan_id,))
            
            # Update user stats
            cursor.execute('''
                UPDATE users 
                SET unpaid_as_lender = unpaid_as_lender + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE username = ?
            ''', (lender,))
            
            cursor.execute('''
                UPDATE users 
                SET unpaid_as_borrower = unpaid_as_borrower + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE username = ?
            ''', (borrower,))
            
            return True
    
    def get_user_history(self, username):
        """Get complete loan history for a user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get user stats
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            
            if not user:
                return {
                    'total_borrowed': 0,
                    'active_loans': 0,
                    'completed_loans': 0,
                    'unpaid_loans': 0,
                    'active_loan_details': []
                }
            
            # Get active loans as borrower
            cursor.execute('''
                SELECT * FROM loans
                WHERE borrower = ? AND status IN ('pending', 'active')
                ORDER BY created_at DESC
            ''', (username,))
            
            active_loans = cursor.fetchall()
            
            return {
                'total_borrowed': user['loans_as_borrower'],
                'active_loans': len(active_loans),
                'completed_loans': user['completed_as_borrower'],
                'unpaid_loans': user['unpaid_as_borrower'],
                'active_loan_details': [
                    {
                        'amount': loan['amount'],
                        'currency': loan['currency'],
                        'lender': loan['lender'],
                        'date': loan['created_at'],
                        'status': loan['status']
                    }
                    for loan in active_loans
                ]
            }
    
    def get_loan_by_id(self, loan_id):
        """Get loan details by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM loans WHERE id = ?', (loan_id,))
            return cursor.fetchone()
    
    def get_active_loans(self, username=None):
        """Get all active loans, optionally filtered by username"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if username:
                cursor.execute('''
                    SELECT * FROM loans
                    WHERE (lender = ? OR borrower = ?) AND status IN ('pending', 'active')
                    ORDER BY created_at DESC
                ''', (username, username))
            else:
                cursor.execute('''
                    SELECT * FROM loans
                    WHERE status IN ('pending', 'active')
                    ORDER BY created_at DESC
                ''')
            
            return cursor.fetchall()
    
    def _update_user_stats(self, cursor, username, role):
        """Update user statistics"""
        # Check if user exists
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        
        if not user:
            # Create new user
            cursor.execute('''
                INSERT INTO users (username, loans_as_borrower, loans_as_lender)
                VALUES (?, ?, ?)
            ''', (username, 1 if role == 'borrower' else 0, 1 if role == 'lender' else 0))
        else:
            # Update existing user
            if role == 'borrower':
                cursor.execute('''
                    UPDATE users 
                    SET loans_as_borrower = loans_as_borrower + 1,
                        last_activity = CURRENT_TIMESTAMP
                    WHERE username = ?
                ''', (username,))
            else:
                cursor.execute('''
                    UPDATE users 
                    SET loans_as_lender = loans_as_lender + 1,
                        last_activity = CURRENT_TIMESTAMP
                    WHERE username = ?
                ''', (username,))
