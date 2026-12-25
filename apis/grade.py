# 文件功能：读取 Cookie 文件，获取学期成绩并返回 JSON。

import json
from pathlib import Path
from typing import Any

import requests

URL: str = (
    "https://jw.suat-sz.edu.cn/student/for-std/grade/sheet/info/1964"
    "?semester=&student=1964"
)
COOKIE_FILE: str = "cookies.txt"
HEADERS: dict[str, str] = {
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": (
        "https://jw.suat-sz.edu.cn/student/for-std/grade/sheet/"
        "semester-index/1964"
    ),
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
    ),
    "X-Requested-With": "XMLHttpRequest",
}


def get_grades(cookie_file: str = COOKIE_FILE) -> str:
    """获取学期成绩并返回 JSON 字符串。

    用法示例：
        from grade import get_grades

        output: str = get_grades("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        按学期分组的成绩 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    response: requests.Response = requests.get(URL, headers=headers, timeout=30)
    response.raise_for_status()
    data: dict[str, Any] = response.json()
    semesters: dict[str, list[dict[str, Any]]] = data.get(
        "semesterId2studentGrades", {}
    )
    result: dict[str, list[dict[str, Any]]] = {}

    # 按学期整理课程成绩。
    for semester_id, courses in semesters.items():
        semester_name: str = (
            courses[0]["semesterName"] if courses else semester_id
        )
        grades: list[dict[str, Any]] = [
            {
                "courseName": course.get("courseName"),
                "gaGrade": course.get("gaGrade"),
                "gp": course.get("gp"),
                "credits": course.get("credits"),
            }
            for course in courses
        ]
        result[semester_name] = grades

    return json.dumps(result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_grades())
