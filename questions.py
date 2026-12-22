"""内置 Python 学习题库：output（选输出）/ fill（填空）/ read（阅读讲解）"""

MODE_NAMES = {
    "output": "看代码选输出",
    "fill": "填空补全",
    "read": "阅读学习",
}

QUESTIONS = [
    # ---------- 看代码选输出 ----------
    {
        "id": "out_01",
        "mode": "output",
        "topic": "变量与运算",
        "code": "a = 3\nb = 4\nprint(a * b)",
        "options": ["7", "12", "34", "报错"],
        "answer": 1,
        "explain": "`*` 是乘法：3 × 4 = 12。",
    },
    {
        "id": "out_02",
        "mode": "output",
        "topic": "字符串",
        "code": 's = "py"\nprint(s * 2)',
        "options": ["pypy", "py2", "p y", "报错"],
        "answer": 0,
        "explain": '字符串乘以整数表示重复拼接，"py" 重复 2 次得到 pypy。',
    },
    {
        "id": "out_03",
        "mode": "output",
        "topic": "列表索引",
        "code": "nums = [10, 20, 30, 40]\nprint(nums[1] + nums[-1])",
        "options": ["30", "50", "60", "IndexError"],
        "answer": 2,
        "explain": "索引从 0 开始，nums[1] = 20；nums[-1] 取最后一个 40，20 + 40 = 60。",
    },
    {
        "id": "out_04",
        "mode": "output",
        "topic": "for 循环",
        "code": "total = 0\nfor i in range(1, 4):\n    total += i\nprint(total)",
        "options": ["3", "6", "10", "0"],
        "answer": 1,
        "explain": "range(1, 4) 是 1、2、3（不含 4），1 + 2 + 3 = 6。",
    },
    {
        "id": "out_05",
        "mode": "output",
        "topic": "函数默认参数",
        "code": 'def greet(name, word="Hi"):\n    return f"{word}, {name}!"\n\nprint(greet("Ann"))',
        "options": ["Hi, Ann!", "Hi, name!", "Ann, Hi!", "TypeError"],
        "answer": 0,
        "explain": 'word 使用默认值 "Hi"，f-string 拼出 Hi, Ann!。',
    },
    {
        "id": "out_06",
        "mode": "output",
        "topic": "整除与取余",
        "code": "print(5 // 2, 5 % 2)",
        "options": ["2 1", "2.5 1", "2 0", "1 2"],
        "answer": 0,
        "explain": "`//` 整除得 2，`%` 取余得 1。",
    },
    {
        "id": "out_07",
        "mode": "output",
        "topic": "字典 get",
        "code": 'd = {"a": 1, "b": 2}\nd["a"] = d.get("a", 0) + 10\nprint(d["a"])',
        "options": ["1", "10", "11", "KeyError"],
        "answer": 2,
        "explain": 'd.get("a", 0) 得到 1，加 10 得 11，再写回 d["a"]。',
    },
    {
        "id": "out_08",
        "mode": "output",
        "topic": "列表方法",
        "code": "xs = [3, 1, 2]\nxs.sort()\nxs.append(0)\nprint(xs)",
        "options": ["[0, 1, 2, 3]", "[1, 2, 3, 0]", "[3, 1, 2, 0]", "[1, 2, 3]"],
        "answer": 1,
        "explain": "sort() 原地升序变成 [1, 2, 3]，append(0) 在末尾追加 0。",
    },
    {
        "id": "out_09",
        "mode": "output",
        "topic": "列表推导式",
        "code": "print([x * 2 for x in range(3)])",
        "options": ["[0, 2, 4]", "[2, 4, 6]", "[0, 1, 2]", "[0, 2, 4, 6]"],
        "answer": 0,
        "explain": "range(3) 是 0、1、2，各自乘 2 得到 [0, 2, 4]。",
    },
    # ---------- 填空补全 ----------
    {
        "id": "fill_01",
        "mode": "fill",
        "topic": "range",
        "code": "for i in range(____):\n    print(i)\n# 输出：0 1 2 3 4",
        "answers": ["5"],
        "hint": "range(n) 会从 0 数到 n-1",
        "explain": "要输出 0~4 共 5 个数，所以填 5。",
    },
    {
        "id": "fill_02",
        "mode": "fill",
        "topic": "函数返回值",
        "code": "def add(a, b):\n    ____ a + b\n\nprint(add(2, 3))  # 输出 5",
        "answers": ["return"],
        "hint": "函数要把结果交出去，需要哪个关键字？",
        "explain": "函数用 return 返回结果，否则 print 得到 None。",
    },
    {
        "id": "fill_03",
        "mode": "fill",
        "topic": "列表方法",
        "code": 'fruits = ["apple", "banana"]\nfruits.____("orange")\nprint(fruits)  # 输出 [\'apple\', \'banana\', \'orange\']',
        "answers": ["append"],
        "hint": "在列表末尾添加元素的方法",
        "explain": "append() 在列表末尾添加元素。",
    },
    {
        "id": "fill_04",
        "mode": "fill",
        "topic": "字符串 join",
        "code": 'print("-".____(["a", "b", "c"]))  # 输出 a-b-c',
        "answers": ["join"],
        "hint": "用分隔符把字符串列表拼起来",
        "explain": '"分隔符".join(列表) 会把列表中的字符串用分隔符连接。',
    },
    {
        "id": "fill_05",
        "mode": "fill",
        "topic": "条件判断",
        "code": 'n = 7\nif n % 2 == ____:\n    print("偶数")\nelse:\n    print("奇数")',
        "answers": ["0"],
        "hint": "偶数除以 2 的余数是多少？",
        "explain": "偶数除以 2 余数为 0。",
    },
    {
        "id": "fill_06",
        "mode": "fill",
        "topic": "字典取值",
        "code": 'd = {"name": "Tom"}\nprint(d.____("name"))  # 输出 Tom',
        "answers": ["get"],
        "hint": "按键取值、键不存在也不报错的方法",
        "explain": 'get(key) 根据键取值，键不存在时返回 None 而不是报错。',
    },
    {
        "id": "fill_07",
        "mode": "fill",
        "topic": "长度",
        "code": 's = "python"\nprint(____(s))  # 输出 6',
        "answers": ["len"],
        "hint": "求长度/元素个数的内置函数",
        "explain": "len() 返回字符串、列表等对象的长度。",
    },
    {
        "id": "fill_08",
        "mode": "fill",
        "topic": "异常处理",
        "code": 'try:\n    1 / 0\nexcept ____Error:\n    print("不能除以零")',
        "answers": ["ZeroDivision"],
        "hint": "除以零对应的异常名",
        "explain": "除以零抛出 ZeroDivisionError，except 里写 ZeroDivisionError。",
    },
    # ---------- 阅读学习 ----------
    {
        "id": "read_01",
        "mode": "read",
        "topic": "变量与输出",
        "code": 'name = "小明"\nage = 18\nprint(f"我是{name}，今年{age}岁")',
        "steps": [
            {"title": "第 1 行", "text": '把字符串 "小明" 赋值给变量 name。'},
            {"title": "第 2 行", "text": "把整数 18 赋值给变量 age。"},
            {"title": "第 3 行", "text": "f-string 用 {} 把变量值嵌进字符串，输出：我是小明，今年18岁。"},
        ],
    },
    {
        "id": "read_02",
        "mode": "read",
        "topic": "for 循环",
        "code": "fruits = ['apple', 'banana', 'orange']\nfor i, fruit in enumerate(fruits):\n    print(i, fruit)",
        "steps": [
            {"title": "第 1 行", "text": "创建一个包含 3 个字符串的列表 fruits。"},
            {"title": "第 2 行", "text": "enumerate(fruits) 同时给出下标和元素，i 是下标，fruit 是元素。"},
            {"title": "第 3 行", "text": "每轮循环打印下标和水果名，输出 0 apple / 1 banana / 2 orange。"},
        ],
    },
    {
        "id": "read_03",
        "mode": "read",
        "topic": "if 条件判断",
        "code": "score = 75\nif score >= 60:\n    print('及格')\nelse:\n    print('不及格')",
        "steps": [
            {"title": "第 1 行", "text": "定义变量 score，值为 75。"},
            {"title": "第 2 行", "text": "判断 score >= 60 是否成立；75 >= 60 为 True。"},
            {"title": "第 3-5 行", "text": "条件成立就执行 print('及格')，跳过 else 分支。"},
        ],
    },
    {
        "id": "read_04",
        "mode": "read",
        "topic": "函数",
        "code": "def square(n):\n    return n * n\n\nprint(square(5))",
        "steps": [
            {"title": "第 1-2 行", "text": "定义函数 square，接收参数 n，返回 n 的平方。"},
            {"title": "第 4 行", "text": "调用 square(5)，n=5，返回 25，再交给 print 输出。"},
        ],
    },
    {
        "id": "read_05",
        "mode": "read",
        "topic": "列表",
        "code": "nums = [1, 2, 3]\nnums.append(4)\nprint(nums[0], nums[-1])",
        "steps": [
            {"title": "第 1 行", "text": "创建列表 nums，初始元素 1、2、3。"},
            {"title": "第 2 行", "text": "append(4) 在列表末尾追加元素 4，列表变为 [1, 2, 3, 4]。"},
            {"title": "第 3 行", "text": "nums[0] 是第一个元素 1，nums[-1] 是最后一个元素 4，输出：1 4。"},
        ],
    },
    {
        "id": "read_06",
        "mode": "read",
        "topic": "字典",
        "code": "info = {'name': 'Tom', 'age': 20}\nprint(info['name'])\nprint(info.get('city', '未知'))",
        "steps": [
            {"title": "第 1 行", "text": "创建字典 info，键 name 对应 Tom，键 age 对应 20。"},
            {"title": "第 2 行", "text": "用 info['name'] 按键取值，输出 Tom。"},
            {"title": "第 3 行", "text": "get('city', '未知') 在键不存在时返回默认值 '未知'，不会报错。"},
        ],
    },
    {
        "id": "read_07",
        "mode": "read",
        "topic": "while 循环",
        "code": "n = 3\nwhile n > 0:\n    print(n)\n    n -= 1\nprint('发射!')",
        "steps": [
            {"title": "第 1 行", "text": "n 初始为 3。"},
            {"title": "第 2-4 行", "text": "只要 n > 0 就重复打印 n，并把 n 减 1；依次输出 3、2、1。"},
            {"title": "第 5 行", "text": "循环结束后执行 print('发射!')。"},
        ],
    },
    {
        "id": "read_08",
        "mode": "read",
        "topic": "异常处理",
        "code": "try:\n    num = int('abc')\nexcept ValueError:\n    print('转换失败')",
        "steps": [
            {"title": "第 1-2 行", "text": "try 块里尝试把 'abc' 转成整数，会抛出 ValueError。"},
            {"title": "第 3-4 行", "text": "except ValueError 捕获这个异常，执行 print('转换失败')，程序不会崩溃。"},
        ],
    },
]


def by_mode(mode):
    return [q for q in QUESTIONS if q["mode"] == mode]


def find(qid):
    for q in QUESTIONS:
        if q["id"] == qid:
            return q
    return None
