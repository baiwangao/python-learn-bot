"""把用户发来的 Python 代码转换成练习题（选输出 / 填空 / 阅读讲解）"""
import ast
import os
import random
import re
import subprocess
import sys
import tempfile


def strip_fences(text):
    """去掉 Markdown 代码块包裹，返回纯代码"""
    text = text.strip()
    m = re.search(r"```(?:python|py)?\s*\n?(.*?)```", text, re.S)
    if m:
        return m.group(1).strip("\n")
    lines = text.splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip("\n")


def looks_like_code(text):
    t = text.strip()
    if "```" in t:
        return True
    if "\n" in t:
        return True
    if re.search(r"\b(def|class|import|for|while|if|print|return)\b", t):
        return True
    if re.search(r"[A-Za-z_]\w*\s*=\s*[^=]", t):
        return True
    return False


def run_code(code, timeout=3):
    """在隔离模式子进程中运行代码，返回 (returncode, stdout, stderr)"""
    try:
        with tempfile.TemporaryDirectory() as td:
            env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8"}
            p = subprocess.run(
                [sys.executable, "-I", "-"],
                input=code,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=td,
                env=env,
            )
            return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return None, "", "运行超时"
    except Exception as e:
        return None, "", str(e)


def _num_distractors(correct):
    out = []
    s = correct.strip()
    if re.fullmatch(r"-?\d+", s):
        n = int(s)
        out = [str(n + 1), str(n - 1), str(n * 2), str(n + 2)]
    elif re.fullmatch(r"-?\d+\.\d+", s):
        f = float(s)
        out = [str(f + 1), str(f - 1), str(f * 2)]
    return out


def make_output_question(code, stdout):
    correct = stdout.rstrip("\n")
    if not correct:
        correct = "（无输出）"
    lines = correct.split("\n")
    cands = []
    if len(lines) > 1:
        cands += ["\n".join(reversed(lines)), lines[0], "\n".join(lines[:-1])]
    cands += _num_distractors(correct)
    if "True" in correct:
        cands.append(correct.replace("True", "False"))
    if "False" in correct:
        cands.append(correct.replace("False", "True"))
    if re.fullmatch(r"-?\d+", correct.strip()):
        pass
    elif correct.isalpha():
        cands += [correct.upper() if correct != correct.upper() else correct.lower(), correct + correct]
    cands += ["（无输出）", "None", "报错", "0", "1"]
    opts = []
    for c in cands:
        if c != correct and c not in opts and c.strip():
            opts.append(c)
        if len(opts) == 3:
            break
    options = [correct] + opts
    random.shuffle(options)
    return {
        "mode": "output",
        "topic": "自定义代码",
        "code": code,
        "options": options,
        "answer": options.index(correct),
        "explain": f"代码运行后输出：\n{correct}",
    }


FILL_TOKENS = ["range", "len", "print", "int", "str", "return", "def", "for", "while", "if", "else", "append", "get", "sum"]


def make_fill_question(code):
    lines = code.splitlines()
    # 优先挖数字字面量
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = re.search(r"(?<![\w.])(\d+)(?![\w.])", line)
        if m:
            token = m.group(1)
            blanked = line[: m.start()] + "____" + line[m.end():]
            new_code = "\n".join(lines[:idx] + [blanked] + lines[idx + 1:])
            return {
                "mode": "fill",
                "topic": "自定义代码",
                "code": new_code,
                "answers": [token],
                "hint": "把空格处补全，让它和原代码一致",
                "explain": f"原代码第 {idx + 1} 行是：{stripped}",
            }
    # 再挖关键字/内置函数
    for idx, line in enumerate(lines):
        for tok in FILL_TOKENS:
            m = re.search(r"\b" + tok + r"\b", line)
            if m:
                blanked = line[: m.start()] + "____" + line[m.end():]
                new_code = "\n".join(lines[:idx] + [blanked] + lines[idx + 1:])
                return {
                    "mode": "fill",
                    "topic": "自定义代码",
                    "code": new_code,
                    "answers": [tok],
                    "hint": "根据上下文补全缺失的关键字/函数名",
                    "explain": f"原代码第 {idx + 1} 行是：{stripped}",
                }
    return None


def _line_range(node):
    start = node.lineno
    end = getattr(node, "end_lineno", start)
    return f"第 {start} 行" if start == end else f"第 {start}-{end} 行"


def _describe_node(node):
    title = _line_range(node)
    try:
        src = ast.unparse(node)
    except Exception:
        src = ""
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return title, f"导入模块：{src}"
    if isinstance(node, ast.Assign):
        targets = "、".join(ast.unparse(t) for t in node.targets)
        return title, f"计算 {ast.unparse(node.value)}，并把结果赋值给 {targets}。"
    if isinstance(node, ast.AugAssign):
        return title, f"把 {ast.unparse(node.target)} {type(node.op).__name__} {ast.unparse(node.value)}，即更新变量。"
    if isinstance(node, ast.For):
        return title, f"for 循环：遍历 {ast.unparse(node.iter)}，每次把元素赋给 {ast.unparse(node.target)}，然后执行循环体。"
    if isinstance(node, ast.While):
        return title, f"while 循环：只要 {ast.unparse(node.test)} 为 True 就重复执行循环体。"
    if isinstance(node, ast.If):
        return title, f"条件判断：如果 {ast.unparse(node.test)} 为 True，执行 if 分支；否则执行 else 分支（如果有）。"
    if isinstance(node, ast.FunctionDef):
        args = ", ".join(a.arg for a in node.args.args)
        return title, f"定义函数 {node.name}({args})，函数体共 {len(node.body)} 条语句。"
    if isinstance(node, ast.ClassDef):
        return title, f"定义类 {node.name}。"
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
        return title, f"调用函数：{src}"
    if isinstance(node, ast.Return):
        return title, f"返回结果：{src or 'return'}"
    if isinstance(node, ast.Try):
        return title, "try/except 异常处理：尝试执行 try 中的代码，出错时进入 except 分支。"
    if isinstance(node, ast.With):
        return title, f"with 语句：{src}"
    if isinstance(node, ast.Expr):
        return title, f"执行表达式：{src}"
    return title, f"执行语句：{src}"


def make_read_question(code):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    steps = [{"title": "整体", "text": f"这段代码共 {len(code.splitlines())} 行，下面逐条语句来看。"}]
    for node in tree.body:
        title, text = _describe_node(node)
        steps.append({"title": title, "text": text})
    return {
        "mode": "read",
        "topic": "自定义代码",
        "code": code,
        "steps": steps,
    }


def analyze_code(raw_text):
    """返回 dict: {ok, code, error, output_error, questions: {mode: question}}"""
    code = strip_fences(raw_text)
    if not code.strip():
        return {"ok": False, "error": "没有识别到代码，请把 Python 代码发给我。"}
    try:
        ast.parse(code)
    except SyntaxError as e:
        return {
            "ok": False,
            "error": f"代码有语法错误：第 {e.lineno} 行 {e.msg}\n```python\n{code}\n```",
        }

    result = {"ok": True, "code": code, "error": "", "output_error": "", "questions": {}}
    rc, out, err = run_code(code)
    if rc == 0:
        result["questions"]["output"] = make_output_question(code, out)
    else:
        result["output_error"] = (err or "运行失败").strip().splitlines()[-1][:120]

    fill = make_fill_question(code)
    if fill:
        result["questions"]["fill"] = fill
    read = make_read_question(code)
    if read:
        result["questions"]["read"] = read
    return result
