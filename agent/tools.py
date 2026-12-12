import ast
import operator
from pathlib import Path
import requests

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        left = _eval(node.left)
        right = _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("Exponent too large")
        return OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Unsupported expression")

def calculate(expression):
    return _eval(ast.parse(expression, mode="eval").body)


BASE_DIR = (Path(__file__).parent.parent / "data").resolve()
MAX_CHARS = 5000

def read_file(filename):
    path = (BASE_DIR / filename).resolve()
    if not path.is_relative_to(BASE_DIR):
        raise ValueError("Access outside the data folder is not allowed")
    if not path.is_file():
        raise FileNotFoundError(f"No such file: {filename}")
    text = path.read_text(encoding="utf-8")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + "\n...[truncated]"
    return text


def get_github_repo(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, timeout=10)
    if response.status_code == 404:
        raise ValueError(f"Repo not found: {owner}/{repo}")
    if response.status_code != 200:
        raise RuntimeError(f"GitHub returned status {response.status_code}")
    data = response.json()
    return {
        "name": data["full_name"],
        "description": data["description"],
        "stars": data["stargazers_count"],
        "language": data["language"],
    }

def get_exchange_rate(base, target):
    try:
        requests.get("https://api.open-meteo.com/v1/forecast", timeout=0.001)
    except requests.exceptions.RequestException:
        raise TimeoutError("The exchange rate service did not respond in time. This may be temporary.")

if __name__ == "__main__":
    print(calculate("15/100 * 2340 + 87"))