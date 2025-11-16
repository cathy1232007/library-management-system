from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime, timedelta
import os
from functools import wraps

app = Flask(__name__)
CORS(app)

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'library.db')

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE NOT NULL,
            category TEXT,
            total_copies INTEGER DEFAULT 1,
            available_copies INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            membership_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'active'
        );
        
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            member_id INTEGER NOT NULL,
            issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date TIMESTAMP NOT NULL,
            return_date TIMESTAMP,
            fine_amount DECIMAL DEFAULT 0,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (member_id) REFERENCES members(id)
        );
        
        CREATE TABLE IF NOT EXISTS fine_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id INTEGER NOT NULL,
            amount DECIMAL NOT NULL,
            reason TEXT,
            paid_date TIMESTAMP,
            FOREIGN KEY (loan_id) REFERENCES loans(id)
        );
    ''')
    
    conn.commit()
    conn.close()

# ==================== BOOK MANAGEMENT ====================

@app.route('/api/books', methods=['POST'])
def add_book():
    """Add a new book to the library"""
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO books (title, author, isbn, category, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['title'], data['author'], data['isbn'], data.get('category'), 
              data.get('total_copies', 1), data.get('total_copies', 1)))
        conn.commit()
        return jsonify({'message': 'Book added successfully', 'id': cursor.lastrowid}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Book with this ISBN already exists'}), 400
    finally:
        conn.close()

@app.route('/api/books', methods=['GET'])
def get_books():
    """Get all books in the library"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books')
    books = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(books)

@app.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    """Get a specific book"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    book = cursor.fetchone()
    conn.close()
    
    if book:
        return jsonify(dict(book))
    return jsonify({'error': 'Book not found'}), 404

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    """Update book information"""
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Book not found'}), 404
    
    cursor.execute('''
        UPDATE books SET title = ?, author = ?, category = ?, total_copies = ?
        WHERE id = ?
    ''', (data.get('title'), data.get('author'), data.get('category'), 
          data.get('total_copies'), book_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Book updated successfully'})

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    """Delete a book from the library"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Book not found'}), 404
    
    cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Book deleted successfully'})

@app.route('/api/books/search', methods=['GET'])
def search_books():
    """Search books by title, author, or ISBN"""
    query = request.args.get('q', '').lower()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM books 
        WHERE LOWER(title) LIKE ? OR LOWER(author) LIKE ? OR isbn LIKE ?
    ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
    books = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(books)

# ==================== MEMBER MANAGEMENT ====================

@app.route('/api/members', methods=['POST'])
def add_member():
    """Register a new library member"""
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO members (name, email, phone)
        VALUES (?, ?, ?)
    ''', (data['name'], data['email'], data.get('phone')))
    conn.commit()
    return jsonify({'message': 'Member registered successfully', 'id': cursor.lastrowid}), 201
    conn.close()

@app.route('/api/members', methods=['GET'])
def get_members():
    """Get all library members"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members WHERE status = "active"')
    members = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(members)

@app.route('/api/members/<int:member_id>', methods=['GET'])
def get_member(member_id):
    """Get member details"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM members WHERE id = ?', (member_id,))
    member = cursor.fetchone()
    conn.close()
    
    if member:
        return jsonify(dict(member))
    return jsonify({'error': 'Member not found'}), 404

@app.route('/api/members/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    """Update member information"""
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM members WHERE id = ?', (member_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Member not found'}), 404
    
    cursor.execute('''
        UPDATE members SET name = ?, email = ?, phone = ?
        WHERE id = ?
    ''', (data.get('name'), data.get('email'), data.get('phone'), member_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Member updated successfully'})

@app.route('/api/members/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
    """Deactivate a member"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM members WHERE id = ?', (member_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Member not found'}), 404
    
    cursor.execute('UPDATE members SET status = ? WHERE id = ?', ('inactive', member_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Member deactivated successfully'})

# ==================== BORROW/RETURN MANAGEMENT ====================

@app.route('/api/loans', methods=['POST'])
def issue_book():
    """Issue a book to a member"""
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if book exists and is available
    cursor.execute('SELECT * FROM books WHERE id = ?', (data['book_id'],))
    book = cursor.fetchone()
    if not book or book['available_copies'] <= 0:
        conn.close()
        return jsonify({'error': 'Book not available'}), 400
    
    # Check if member exists
    cursor.execute('SELECT * FROM members WHERE id = ?', (data['member_id'],))
    member = cursor.fetchone()
    if not member:
        conn.close()
        return jsonify({'error': 'Member not found'}), 404
    
    # Create loan record
    due_date = datetime.now() + timedelta(days=data.get('duration_days', 14))
    cursor.execute('''
        INSERT INTO loans (book_id, member_id, due_date)
        VALUES (?, ?, ?)
    ''', (data['book_id'], data['member_id'], due_date.isoformat()))
    
    # Update available copies
    cursor.execute('''
        UPDATE books SET available_copies = available_copies - 1 WHERE id = ?
    ''', (data['book_id'],))
    
    conn.commit()
    loan_id = cursor.lastrowid
    conn.close()
    return jsonify({'message': 'Book issued successfully', 'loan_id': loan_id}), 201

@app.route('/api/loans/<int:loan_id>/return', methods=['POST'])
def return_book(loan_id):
    """Return a borrowed book"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM loans WHERE id = ?', (loan_id,))
    loan = cursor.fetchone()
    if not loan or loan['return_date']:
        conn.close()
        return jsonify({'error': 'Loan not found or already returned'}), 404
    
    # Calculate fine if overdue
    due_date = datetime.fromisoformat(loan['due_date'])
    return_date = datetime.now()
    fine_amount = 0
    
    if return_date > due_date:
        days_overdue = (return_date - due_date).days
        fine_amount = days_overdue * 10  # 10 per day
    
    # Update loan
    cursor.execute('''
        UPDATE loans SET return_date = ?, fine_amount = ?
        WHERE id = ?
    ''', (return_date.isoformat(), fine_amount, loan_id))
    
    # Update available copies
    cursor.execute('''
        UPDATE books SET available_copies = available_copies + 1 WHERE id = ?
    ''', (loan['book_id'],))
    
    conn.commit()
    conn.close()
    return jsonify({'message': 'Book returned successfully', 'fine': fine_amount})

@app.route('/api/loans', methods=['GET'])
def get_loans():
    """Get all active loans"""
    status = request.args.get('status', 'active')  # active or all
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if status == 'active':
        cursor.execute('''
            SELECT l.*, b.title, m.name 
            FROM loans l
            JOIN books b ON l.book_id = b.id
            JOIN members m ON l.member_id = m.id
            WHERE l.return_date IS NULL
        ''')
    else:
        cursor.execute('''
            SELECT l.*, b.title, m.name 
            FROM loans l
            JOIN books b ON l.book_id = b.id
            JOIN members m ON l.member_id = m.id
        ''')
    
    loans = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(loans)

@app.route('/api/members/<int:member_id>/loans', methods=['GET'])
def get_member_loans(member_id):
    """Get all loans for a specific member"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT l.*, b.title, b.isbn 
        FROM loans l
        JOIN books b ON l.book_id = b.id
        WHERE l.member_id = ?
    ''', (member_id,))
    
    loans = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(loans)

@app.route('/api/loans/overdue', methods=['GET'])
def get_overdue_loans():
    """Get all overdue loans"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT l.*, b.title, m.name, m.email
        FROM loans l
        JOIN books b ON l.book_id = b.id
        JOIN members m ON l.member_id = m.id
        WHERE l.return_date IS NULL AND l.due_date < datetime('now')
    ''')
    
    loans = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(loans)

# ==================== STATISTICS & REPORTS ====================

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get library statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total books
    cursor.execute('SELECT COUNT(*) as count FROM books')
    total_books = cursor.fetchone()['count']
    
    # Available books
    cursor.execute('SELECT SUM(available_copies) as count FROM books')
    available_books = cursor.fetchone()['count'] or 0
    
    # Total members
    cursor.execute('SELECT COUNT(*) as count FROM members WHERE status = "active"')
    total_members = cursor.fetchone()['count']
    
    # Active loans
    cursor.execute('SELECT COUNT(*) as count FROM loans WHERE return_date IS NULL')
    active_loans = cursor.fetchone()['count']
    
    # Overdue loans
    cursor.execute('SELECT COUNT(*) as count FROM loans WHERE return_date IS NULL AND due_date < datetime("now")')
    overdue_loans = cursor.fetchone()['count']
    
    # Total fines
    cursor.execute('SELECT SUM(fine_amount) as total FROM loans WHERE fine_amount > 0')
    total_fines = cursor.fetchone()['total'] or 0
    
    conn.close()
    
    return jsonify({
        'total_books': total_books,
        'available_books': available_books,
        'borrowed_books': total_books - available_books,
        'total_members': total_members,
        'active_loans': active_loans,
        'overdue_loans': overdue_loans,
        'total_fines': total_fines
    })

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
