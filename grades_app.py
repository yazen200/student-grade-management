import json
from pathlib import Path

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


def input_single_student() -> tuple[str, dict] | None:
    sid = input("请输入学号: ").strip()
    if not sid:
        print("学号不能为空，已跳过。\n")
        return None

    name = input("请输入姓名: ").strip()
    if not name:
        print("姓名不能为空，已跳过。\n")
        return None

    try:
        midterm = float(input("请输入期中考试成绩: ").strip())
        final = float(input("请输入期末考试成绩: ").strip())
        homework = float(input("请输入平时作业成绩: ").strip())
        lab = float(input("请输入实验课成绩: ").strip())
    except ValueError:
        print("成绩必须是数字，已跳过该学生。\n")
        return None

    return sid, {
        "name": name,
        "midterm": midterm,
        "final": final,
        "homework": homework,
        "lab": lab,
    }


def batch_add_students(students: dict[str, dict]) -> None:
    try:
        count = int(input("请输入要录入的学生人数: ").strip())
        if count <= 0:
            print("人数必须大于 0。\n")
            return
    except ValueError:
        print("请输入有效的整数。\n")
        return

    added = 0
    for i in range(1, count + 1):
        print(f"\n--- 录入第 {i} / {count} 名学生 ---")
        record = input_single_student()
        if record:
            sid, data = record
            students[sid] = data
            added += 1

    save_students(students)
    print(f"\n已成功保存 {added} 名学生的数据。\n")


def show_student(students: dict[str, dict], student_id: str) -> None:
    student = students.get(student_id.strip())
    if not student:
        print("未找到该学号，请重新输入。\n")
        return

    total = calc_total(student)
    status = "及格" if total >= PASS_SCORE else "不及格"

    print("\n==============================")
    print(f"学号: {student_id.strip()}")
    print(f"姓名: {student['name']}")
    print("------------------------------")
    print(f"1. 期中考试 (20%): {student['midterm']}")
    print(f"2. 期末考试 (40%): {student['final']}")
    print(f"3. 平时作业 (20%): {student['homework']}")
    print(f"4. 实验课   (20%): {student['lab']}")
    print("------------------------------")
    print(f"5. 总成绩: {total} ({status})")
    print("==============================\n")


def show_averages(students: dict[str, dict]) -> None:
    if not students:
        print("\n当前没有任何学生数据，请先由教师录入。\n")
        return

    totals = [calc_total(s) for s in students.values()]
    passed = [t for t in totals if t >= PASS_SCORE]
    failed = [t for t in totals if t < PASS_SCORE]

    avg_all = round(sum(totals) / len(totals), 2)
    avg_pass = round(sum(passed) / len(passed), 2) if passed else 0.0
    avg_fail = round(sum(failed) / len(failed), 2) if failed else 0.0

    print("\n------------------------------")
    print(f"学生人数: {len(totals)}")
    print(f"平均成绩: {avg_all}")
    print(f"及格平均分: {avg_pass}")
    print(f"不及格平均分: {avg_fail}")
    print("------------------------------\n")


def teacher_menu(students: dict[str, dict]) -> None:
    while True:
        print("\n=== 教师端界面 ===")
        print("1. 批量录入学生名单及成绩 (指定人数)")
        print("2. 添加或修改单名学生成绩")
        print("3. 按学号查询学生成绩")
        print("4. 查看平均成绩 / 及格平均分 / 不及格平均分")
        print("5. 返回登录身份选择")
        choice = input("请选择 (1/2/3/4/5): ").strip()

        if not choice:
            continue
        if choice == "1":
            batch_add_students(students)
        elif choice == "2":
            record = input_single_student()
            if record:
                sid, data = record
                students[sid] = data
                save_students(students)
                print("已保存学生信息！\n")
        elif choice == "3":
            sid = input("请输入学号: ").strip()
            show_student(students, sid)
        elif choice == "4":
            show_averages(students)
        elif choice == "5":
            break
        else:
            print("请输入 1 至 5 之间的数字。\n")


def student_menu(students: dict[str, dict]) -> None:
    while True:
        print("\n=== 学生端查询 ===")
        sid = input("请输入学号 (输入 q 返回): ").strip()
        if not sid:
            continue
        if sid.lower() == "q":
            break
        show_student(students, sid)


def main() -> None:
    students = load_students()
    while True:
        print("\n=== 登录身份选择 ===")
        print("1. 教师 (老师)")
        print("2. 学生 (同学)")
        print("3. 退出系统")
        role = input("请选择身份 (1/2/3): ").strip()

        if not role:
            continue
        if role == "1":
            teacher_menu(students)
        elif role == "2":
            student_menu(students)
        elif role == "3":
            print("再见！")
            break
        else:
            print("请输入 1、2 或 3。\n")


if __name__ == "__main__":
    main()