# Personal Finance Tracker

A comprehensive web-based personal finance management application built with Flask, PostgreSQL, and Bootstrap.

## Features

- **User Authentication**: Secure registration, login, and logout with password hashing
- **Transaction Management**: Add, edit, delete, and filter income/expense transactions
- **Budget Tracking**: Create category-wise budgets with visual progress indicators
- **Reports & Analytics**: Interactive charts showing spending patterns and trends
- **Budget Alerts**: Automatic notifications when spending approaches budget limits
- **Responsive Design**: Mobile-friendly interface with Bootstrap

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Charts**: Chart.js
- **Authentication**: Flask-Login with Werkzeug password hashing

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- pip

## Installation

### Local Setup

1. **Clone the repository**
```bash
git clone <https://github.com/anshikalohan/Personal-Finance-Tracker>
cd personal_finance_tracker
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL database**
```bash
# Create database
createdb finance_tracker

# Or using PostgreSQL CLI
psql -U postgres
CREATE DATABASE finance_tracker;
\q
```

5. **Configure environment variables**
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/finance_tracker
FLASK_ENV=development
```

6. **Run the application**
```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Docker Setup

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Access the application**
Open `http://localhost:5000` in your browser

3. **Stop the application**
```bash
docker-compose down
```

## Usage

### First Time Setup

1. **Register a new account**
   - Navigate to `/auth/register`
   - Provide username, email, and password (minimum 8 characters)

2. **Login**
   - Use your email and password to log in

3. **Add transactions**
   - Go to "Transactions" page
   - Click "Add Transaction"
   - Fill in amount, date, category, and description

4. **Create budgets**
   - Go to "Budgets" page
   - Click "Create Budget"
   - Set category, amount, and period (monthly/yearly)

5. **View reports**
   - Go to "Reports" page
   - View expense distribution and income vs expense trends
   - Filter by time period

## Project Structure

```
personal_finance_tracker/
│
├── app.py                      # Main application file
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── README.md                   # Documentation
│
├── models/
│   └── models.py              # Database models (User, Transaction, Budget)
│
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py         # Authentication routes
│   ├── transaction_routes.py # Transaction CRUD routes
│   ├── budget_routes.py       # Budget management routes
│   └── report_routes.py       # Analytics and reporting routes
│
├── templates/
│   ├── base.html              # Base template
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── dashboard.html         # Main dashboard
│   ├── transactions.html      # Transaction management
│   ├── budgets.html           # Budget management
│   └── reports.html           # Reports and charts
│
└── static/
    ├── css/
    │   └── style.css          # Custom styles
    ├── js/
    │   └── main.js            # Custom JavaScript
    └── images/                # Image assets
```

## Database Schema

### Users Table
- id (Primary Key)
- email (Unique)
- username (Unique)
- password_hash
- created_at

### Transactions Table
- id (Primary Key)
- user_id (Foreign Key)
- amount
- date
- type (income/expense)
- category
- description
- created_at

### Budgets Table
- id (Primary Key)
- user_id (Foreign Key)
- category
- amount
- period (monthly/yearly)
- start_date
- end_date
- created_at

## Security Features

- Password hashing with Werkzeug
- CSRF protection with Flask-WTF
- Secure session management
- SQL injection prevention with SQLAlchemy ORM
- Input validation and sanitization
- HTTPS-ready configuration

## API Endpoints

### Authentication
- `GET/POST /auth/register` - User registration
- `GET/POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Transactions
- `GET /` or `/dashboard` - Dashboard view
- `GET /transactions` - List all transactions
- `POST /transactions/add` - Add new transaction
- `POST /transactions/edit/<id>` - Edit transaction
- `POST /transactions/delete/<id>` - Delete transaction

### Budgets
- `GET /budgets` - List all budgets
- `POST /budgets/add` - Create new budget
- `POST /budgets/edit/<id>` - Edit budget
- `POST /budgets/delete/<id>` - Delete budget

### Reports
- `GET /reports` - Reports page
- `GET /api/expense-by-category` - Expense data for pie chart
- `GET /api/income-vs-expense` - Income vs expense data for bar chart

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Verify database credentials in configuration
- Check if database exists

### Port Already in Use
```bash
# Find and kill process using port 5000
lsof -ti:5000 | xargs kill -9  # On Unix/macOS
netstat -ano | findstr :5000   # On Windows
```

### Module Import Errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`
- Check Python version compatibility

### Chart Not Displaying
- Check browser console for JavaScript errors
- Ensure Chart.js CDN is accessible
- Verify API endpoints are returning data

## Performance Optimization

- Database indexes on frequently queried fields (user_id, date, category)
- Pagination for large transaction lists
- Caching for report data
- Optimized SQL queries with proper JOINs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review error logs in the console

## Future Enhancements

- [ ] Export transactions to CSV/PDF
- [ ] Multi-currency support
- [ ] Recurring transactions
- [ ] Bank account integration
- [ ] Mobile app
- [ ] Email notifications
- [ ] Advanced analytics with ML predictions
- [ ] Shared family accounts
- [ ] Bill reminders
- [ ] Investment tracking
