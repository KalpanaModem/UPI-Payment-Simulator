# UPI-Payment-Simulator
A web-based UPI payment simulator with money transfers, balance management, transaction history, SQL database integration and concurrent payment processing
# PayFlow – UPI Payment Simulator

PayFlow is a web-based UPI payment simulation application that allows users to create accounts, manage digital wallets, transfer money using mobile numbers or UPI IDs, and track transaction history.

The application demonstrates digital payment workflows, user authentication, database management and secure transaction processing without involving real money.

## Features

- User registration and login.
- Unique account creation using mobile numbers.
- Automatic UPI ID generation.
- Initial simulated wallet balance of ₹10,000.
- Money transfer using mobile numbers.
- Money transfer using UPI IDs.
- Receiver verification before payment.
- Password authentication during payments.
- Add money to the digital wallet.
- Real-time balance updates after transactions.
- Sent and received transaction history.
- Insufficient balance validation.
- Secure password hashing.
- Session-based authentication and logout.
- Responsive web interface with a pastel colour theme.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Frontend structure |
| CSS3 | User interface styling |
| JavaScript | Interactive payment operations |
| SQLite | Database management |
| Werkzeug | Password hashing and verification |
| Flask-WTF | CSRF protection |
| Git and GitHub | Version control |
| VS Code | Development environment |

## Application Workflow

1. The user creates an account using their name, mobile number and password.
2. The system generates a unique UPI ID and initializes the wallet with ₹10,000 in simulated money.
3. The user logs in using their registered mobile number and password.
4. The dashboard displays the available balance, UPI ID and transaction history.
5. The user selects a payment method: mobile number or UPI ID.
6. The system verifies the receiver's account.
7. The user enters the payment amount and confirms their password.
8. The system validates the credentials and available balance.
9. The amount is deducted from the sender and credited to the receiver.
10. The transaction is recorded in the database.

## Database Design

The application uses SQLite with five relational tables.

| Table | Description |
|---|---|
| Users | Stores user details and hashed passwords |
| Banks | Stores simulated bank information |
| Accounts | Stores individual wallet balances |
| UPI_IDs | Maps unique UPI IDs to accounts |
| Transactions | Records payment transfers and wallet top-ups |

The database uses primary keys, foreign keys, unique constraints and SQL joins to maintain data consistency.

## Database Transaction Management

PayFlow uses database transactions to maintain consistency during money transfers.

- BEGIN: Starts the database transaction.
- COMMIT: Saves successful balance updates and transaction records.
- ROLLBACK: Reverts changes when a payment fails.

This ensures that the sender's balance is not deducted without successfully crediting the receiver.

## Project Structure

```text
UPI-Payment-Simulator/
├── app.py
├── main.py
├── database.py
├── models.py
├── algorithms.py
├── payment_queue.py
├── payment_service.py
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── payment.html
│   └── success.html
├── static/
│   └── style.css
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── data/
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/UPI-Payment-Simulator.git
cd UPI-Payment-Simulator
```

Replace YOUR_USERNAME with the repository owner's GitHub username.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize the database

```bash
python database.py
```

### 4. Run the application

```bash
python app.py
```

### 5. Open the application

Open the following URL in your web browser:

http://127.0.0.1:5000

## How to Test a Payment

Create two fictional user accounts in the application.

| Details | User A | User B |
|---|---|---|
| Name | Demo User A | Demo User B |
| Mobile Number | 9000000001 | 9000000002 |
| Initial Balance | ₹10,000 | ₹10,000 |
| UPI ID | 9000000001@payflow | 9000000002@payflow |

Log in as User A and transfer ₹500 to User B using their registered mobile number or UPI ID.

After a successful transaction:

- User A balance: ₹9,500.
- User B balance: ₹10,500.
- Both accounts display the corresponding transaction in their history.

## Security Features

- Hashed password storage.
- Password verification before payments.
- CSRF protection.
- Session-based access control.
- Parameterized SQL queries.
- Duplicate mobile number prevention.
- Invalid amount validation.
- Insufficient balance prevention.
- Atomic database transactions.

## Computer Science Concepts

- Functions and conditional statements.
- Loops and menu-driven programming.
- JSON file handling in the standalone prototype.
- Relational database management.
- SQL joins and constraints.
- Database normalization.
- Transaction management.
- Client-server architecture.
- User authentication.

## Future Enhancements

- Queue-based payment request processing.
- Merge sort for transaction history.
- Object-oriented payment service architecture.
- Multithreading and synchronization.
- QR code-based payments.
- Transaction search and filtering.
- Downloadable transaction receipts.
- Monthly spending analytics.
- Separate payment PIN authentication.
- OTP-based verification.
- Dark mode support.

## Project Objectives

The primary objective of PayFlow is to understand the working principles of digital payment applications by implementing frontend development, backend programming, database operations and authentication mechanisms in a single integrated project.

## Disclaimer

This application is developed exclusively for educational and demonstration purposes. It does not connect to real banks, UPI networks or payment gateways. All balances and transactions are simulated. Users should only use fictional account information and demo passwords.