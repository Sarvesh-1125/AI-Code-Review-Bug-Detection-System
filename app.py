from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import ast

app = FastAPI(title="AI Code Review System")

PAGE = """<!doctype html><html><head><title>AI Code Review</title>
<style>
body{font-family:Arial;max-width:1000px;margin:40px auto;padding:0 20px;background:#f5f7fb;color:#172033}
textarea{width:100%;height:330px;padding:14px;border:1px solid #ccd3df;border-radius:10px;font-family:monospace}
button{margin-top:12px;padding:12px 20px;border:0;border-radius:8px;background:#172033;color:white;cursor:pointer}
.card{background:white;padding:20px;margin-top:20px;border-radius:12px;box-shadow:0 2px 12px #0001}
.bad{color:#b42318}.good{color:#067647}pre{white-space:pre-wrap;background:#f1f3f6;padding:15px;border-radius:8px}
</style></head><body>
<h1>AI Code Review & Bug Detection</h1>
<p>Paste Python code to inspect syntax, risky patterns and basic complexity.</p>
<form method="post"><textarea name="code" placeholder="Paste Python code here...">{code}</textarea><br>
<button>Review Code</button></form>{result}</body></html>"""

def review(code):
    if not code.strip():
        return "<div class='card'>Enter some Python code.</div>"
    try:
        tree=ast.parse(code)
    except SyntaxError as e:
        return f"<div class='card'><h2>Syntax Error</h2><p class='bad'>Line {e.lineno}: {e.msg}</p></div>"

    findings=[]
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for op in node.ops:
                if isinstance(op, ast.Eq) and isinstance(node.left, ast.Constant) and node.left.value is None:
                    findings.append("Use `is None` instead of `== None`.")
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append("Avoid bare `except:`; catch a specific exception.")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "eval":
            findings.append("Avoid `eval()` with untrusted input.")
    complexity=sum(isinstance(n,(ast.If,ast.For,ast.While,ast.Try,ast.With,ast.BoolOp)) for n in ast.walk(tree))
    lines=code.count("\\n")+1
    findings.append(f"Estimated control-flow complexity: {complexity}")
    findings_html="".join(f"<li>{x}</li>" for x in findings)
    return f"<div class='card'><h2>Review</h2><p class='good'>✓ Syntax is valid</p><h3>Findings</h3><ul>{findings_html}</ul><p>Lines: {lines}</p></div>"

@app.get("/",response_class=HTMLResponse)
def home():
    return PAGE.format(code="",result="")

@app.post("/",response_class=HTMLResponse)
def run(code:str=Form(...)):
    safe=code.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    return PAGE.format(code=safe,result=review(code))
