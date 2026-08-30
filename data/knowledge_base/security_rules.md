# Secure Coding Guidelines

## Hardcoded Secrets
Never hardcode sensitive information such as passwords, API keys, or tokens directly into the source code. These should be loaded from secure environment variables or a dedicated secrets manager. Hardcoded secrets are easily exposed through version control systems (like Git) and can lead to immediate system compromise.

## Arbitrary Code Execution
Avoid using dangerous functions that evaluate or execute arbitrary strings as code, such as `eval()`, `exec()`, or `os.system()` with untrusted input. These functions can allow an attacker to run malicious commands on the host server. Use safer parsing alternatives like `ast.literal_eval()` when you need to parse data structures from strings.

## SQL Injection
Do not use string formatting or concatenation to build SQL queries with user input. This makes the application vulnerable to SQL Injection, where an attacker can manipulate the query. Always use parameterized queries or an Object-Relational Mapper (ORM) to handle database interactions safely.