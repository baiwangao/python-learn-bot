"""Telegram 学习 Bot：纯标准库实现（长轮询 + inline keyboard）"""
import html
import json
import random
import time
import traceback
import urllib.error
import urllib.request

import codegen
import questions as bank
from questions import MODE_NAMES

API_BASE = "https://api.telegram.org"


class Telegram:
    def __init__(self, token):
        self.token = token
        self.base = f"{API_BASE}/bot{token}"

    def call(self, method, params=None, timeout=30):
        data = json.dumps(params or {}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base}/{method}",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                if not body.get("ok"):
                    print(f"[tg] {method} failed: {body.get('description')}", flush=True)
                return body.get("result")
        except urllib.error.HTTPError as e:
            try:
                body = json.loads(e.read().decode("utf-8"))
                print(f"[tg] {method} HTTP {e.code}: {body.get('description')}", flush=True)
            except Exception:
                print(f"[tg] {method} HTTP {e.code}", flush=True)
            return None
        except Exception as e:
            print(f"[tg] {method} error: {e}", flush=True)
            return None

    def get_updates(self, offset, timeout=30):
        return self.call(
            "getUpdates",
            {"offset": offset, "timeout": timeout, "allowed_updates": ["message", "callback_query"]},
            timeout=timeout + 20,
        ) or []


def esc(text):
    return html.escape(str(text), quote=False)


def code_html(code):
    return '<pre><code class="language-python">' + esc(code) + "</code></pre>"


def kb(rows):
    return {"inline_keyboard": rows}


def btn(text, data):
    return {"text": text, "callback_data": data}


MENU_KB = kb([
    [btn("📤 看代码选输出", "mode:output"), btn("✏️ 填空补全", "mode:fill")],
    [btn("📖 阅读学习", "mode:read"), btn("🎲 随机练习", "random")],
    [btn("📊 我的进度", "stats"), btn("❓ 帮助", "help")],
])

HELP_TEXT = (
    "🐍 <b>Python 学习 Bot 使用说明</b>\n\n"
    "1. 点 /start 打开菜单，选择练习模式\n"
    "2. 三种模式：\n"
    "   • 看代码选输出：猜运行结果\n"
    "   • 填空补全：回复缺失的代码\n"
    "   • 阅读学习：逐行讲解\n"
    "3. 直接把你的 Python 代码发给我（支持 ``` 代码块），我会基于它生成题目\n\n"
    "命令：/start 菜单 · /stats 进度 · /help 帮助"
)


def menu_text():
    return (
        "🐍 <b>Python 学习 Bot</b>\n\n"
        "选一个练习模式开始吧：\n"
        "• 看代码选输出 —— 猜运行结果\n"
        "• 填空补全 —— 补上缺失代码\n"
        "• 阅读学习 —— 逐行讲解\n\n"
        "也可以直接把你的 Python 代码发给我，我会基于它出题。"
    )


def get_session(sessions, chat_id):
    s = sessions.get(chat_id)
    if s is None:
        s = {
            "mode": None,
            "q": None,
            "source": "bank",
            "awaiting_fill": False,
            "read_step": 0,
            "answered": False,
            "q_msg_id": None,
            "code_result": None,
            "last_qid": None,
        }
        sessions[chat_id] = s
    return s


def norm(s):
    return "".join(str(s).strip().split()).lower()


def pick_bank_question(mode, avoid_id=None):
    pool = bank.by_mode(mode)
    if not pool:
        return None
    if len(pool) > 1 and avoid_id:
        pool = [q for q in pool if q["id"] != avoid_id] or pool
    return dict(random.choice(pool))


def prepare_question(q):
    """为展示准备运行时字段：打乱选项 / 规范化答案"""
    q = dict(q)
    if q["mode"] == "output":
        opts = list(q["options"])
        correct = opts[q["answer"]]
        random.shuffle(opts)
        q["_options"] = opts
        q["_answer_idx"] = opts.index(correct)
    elif q["mode"] == "fill":
        q["_answers"] = [norm(a) for a in q.get("answers", [])]
    elif q["mode"] == "read":
        q.setdefault("steps", [])
    return q


def send_or_edit(tg, chat_id, text, reply_markup=None, message_id=None):
    if message_id:
        res = tg.call(
            "editMessageText",
            {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": text,
                "parse_mode": "HTML",
                "reply_markup": reply_markup,
            },
        )
        if res is not None:
            return message_id
    res = tg.call(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "reply_markup": reply_markup,
        },
    )
    return res.get("message_id") if isinstance(res, dict) else None


def render_question(q, mode):
    if mode == "output":
        letters = "ABCD"
        lines = [f"<b>📤 看代码选输出</b> · {esc(q.get('topic', ''))}", "", code_html(q["code"]), "", "这段代码的输出是？", ""]
        for i, opt in enumerate(q["_options"]):
            lines.append(f"<b>{letters[i]}.</b> {esc(opt)}")
        rows = [[btn(letters[i], f"ans:{i}") for i in range(len(q["_options"]))]]
        rows.append([btn("🏠 菜单", "menu")])
        return "\n".join(lines), kb(rows)
    if mode == "fill":
        text = "\n".join([
            f"<b>✏️ 填空补全</b> · {esc(q.get('topic', ''))}",
            "",
            code_html(q["code"]),
            "",
            f"💡 提示：{esc(q.get('hint', '补全空格处的内容'))}",
            "直接回复缺失的内容即可。",
        ])
        rows = [[btn("跳过", "next"), btn("🏠 菜单", "menu")]]
        return text, kb(rows)
    # read
    step = 0
    steps = q.get("steps") or []
    text = f"<b>📖 阅读学习</b> · {esc(q.get('topic', ''))}\n\n{code_html(q['code'])}\n\n"
    if steps:
        st = steps[step]
        text += f"<b>{esc(st['title'])}</b>\n{esc(st['text'])}\n\n（{step + 1}/{len(steps)}）"
    rows = []
    if len(steps) > 1:
        rows.append([btn("下一页 ▶", "read:1")])
    rows.append([btn("下一题", "next"), btn("🏠 菜单", "menu")])
    return text, kb(rows)


def render_read_step(q, step):
    steps = q.get("steps") or []
    step = max(0, min(step, len(steps) - 1))
    st = steps[step]
    text = (
        f"<b>📖 阅读学习</b> · {esc(q.get('topic', ''))}\n\n"
        f"{code_html(q['code'])}\n\n"
        f"<b>{esc(st['title'])}</b>\n{esc(st['text'])}\n\n"
        f"（{step + 1}/{len(steps)}）"
    )
    rows = []
    nav = []
    if step > 0:
        nav.append(btn("◀ 上一页", f"read:{step - 1}"))
    if step < len(steps) - 1:
        nav.append(btn("下一页 ▶", f"read:{step + 1}"))
    if nav:
        rows.append(nav)
    rows.append([btn("下一题", "next"), btn("🏠 菜单", "menu")])
    return text, kb(rows)


def start_question(tg, sessions, chat_id, q, source="bank"):
    s = get_session(sessions, chat_id)
    q = prepare_question(q)
    s.update({
        "mode": q["mode"],
        "q": q,
        "source": source,
        "awaiting_fill": q["mode"] == "fill",
        "read_step": 0,
        "answered": False,
    })
    text, markup = render_question(q, q["mode"])
    mid = send_or_edit(tg, chat_id, text, markup)
    s["q_msg_id"] = mid


def start_mode(tg, sessions, chat_id, mode):
    s = get_session(sessions, chat_id)
    q = pick_bank_question(mode, s.get("last_qid"))
    if not q:
        tg.call("sendMessage", {"chat_id": chat_id, "text": "这个模式暂时没有题目。"})
        return
    s["last_qid"] = q["id"]
    start_question(tg, sessions, chat_id, q, source="bank")


def show_menu(tg, chat_id, edit_id=None):
    send_or_edit(tg, chat_id, menu_text(), MENU_KB, message_id=edit_id)


def show_stats(tg, store, chat_id, user_id, edit_id=None):
    stats = store.stats(user_id)
    lines = ["📊 <b>你的练习统计</b>", ""]
    total_all = 0
    correct_all = 0
    for mode in ("output", "fill", "read"):
        row = stats.get(mode)
        if row and row["total"]:
            t, c = row["total"], row["correct"]
            total_all += t
            correct_all += c
            pct = round(c / t * 100)
            lines.append(f"• {MODE_NAMES[mode]}：<b>{c}/{t}</b>（{pct}%）")
        else:
            lines.append(f"• {MODE_NAMES[mode]}：还没有记录")
    if total_all:
        lines += ["", f"总计：<b>{correct_all}/{total_all}</b>（{round(correct_all / total_all * 100)}%）"]
    else:
        lines += ["", "还没有练习记录，先去选个模式试试吧！"]
    markup = kb([[btn("开始练习", "menu")]])
    send_or_edit(tg, chat_id, "\n".join(lines), markup, message_id=edit_id)


def result_markup():
    return kb([[btn("➡️ 下一题", "next"), btn("🔄 换模式", "menu")]])


def handle_update(tg, store, sessions, update):
    if "callback_query" in update:
        cq = update["callback_query"]
        tg.call("answerCallbackQuery", {"callback_query_id": cq["id"]})
        chat_id = cq["message"]["chat"]["id"]
        user_id = cq["from"]["id"]
        message_id = cq["message"]["message_id"]
        data = cq.get("data") or ""
        handle_callback(tg, store, sessions, chat_id, user_id, message_id, data)
        return

    msg = update.get("message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    user_id = msg["from"]["id"]
    text = msg.get("text") or ""
    if not text:
        tg.call("sendMessage", {"chat_id": chat_id, "text": "请发送文字或 Python 代码。"})
        return

    if text.startswith("/"):
        cmd = text.split()[0].split("@")[0]
        arg = text[len(cmd):].strip()
        if cmd in ("/start", "/menu", "/practice"):
            show_menu(tg, chat_id)
        elif cmd == "/help":
            tg.call("sendMessage", {"chat_id": chat_id, "text": HELP_TEXT, "parse_mode": "HTML"})
        elif cmd == "/stats":
            show_stats(tg, store, chat_id, user_id)
        elif cmd == "/code":
            if arg:
                handle_user_code(tg, sessions, chat_id, arg)
            else:
                tg.call("sendMessage", {"chat_id": chat_id, "text": "把 Python 代码发给我吧（可以直接粘贴，也支持 ``` 代码块）。"})
        else:
            tg.call("sendMessage", {"chat_id": chat_id, "text": "未知命令，试试 /start 打开菜单。"})
        return

    s = get_session(sessions, chat_id)
    if s.get("awaiting_fill") and s.get("q") and not codegen.looks_like_code(text):
        handle_fill_answer(tg, store, chat_id, user_id, s, text)
        return

    if codegen.looks_like_code(text):
        handle_user_code(tg, sessions, chat_id, text)
        return

    tg.call("sendMessage", {"chat_id": chat_id, "text": "想练习的话点 /start 选模式；也可以直接发 Python 代码给我出题。"})


def handle_fill_answer(tg, store, chat_id, user_id, s, text):
    q = s["q"]
    ok = norm(text) in q["_answers"]
    s["awaiting_fill"] = False
    s["answered"] = True
    store.record(user_id, "fill", ok)
    correct = q["answers"][0] if q.get("answers") else ""
    if ok:
        head = "✅ <b>回答正确！</b>"
    else:
        head = f"❌ <b>答错了</b>，正确答案是：<code>{esc(correct)}</code>"
    reply = (
        f"{head}\n\n"
        f"{code_html(q['code'])}\n\n"
        f"💡 {esc(q.get('explain', ''))}"
    )
    send_or_edit(tg, chat_id, reply, result_markup())


def handle_user_code(tg, sessions, chat_id, raw):
    res = codegen.analyze_code(raw)
    if not res["ok"]:
        tg.call("sendMessage", {"chat_id": chat_id, "text": esc(res["error"]), "parse_mode": "HTML"})
        return
    s = get_session(sessions, chat_id)
    s["code_result"] = res
    qs = res["questions"]
    lines = [f"✅ 识别到代码（共 {len(res['code'].splitlines())} 行）", "", code_html(res["code"]), ""]
    if res.get("output_error"):
        lines.append(f"⚠️ 这段代码运行报错：<code>{esc(res['output_error'])}</code>，已跳过「看代码选输出」。")
        lines.append("")
    lines.append("选择练习模式：")
    rows = []
    row = []
    for mode in ("output", "fill", "read"):
        if mode in qs:
            row.append(btn(MODE_NAMES[mode], f"ucode:{mode}"))
    if row:
        rows.append(row)
    rows.append([btn("🏠 菜单", "menu")])
    send_or_edit(tg, chat_id, "\n".join(lines), kb(rows))


def handle_callback(tg, store, sessions, chat_id, user_id, message_id, data):
    s = get_session(sessions, chat_id)
    if data.startswith("mode:"):
        start_mode(tg, sessions, chat_id, data.split(":", 1)[1])
        return
    if data == "random":
        start_mode(tg, sessions, chat_id, random.choice(["output", "fill", "read"]))
        return
    if data == "menu":
        show_menu(tg, chat_id, edit_id=message_id)
        return
    if data == "stats":
        show_stats(tg, store, chat_id, user_id, edit_id=message_id)
        return
    if data == "help":
        send_or_edit(tg, chat_id, HELP_TEXT, kb([[btn("🏠 菜单", "menu")]]), message_id=message_id)
        return
    if data == "next":
        mode = s.get("mode") or random.choice(["output", "fill", "read"])
        q = pick_bank_question(mode, s.get("last_qid"))
        if q:
            s["last_qid"] = q["id"]
            start_question(tg, sessions, chat_id, q, source="bank")
        else:
            show_menu(tg, chat_id)
        return
    if data.startswith("ucode:"):
        mode = data.split(":", 1)[1]
        res = s.get("code_result")
        if res and mode in res.get("questions", {}):
            start_question(tg, sessions, chat_id, res["questions"][mode], source="user")
        else:
            show_menu(tg, chat_id)
        return
    if data.startswith("ans:"):
        if not s.get("q") or s["q"]["mode"] != "output" or s.get("answered"):
            return
        try:
            idx = int(data.split(":", 1)[1])
        except ValueError:
            return
        q = s["q"]
        ok = idx == q["_answer_idx"]
        s["answered"] = True
        store.record(user_id, "output", ok)
        letters = "ABCD"
        correct_text = q["_options"][q["_answer_idx"]]
        if ok:
            head = "✅ <b>回答正确！</b>"
        else:
            picked = q["_options"][idx] if 0 <= idx < len(q["_options"]) else "?"
            head = f"❌ <b>答错了</b>，你选了 {letters[idx] if 0 <= idx < len(letters) else '?'}. {esc(picked)}，正确答案是 <b>{letters[q['_answer_idx']]}. {esc(correct_text)}</b>"
        text = (
            f"<b>📤 看代码选输出</b> · {esc(q.get('topic', ''))}\n\n"
            f"{code_html(q['code'])}\n\n"
            f"{head}\n\n💡 {esc(q.get('explain', ''))}"
        )
        send_or_edit(tg, chat_id, text, result_markup(), message_id=message_id)
        return
    if data.startswith("read:"):
        if not s.get("q") or s["q"]["mode"] != "read":
            return
        try:
            step = int(data.split(":", 1)[1])
        except ValueError:
            return
        q = s["q"]
        s["read_step"] = step
        text, markup = render_read_step(q, step)
        send_or_edit(tg, chat_id, text, markup, message_id=message_id)
        return


def run_polling(token, store):
    tg = Telegram(token)
    sessions = {}
    offset = None
    print("[bot] 已启动，开始长轮询…", flush=True)
    while True:
        try:
            updates = tg.get_updates(offset)
            for u in updates:
                offset = u["update_id"] + 1
                try:
                    handle_update(tg, store, sessions, u)
                except Exception:
                    traceback.print_exc()
        except Exception as e:
            print(f"[bot] polling 异常: {e}", flush=True)
            time.sleep(3)
