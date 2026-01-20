# Secure Web Login System 🔐

A secure web authentication system built using Flask that supports:

- User registration
- Login with OTP (Two-Factor Authentication)
- Email verification using Gmail SMTP
- Forgot password with email reset link
- Secure password hashing
- Session management

## Tech Stack
- Python (Flask)
- SQLite
- HTML/CSS
- Gmail SMTP
- bcrypt

## Security Features
- Password hashing
- OTP-based login
- Email verification
- Secure session handling
- Environment variables for secrets

## How to Run
1. Install dependencies  
2. Configure `.env` file  
3. Run `python app.py`  
4. Open browser at `http://127.0.0.1:5000`

> Note: `.env` and database files are ignored for security.
