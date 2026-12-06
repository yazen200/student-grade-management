import json
from pathlib import Path
from flask import Flask, request, url_for, render_template_string

app = Flask(__name__)

DATA_FILE = Path("students_data.json")

WEIGHTS = {
    "midterm": 0.20,   # 期中考试
    "final": 0.40,     # 期末考试
    "homework": 0.20,  # 平时作业
    "lab": 0.20,       # 实验课
}
PASS_SCORE = 60.0


def load_students() -> dict[str, dict]:
    if not DATA_FILE.exists():
        return {}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_students(students: dict[str, dict]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)


def calc_total(student: dict) -> float:
    total = (
        student["midterm"] * WEIGHTS["midterm"]
        + student["final"] * WEIGHTS["final"]
        + student["homework"] * WEIGHTS["homework"]
        + student["lab"] * WEIGHTS["lab"]
    )
    return round(total, 2)


def calc_stats(students: dict[str, dict]) -> dict:
    if not students:
        return {
            "count": 0,
            "avg_all": 0.0,
            "avg_pass": 0.0,
            "avg_fail": 0.0,
        }
    totals = [calc_total(s) for s in students.values()]
    passed = [t for t in totals if t >= PASS_SCORE]
    failed = [t for t in totals if t < PASS_SCORE]

    return {
        "count": len(totals),
        "avg_all": round(sum(totals) / len(totals), 2),
        "avg_pass": round(sum(passed) / len(passed), 2) if passed else 0.0,
        "avg_fail": round(sum(failed) / len(failed), 2) if failed else 0.0,
    }


BASE_STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  body {
    font-family: "Microsoft YaHei", "PingFang SC", Arial, sans-serif;
    background: #f2f4f8;
    margin: 0;
    padding: 16px;
    color: #1f2937;
  }
  .phone-card {
    max-width: 440px;
    margin: 0 auto;
    background: #ffffff;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
  }
  h1, h2 {
    margin-top: 0;
    font-size: 20px;
    text-align: center;
  }
  .btn {
    display: block;
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    margin-top: 10px;
    border: none;
    border-radius: 10px;
    background: #2563eb;
    color: #fff;
    font-size: 16px;
    text-align: center;
    text-decoration: none;
    cursor: pointer;
  }
  .btn-secondary {
    background: #6b7280;
  }
  input {
    width: 100%;
    box-sizing: border-box;
    padding: 10px 12px;
    margin: 6px 0 12px;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    font-size: 15px;
  }
  .box {
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 12px;
    margin-top: 12px;
  }
  .msg {
    background: #ecfdf5;
    color: #065f46;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 12px;
    text-align: center;
    font-size: 14px;
  }
  .err {
    background: #fef2f2;
    color: #991b1b;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 12px;
    text-align: center;
    font-size: 14px;
  }
</style>
"""

HOME_HTML = BASE_STYLE + """
<div class="phone-card">
  <h1>学生成绩管理系统</h1>
  <p style="text-align:center; color:#4b5563;">请选择登录身份</p>
  <a class="btn" href="{{ url_for('teacher') }}">教师端 (老师)</a>
  <a class="btn" style="background:#059669;" href="{{ url_for('student') }}">学生端 (同学)</a>
</div>
"""

TEACHER_HTML = BASE_STYLE + """
<div class="phone-card">
  <h2>教师端管理</h2>
  {% if msg %}<div class="msg">{{ msg }}</div>{% endif %}
  {% if err %}<div class="err">{{ err }}</div>{% endif %}

  <form method="post">
    <label>学号</label>
    <input type="text" name="sid" required placeholder="例如 2023001">

    <label>姓名</label>
    <input type="text" name="name" required placeholder="例如 张三">

    <label>期中考试 (20%)</label>
    <input type="number" step="0.01" name="midterm" required placeholder="0 - 100">

    <label>期末考试 (40%)</label>
    <input type="number" step="0.01" name="final" required placeholder="0 - 100">

    <label>平时作业 (20%)</label>
    <input type="number" step="0.01" name="homework" required placeholder="0 - 100">

    <label>实验课 (20%)</label>
    <input type="number" step="0.01" name="lab" required placeholder="0 - 100">

    <button class="btn" type="submit">保存学生成绩</button>
  </form>

  <div class="box">
    <strong>班级统计</strong>
    <p>学生人数: {{ stats.count }}</p>
    <p>平均成绩: {{ stats.avg_all }}</p>
    <p>及格平均分: {{ stats.avg_pass }}</p>
    <p>不及格平均分: {{ stats.avg_fail }}</p>
  </div>

  <a class="btn btn-secondary" href="{{ url_for('home') }}">返回身份选择</a>
</div>
"""

STUDENT_HTML = BASE_STYLE + """
<div class="phone-card">
  <h2>学生成绩查询</h2>
  <form method="get">
    <label>请输入学号</label>
    <input type="text" name="sid" value="{{ sid }}" required placeholder="例如 2023001">
    <button class="btn" style="background:#059669;" type="submit">查询成绩</button>
  </form>

  {% if not_found %}
    <div class="err" style="margin-top:12px;">未找到该学号，请重新输入。</div>
  {% endif %}

  {% if record %}
    <div class="box">
      <p><strong>学号:</strong> {{ sid }}</p>
      <p><strong>姓名:</strong> {{ record.name }}</p>
      <hr>
      <p>1. 期中考试 (20%): {{ record.midterm }}</p>
      <p>2. 期末考试 (40%): {{ record.final }}</p>
      <p>3. 平时作业 (20%): {{ record.homework }}</p>
      <p>4. 实验课 (20%): {{ record.lab }}</p>
      <hr>
      <p><strong>5. 总成绩: {{ total }} ({{ status }})</strong></p>
    </div>
  {% endif %}

  <a class="btn btn-secondary" href="{{ url_for('home') }}">返回身份选择</a>
</div>
"""


@app.route("/")
def home():
    return render_template_string(HOME_HTML)


@app.route("/teacher", methods=["GET", "POST"])
def teacher():
    students = load_students()
    msg = None
    err = None

    if request.method == "POST":
        sid = request.form.get("sid", "").strip()
        name = request.form.get("name", "").strip()
        try:
            midterm = float(request.form.get("midterm", ""))
            final = float(request.form.get("final", ""))
            homework = float(request.form.get("homework", ""))
            lab = float(request.form.get("lab", ""))
        except ValueError:
            err = "成绩必须是有效数字。"
            midterm = final = homework = lab = None

        if not err and sid and name:
            students[sid] = {
                "name": name,
                "midterm": midterm,
                "final": final,
                "homework": homework,
                "lab": lab,
            }
            save_students(students)
            msg = "已保存学生信息！"

    stats = calc_stats(students)
    return render_template_string(TEACHER_HTML, stats=stats, msg=msg, err=err)


@app.route("/student")
def student():
    students = load_students()
    sid = request.args.get("sid", "").strip()
    record = None
    total = None
    status = None
    not_found = False

    if sid:
        record = students.get(sid)
        if record:
            total = calc_total(record)
            status = "及格" if total >= PASS_SCORE else "不及格"
        else:
            not_found = True

    return render_template_string(
        STUDENT_HTML,
        sid=sid,
        record=record,
        total=total,
        status=status,
        not_found=not_found,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)