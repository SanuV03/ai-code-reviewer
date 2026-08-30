import json
from typing import List, Optional
from openai import AsyncOpenAI
from app.config import settings
from app.models.schemas import ReviewResponse, Issue, CodeMetrics

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.LLM_API_KEY)
        self.model = settings.LLM_MODEL

    async def review_code(
        self, 
        code: str, 
        language: str, 
        static_issues: Optional[List[Issue]] = None,
        rag_context: str = "",
        metrics: Optional[CodeMetrics] = None
    ) -> ReviewResponse:
        
        if not settings.LLM_API_KEY or settings.LLM_API_KEY == "sk-your-actual-api-key-here":
            raise ValueError("LLM_API_KEY is not set correctly in the .env file.")

        static_context_str = ""
        if static_issues:
            static_context_str = "Static Analysis Findings:\n"
            for i, issue in enumerate(static_issues):
                static_context_str += f"- [{issue.severity}] {issue.issue_title}: {issue.explanation}\n"
            static_context_str += "\n"

        rag_context_str = ""
        if rag_context:
            rag_context_str = f"Company Coding Guidelines to Enforce:\n{rag_context}\n\n"

        metrics_context_str = ""
        if metrics:
            metrics_context_str = f"Code Metrics (Address if overly complex):\n- Cyclomatic Complexity: {metrics.cyclomatic_complexity}\n- Max Function Length: {metrics.max_function_length}\n\n"

        system_prompt = """You are an expert AI Code Reviewer. 
Analyze the source code. Enforce the Company Coding Guidelines if provided. Factor in static analysis and code metrics.

You MUST return your response as a valid JSON object. 
The JSON object must contain a single key called "issues", which is a list of issue objects.
Each issue object must strictly adhere to the following keys and value types:
- "issue_title" (string)
- "category" (string): [Bug, Security, Code Smell, Performance, Maintainability]
- "severity" (string): [High, Medium, Low]
- "explanation" (string)
- "why_it_matters" (string)
- "suggested_fix" (string)
- "improved_code" (string or null)
- "confidence" (string): [High, Medium, Low]
"""

        user_prompt = f"Language: {language}\n\n{rag_context_str}{metrics_context_str}{static_context_str}Code to review:\n```\n{code}\n```"

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                max_tokens=1500
            )
            
            raw_content = response.choices[0].message.content
            parsed_content = json.loads(raw_content)
            
            # Attach the calculated metrics to the final response
            return ReviewResponse(issues=parsed_content.get("issues", []), metrics=metrics)
            
        except Exception as e:
            error_message = str(e)
            if "insufficient_quota" in error_message or "429" in error_message:
                print("WARNING: OpenAI Quota Exceeded. Returning mocked fallback.")
                mocked_issues = []
                if static_issues: mocked_issues.extend(static_issues)
                
                if metrics and metrics.cyclomatic_complexity > 5:
                    mocked_issues.append(Issue(
                        issue_title="[MOCKED AI] High Cyclomatic Complexity",
                        category="Maintainability", severity="Medium",
                        explanation=f"The code has a cyclomatic complexity of {metrics.cyclomatic_complexity}, indicating too many branching paths.",
                        why_it_matters="Complex code is hard to test and maintain.",
                        suggested_fix="Break down the function into smaller, modular parts.",
                        improved_code=None, confidence="High"
                    ))
                return ReviewResponse(issues=mocked_issues, metrics=metrics)
            
            raise Exception(f"LLM API Error: {error_message}")

llm_service = LLMService()