# 文件功能：读取 Cookie 文件，获取当日日历日程并返回 JSON。

import json
from datetime import date
from pathlib import Path
from typing import Any

import requests

URL: str = (
    "https://jw.suat-sz.edu.cn/portal-service/api/v1/schedule/"
    "get-calendars"
)
COOKIE_FILE: str = "cookies.txt"
HEADERS: dict[str, str] = {
    "Accept": "application/json",
    "Referer": "https://jw.suat-sz.edu.cn/home/",
    "User-Agent": "Mozilla/5.0",
}


def get_calendars(cookie_file: str = COOKIE_FILE) -> str:
    """获取当日日程并返回 JSON 字符串。

    用法示例：
        from calendars import get_calendars

        output: str = get_calendars("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        当日日程列表的 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    today: str = date.today().isoformat()
    params: dict[str, str] = {
        "startDateStr": today,
        "endDateStr": today,
        "reqType": "DateView",
        "identity": "STUDENT",
    }
    response: requests.Response = requests.get(
        URL, params=params, headers=headers, timeout=30
    )
    response.raise_for_status()
    data: dict[str, Any] = response.json()["data"]["schedule"]
    result: list[dict[str, str]] = []

    # 将按日期分组的日程展开为列表。
    for calendar_date, day in data.items():
        for event in day["calendarList"]:
            result.append(
                {
                    "date": calendar_date,
                    "title": event["title"],
                    "start": event["startDateStr"],
                    "end": event["endDateStr"],
                    "address": event["address"],
                    "type": event["scheduleType"]["name"],
                    "color": event["scheduleType"]["color"],
                }
            )

    return json.dumps(result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_calendars())
