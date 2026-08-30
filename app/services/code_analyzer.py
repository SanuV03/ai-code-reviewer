import ast
import re
from typing import List, Tuple
from app.models.schemas import Issue, CodeMetrics

# --- 1. Base Interface ---
class BaseAnalyzer:
    """Interface that all language analyzers must implement."""
    def analyze(self, code: str) -> Tuple[List[Issue], CodeMetrics]:
        raise NotImplementedError("Subclasses must implement analyze()")


# --- 2. Python Analyzer (Using AST) ---
class PythonASTVisitor(ast.NodeVisitor):
    def __init__(self):
        self.issues: List[Issue] = []
        self.dangerous_functions = {'eval', 'exec', 'system', 'popen'}
        self.secret_keywords = {'password', 'secret', 'token', 'api_key', 'key'}

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id in self.dangerous_functions:
            self.issues.append(Issue(
                issue_title="Dangerous Function Call (Python)",
                category="Security", severity="High",
                explanation=f"The use of '{node.func.id}()' was detected.",
                why_it_matters="Executing arbitrary code opens the application to complete system compromise.",
                suggested_fix=f"Remove {node.func.id}(). Use safer alternatives.",
                improved_code=None, confidence="High"
            ))
        self.generic_visit(node)

    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                var_name = target.id.lower()
                if any(sec in var_name for sec in self.secret_keywords):
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        self.issues.append(Issue(
                            issue_title="Potential Hardcoded Secret",
                            category="Security", severity="High",
                            explanation=f"A string literal is assigned to a variable named '{target.id}'.",
                            why_it_matters="Hardcoded secrets can be easily extracted.",
                            suggested_fix="Use environment variables.",
                            improved_code=f"import os\n{target.id} = os.getenv('{target.id.upper()}')",
                            confidence="Medium"
                        ))
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.type is None or (isinstance(node.type, ast.Name) and node.type.id == 'Exception'):
            self.issues.append(Issue(
                issue_title="Broad Exception Handling",
                category="Code Smell", severity="Medium",
                explanation="A broad except clause is used.",
                why_it_matters="Catching all exceptions hides unexpected bugs.",
                suggested_fix="Catch specific exceptions.",
                improved_code="except SpecificException as e:\n    pass",
                confidence="High"
            ))
        self.generic_visit(node)

class MetricsVisitor(ast.NodeVisitor):
    def __init__(self):
        self.complexity = 1
        self.num_functions = 0
        self.max_length = 0

    def visit_FunctionDef(self, node):
        self.num_functions += 1
        if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
            length = node.end_lineno - node.lineno
            if length > self.max_length:
                self.max_length = length
        self.generic_visit(node)

    def visit_If(self, node): self.complexity += 1; self.generic_visit(node)
    def visit_For(self, node): self.complexity += 1; self.generic_visit(node)
    def visit_While(self, node): self.complexity += 1; self.generic_visit(node)
    def visit_ExceptHandler(self, node): self.complexity += 1; self.generic_visit(node)

class PythonAnalyzer(BaseAnalyzer):
    def analyze(self, code: str) -> Tuple[List[Issue], CodeMetrics]:
        try:
            tree = ast.parse(code)
            issue_visitor = PythonASTVisitor()
            issue_visitor.visit(tree)
            
            metrics_visitor = MetricsVisitor()
            metrics_visitor.visit(tree)
            
            metrics = CodeMetrics(
                cyclomatic_complexity=metrics_visitor.complexity,
                num_functions=metrics_visitor.num_functions,
                max_function_length=metrics_visitor.max_length
            )
            return issue_visitor.issues, metrics
        except SyntaxError as e:
            return [Issue(
                issue_title="Syntax Error", category="Bug", severity="High",
                explanation=f"Syntax error: {str(e)}", why_it_matters="Code cannot run.",
                suggested_fix="Fix the Python syntax.", improved_code=None, confidence="High"
            )], CodeMetrics()
        except Exception:
            return [], CodeMetrics()


# --- 3. JavaScript Analyzer (Regex-based Proof of Concept) ---
class JavaScriptAnalyzer(BaseAnalyzer):
    def analyze(self, code: str) -> Tuple[List[Issue], CodeMetrics]:
        issues = []
        
        # Security: Check for JS eval()
        if re.search(r'\beval\s*\(', code):
            issues.append(Issue(
                issue_title="Dangerous Function Call (JS)",
                category="Security", severity="High",
                explanation="The use of 'eval()' was detected in JavaScript.",
                why_it_matters="Executing arbitrary code in JS leads to XSS or system compromise.",
                suggested_fix="Remove eval(). Use safer alternatives like JSON.parse().",
                improved_code=None, confidence="High"
            ))
            
        # Code Smell: Check for leftover console.log
        if re.search(r'\bconsole\.log\s*\(', code):
            issues.append(Issue(
                issue_title="Leftover Debug Code",
                category="Code Smell", severity="Low",
                explanation="console.log() found in source code.",
                why_it_matters="Debug logs can leak sensitive data to the browser console in production.",
                suggested_fix="Remove console logs before deploying.",
                improved_code=None, confidence="High"
            ))

        # Naive JS metrics calculation
        num_functions = len(re.findall(r'\bfunction\b|=>', code))
        complexity = 1 + len(re.findall(r'\bif\b|\bfor\b|\bwhile\b|\bcatch\b', code))

        metrics = CodeMetrics(
            cyclomatic_complexity=complexity,
            num_functions=num_functions,
            max_function_length=0 # Too complex to calculate safely with just Regex
        )
        return issues, metrics


# --- 4. The Factory ---
class CodeAnalyzerFactory:
    def __init__(self):
        # Register the available languages here
        self.analyzers = {
            'python': PythonAnalyzer(),
            'javascript': JavaScriptAnalyzer(),
            'js': JavaScriptAnalyzer()
        }

    def analyze(self, code: str, language: str) -> Tuple[List[Issue], CodeMetrics]:
        """Routes the code to the correct language-specific analyzer."""
        lang_key = language.lower()
        analyzer = self.analyzers.get(lang_key)
        
        if not analyzer:
            print(f"Warning: No static analyzer configured for '{language}'. Skipping static analysis.")
            return [], CodeMetrics()
            
        return analyzer.analyze(code)

# Singleton instance replaces the old static class
code_analyzer = CodeAnalyzerFactory()