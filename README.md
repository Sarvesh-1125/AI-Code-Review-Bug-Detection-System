# AI Code Review & Bug Detection System

A FastAPI developer tool that reviews Python code using AST analysis.

### Features
- Syntax-error reporting
- Risky `eval()` detection
- Bare `except:` detection
- `== None` recommendation
- Basic control-flow complexity
- Browser interface

### Run
```bash
pip install -r requirements.txt
uvicorn app:app --reload
```
Open `http://127.0.0.1:8000`.

### Future scope
Connect an LLM for natural-language explanations, GitHub repository scanning and automatic unit-test generation.
