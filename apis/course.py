# 文件功能：读取 Cookie 文件，获取可选课程并返回 JSON。

import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

URL: str = (
    "https://jw.suat-sz.edu.cn/student/for-std/"
    "tutor-course-select-opi-apply/info/1604"
    "?REDIRECT_URL=%2Ffor-std%2Ftutor-course-select-opi-apply"
    "%3FqueryPage__%3D1%252C20"
)
COOKIE_FILE: str = "cookies.txt"
HEADERS: dict[str, str] = {
    "Referer": (
        "https://jw.suat-sz.edu.cn/student/for-std/"
        "tutor-course-select-opi-apply"
    ),
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
    ),
}


def get_courses(cookie_file: str = COOKIE_FILE) -> str:
    """获取可选课程并返回 JSON 字符串。

    用法示例：
        from course import get_courses

        output: str = get_courses("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        可选课程列表的 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    response: requests.Response = requests.get(URL, headers=headers, timeout=30)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    soup: BeautifulSoup = BeautifulSoup(response.text, "html.parser")
    courses: list[dict[str, str]] = []

    # 只处理包含教学班代码的课程表。
    for table in soup.find_all("table"):
        table_headers: list[str] = [
            header.get_text(strip=True) for header in table.find_all("th")
        ]
        if "教学班代码" not in table_headers:
            continue

        for row in table.find_all("tr")[1:]:
            cells: list[str] = [
                cell.get_text(strip=True) for cell in row.find_all("td")
            ]
            if len(cells) < 7:
                continue

            courses.append(
                {
                    "课程代码": cells[1],
                    "课程名称": cells[2],
                    "教学班代码": cells[3],
                    "学时/学分": cells[4],
                    "课程类别": cells[5],
                    "授课教师": cells[6],
                }
            )

    return json.dumps(courses, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_courses())
