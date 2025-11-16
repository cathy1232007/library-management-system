# Library Management System

A fully functional library management system built with Flask (Backend) and HTML5/CSS/JavaScript (Frontend).

## Features

### 📚 Book Management
- Add new books to the library
- Search books by title, author, or ISBN
- Track total and available copies
- View all books with details
- Delete books from the system

### 👥 Member Management
- Register new library members
- Manage member information (name, email, phone)
- View all active members
- Deactivate members when needed
- Track member registration dates

### 📋 Loan Management
- Issue books to members
- Track loan duration (default 14 days)
- Return books with automatic fine calculation
- View all active loans
- Check member loan history
- Identify overdue books automatically

### 💰 Fine Management
- Automatic fine calculation for overdue books
- Fine rate: $10 per day overdue
- Track fine history for each loan
- Fine payments tracking

### 📊 Dashboard & Reports
- Real-time library statistics
- Total books and available inventory
- Member count and active loans
- Overdue loans tracking
- Member-specific loan reports
- Detailed analytics

## Project Structure

```
library-management-system/
├── backend/
│   └── app.py                 # Flask REST API
├── frontend/
│   └── index.html            # Web interface
├── database/
│   └── library.db            # SQLite database (auto-created)
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Installation & Setup

### Prerequisites
- Python 3.7+
- pip (Python package manager)
- A modern web browser

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Backend Server
```bash
cd backend
python app.py
```

The API will start on `http://localhost:5000`

### Step 3: Open the Frontend
In your web browser, open the frontend interface:
```bash
# Option 1: Open directly from file system
open frontend/index.html

# Option 2: Use a local server (recommended)
python -m http.server 8000 --directory frontend
# Then navigate to http://localhost:8000
```

## API Endpoints

### Books
- `GET /api/books` - Get all books
- `POST /api/books` - Add a new book
- `GET /api/books/<id>` - Get a specific book
- `PUT /api/books/<id>` - Update a book
- `DELETE /api/books/<id>` - Delete a book
- `GET /api/books/search?q=<query>` - Search books

### Members
- `GET /api/members` - Get all members
- `POST /api/members` - Register a new member
- `GET /api/members/<id>` - Get member details
- `PUT /api/members/<id>` - Update member info
- `DELETE /api/members/<id>` - Deactivate member

### Loans
- `GET /api/loans` - Get all active loans
- `POST /api/loans` - Issue a book
- `POST /api/loans/<id>/return` - Return a book
- `GET /api/members/<id>/loans` - Get member's loans
- `GET /api/loans/overdue` - Get overdue loans

### Statistics
- `GET /api/statistics` - Get library statistics

## Database Schema

### Books Table
- id (INTEGER PRIMARY KEY)
- title (TEXT)
- author (TEXT)
- isbn (TEXT UNIQUE)
- category (TEXT)
- total_copies (INTEGER)
- available_copies (INTEGER)
- created_at (TIMESTAMP)

### Members Table
- id (INTEGER PRIMARY KEY)
- name (TEXT)
- email (TEXT)
- phone (TEXT)
- membership_date (TIMESTAMP)
- status (TEXT: 'active' or 'inactive')

### Loans Table
- id (INTEGER PRIMARY KEY)
- book_id (INTEGER FOREIGN KEY)
- member_id (INTEGER FOREIGN KEY)
- issue_date (TIMESTAMP)
- due_date (TIMESTAMP)
- return_date (TIMESTAMP)
- fine_amount (DECIMAL)

### Fine History Table
- id (INTEGER PRIMARY KEY)
- loan_id (INTEGER FOREIGN KEY)
- amount (DECIMAL)
- reason (TEXT)
- paid_date (TIMESTAMP)

## Usage Examples

### Adding a Book
1. Navigate to the "Books" tab
2. Fill in the book details (title, author, ISBN, category, copies)
3. Click "Add Book"

### Registering a Member
1. Navigate to the "Members" tab
2. Enter member details (name, email, phone)
3. Click "Add Member"

### Issuing a Book
1. Navigate to the "Loans" tab
2. Select a book and member from the dropdowns
3. Set the loan duration (default 14 days)
4. Click "Issue Book"

### Returning a Book
1. In the "Loans" tab, find the active loan
2. Click the "Return" button
3. If the book is overdue, the fine will be calculated automatically

### Viewing Reports
1. Navigate to the "Reports" tab
2. Select a member
3. Click "View Report" to see their complete loan history

## Features in Detail

### Automatic Fine Calculation
- Books returned after the due date incur a fine
- Fine rate: $10 per day overdue
- Fine is calculated and displayed when returning a book

### Search Functionality
- Search for books by title, author, or ISBN
- Results update in real-time as you type
- Case-insensitive search

### Dashboard Insights
- View statistics at a glance
- See overdue loans and members who need to be contacted
- Track library utilization

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the port in `backend/app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port number
```

### CORS Issues
If you get CORS errors, ensure Flask-CORS is installed:
```bash
pip install Flask-CORS
```

### Database Not Found
The database is automatically created on first run. If you need to reset it, delete `database/library.db` and restart the server.

## Future Enhancements

- User authentication and authorization
- Email notifications for overdue books
- Book reservations system
- Inventory management and stock warnings
- Advanced reporting and analytics
- Book ratings and reviews
- Payment processing for fines
- Mobile app integration
- Barcode/QR code support

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please refer to the code comments or create an issue in the repository.

---

**Happy reading and managing! 📚**