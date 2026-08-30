# Python Best Practices

## Exception Handling
Avoid using broad exception clauses like `except Exception:` or a bare `except:`. This practice swallows all errors, including system exits and simple typos, making the application extremely difficult to debug. Always catch specific exceptions (e.g., `ValueError`, `KeyError`) that you explicitly know how to handle.

## Variable Naming
Use descriptive, snake_case variable names in Python. Avoid single-letter variables like `x`, `y`, or `temp` unless used as standard iterators in short loops. Descriptive names improve code readability and maintainability for the rest of the team.

## Function Size
Keep functions small and focused on a single responsibility (Single Responsibility Principle). If a function is longer than 30-40 lines or requires deep nesting (e.g., more than 3 levels of `if/else` or loops), it should be refactored into smaller, modular helper functions.