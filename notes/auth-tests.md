# Authentication Security Test Evidence

## Test 1 — Password Storage Check

Used the Flask shell to query the existing testadmin account.

Command:
from app.models import User
user = User.query.filter_by(username="testadmin").first()
print(user.id, user.username, user.password_hash)

Actual result:
4 testadmin scrypt:32768:8:1$[salt redacted]$[hash redacted]

The database stores a salted scrypt password hash instead of the plaintext password.

This verifies the stored format for this account, but does not prove every account is protected or that login verification works correctly.

## Test 2 — Wrong Password Login Attempt

Command:
curl -i -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testadmin","password":"DefinitelyWrong123!"}'

Actual HTTP response:
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.12.10
Date: Sat, 21 Nov 2026 15:46:24 GMT
Content-Type: application/json
Content-Length: 75
Connection: close

{"code":"INVALID_CREDENTIALS","message":"Incorrect username or password."}

The application rejected an incorrect password for an existing user and did not issue an access token.

This single test does not prove that every incorrect password is rejected or that the authentication system is free of vulnerabilities.
