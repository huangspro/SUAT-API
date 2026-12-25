# 文件功能：读取 Cookie 文件，获取考试安排并返回 JSON。

import json
from pathlib import Path
from typing import Any, Optional

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

URL: str = "https://jw.suat-sz.edu.cn/student/for-std/exam-arrange"
COOKIE_FILE: str = "cookies.txt"
HEADERS: dict[str, str] = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": "https://jw.suat-sz.edu.cn/student/for-std/exam-arrange",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
    ),
}


def get_exams(cookie_file: str = COOKIE_FILE) -> str:
    """获取考试安排并返回 JSON 字符串。

    用法示例：
        from exam import get_exams

        output: str = get_exams("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        考试安排列表的 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    response: requests.Response = requests.get(URL, headers=headers, timeout=30)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    soup: BeautifulSoup = BeautifulSoup(response.text, "html.parser")
    exams: list[dict[str, Any]] = []

    # 解析考试时间、地点、课程和状态。
    for row in soup.select("table#exams tbody tr[data-finished]"):
        cells: list[Tag] = row.find_all("td")
        if len(cells) < 3:
            continue

        time_element: Optional[Tag] = cells[0].select_one(".time")
        time_text: str = (
            time_element.get_text(strip=True)
            if time_element is not None
            else ""
        )
        location: list[str] = [
            span.get_text(strip=True)
            for span in cells[0].select("div span")
            if span.get_text(strip=True)
        ]
        course_element: Optional[Tag] = cells[1].select_one("div span")
        course_name: str = (
            course_element.get_text(strip=True)
            if course_element is not None
            else ""
        )
        type_element: Optional[Tag] = cells[1].select_one(".tag-span")
        exam_type: str = (
            type_element.get_text(strip=True)
            if type_element is not None
            else ""
        )
        status: str = cells[2].get_text(strip=True)

        exams.append(
            {
                "time": time_text,
                "location": location,
                "course": course_name,
                "type": exam_type,
                "status": status,
                "finished": row.get("data-finished") == "true",
            }
        )

    return json.dumps(exams, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_exams())
