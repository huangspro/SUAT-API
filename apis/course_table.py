# 文件功能：读取 Cookie 文件，获取课程表并返回 JSON。

import json
from operator import itemgetter
from pathlib import Path
from typing import Any, Optional

import requests

URL: str = (
    "https://jw.suat-sz.edu.cn/student/for-std/"
    "course-table/semester/102/print-data"
)
COOKIE_FILE: str = "cookies.txt"
SEMESTER_ID: int = 102
WEEKDAYS: str = "周一周二周三周四周五周六周日"
STUDENT_FIELDS: tuple[str, ...] = (
    "id",
    "name",
    "code",
    "grade",
    "department",
    "major",
    "adminclass",
    "credits",
    "totalRetakeCredits",
)
HEADERS: dict[str, str] = {
    "Referer": "https://jw.suat-sz.edu.cn/student/for-std/course-table",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
    ),
    "X-Requested-With": "XMLHttpRequest",
}


def get_course_table(cookie_file: str = COOKIE_FILE) -> str:
    """获取课程表并返回 JSON 字符串。

    用法示例：
        from course_table import get_course_table

        output: str = get_course_table("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        包含学生信息、已排课程和未排课程的 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    params: dict[str, object] = {
        "semesterId": SEMESTER_ID,
        "hasExperiment": "true",
    }
    response: requests.Response = requests.get(
        URL, params=params, headers=headers, timeout=30
    )
    response.raise_for_status()
    data: dict[str, Any] = response.json()
    students: list[dict[str, Any]] = data["studentTableVms"]
    student: dict[str, Any] = students[0]
    student_info: dict[str, Any] = {
        field: student[field] for field in STUDENT_FIELDS
    }
    activities: list[dict[str, Any]] = student["activities"]
    seen: set[tuple[Any, ...]] = set()
    courses: list[dict[str, Any]] = []

    # 去除重复的课程活动并生成课程列表。
    for activity in activities:
        weeks: tuple[int, ...] = tuple(sorted(activity["weekIndexes"]))
        signature: tuple[Any, ...] = (
            activity["lessonId"],
            activity["weekday"],
            activity["startUnit"],
            activity["endUnit"],
            weeks,
            activity["room"],
            tuple(sorted(activity["teachers"])),
        )
        if signature in seen:
            continue

        seen.add(signature)
        weekday: int = activity["weekday"]
        weekday_name: str = WEEKDAYS[2 * (weekday - 1) : 2 * weekday]
        courses.append(
            {
                "lessonId": activity["lessonId"],
                "lessonCode": activity["lessonCode"],
                "courseCode": activity["courseCode"],
                "courseName": activity["courseName"],
                "lessonName": activity["lessonName"],
                "courseType": activity["courseType"]["nameZh"],
                "credits": activity["credits"],
                "weekday": weekday,
                "weekdayCn": weekday_name,
                "startUnit": activity["startUnit"],
                "endUnit": activity["endUnit"],
                "startTime": activity["startTime"],
                "endTime": activity["endTime"],
                "weeks": list(weeks),
                "weeksStr": activity["weeksStr"],
                "campus": activity["campus"],
                "building": activity["building"],
                "room": activity["room"] or "",
                "teachers": activity["teachers"],
            }
        )

    courses.sort(key=itemgetter("room"))
    courses.sort(key=itemgetter("weeks"))
    courses.sort(key=itemgetter("startUnit"))
    courses.sort(key=itemgetter("weekday"))
    courses.sort(key=itemgetter("lessonCode"))

    # 收集没有排课时间或标记为未安排的课程。
    covered: set[Any] = {course["lessonId"] for course in courses}
    unscheduled: dict[Any, dict[str, Any]] = {}
    lessons: list[dict[str, Any]] = (
        list(data.get("lessonSearchVms") or [])
        + list(data.get("arrangedLessonSearchVms") or [])
    )
    for lesson in lessons:
        lesson_id: Any = lesson["id"]
        if lesson_id in covered or lesson_id in unscheduled:
            continue

        schedule_data: dict[str, Any] = lesson.get("scheduleText") or {}
        date_time_text: dict[str, Any] = schedule_data.get("dateTimeText") or {}
        schedule_text: Optional[str] = date_time_text.get("textZh")
        if lesson.get("scheduleState") != "未安排" and schedule_text:
            continue

        unscheduled[lesson_id] = {
            "lessonId": lesson_id,
            "lessonCode": lesson["code"],
            "courseCode": lesson["course"]["code"],
            "courseName": lesson["course"]["nameZh"],
            "lessonName": lesson["nameZh"],
            "courseType": lesson["courseType"]["nameZh"],
            "credits": lesson["course"]["credits"],
            "scheduleState": lesson["scheduleState"],
            "teachers": [
                teacher["person"]["nameZh"]
                for teacher in lesson.get("teacherAssignmentList", [])
            ],
        }

    result: dict[str, Any] = {
        "student": student_info,
        "courses": courses,
        "unscheduledCourses": list(unscheduled.values()),
    }
    return json.dumps(result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_course_table())
