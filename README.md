# SUAT 教务接口

本项目提供 6 个 Python 接口。每个 Python 文件只有一个公开功能函数，函数从文本文件读取 Cookie，并返回 JSON 字符串。直接运行文件时，程序会打印该 JSON 字符串。

所有函数使用相同形式：

```python
def function_name(cookie_file: str = "cookies.txt") -> str:
```

## 使用条件

- 需要安装 Python、`requests` 和 `beautifulsoup4`。
- Cookie 保存在项目根目录的 `cookies.txt` 中。
- 文件内容应是一行原始 Cookie 请求头，不含 `Cookie:` 前缀。

示例：

```text
__pstsid__=你的值; SESSION=你的值; sidebarOpened=0
```

Cookie 过期后，直接更新 `cookies.txt`。不要把该文件提交到 Git 或发送给其他人。

## 调用方式

在项目根目录运行文件：

```bash
python grade.py
```

也可以在 Python 中调用：

```python
import json

from grade import get_grades

output: str = get_grades("cookies.txt")
data: dict[str, object] = json.loads(output)
```

## 接口列表

| 文件 | 函数 | 查询内容 |
| --- | --- | --- |
| `grade.py` | `get_grades()` | 各学期的课程成绩 |
| `info.py` | `get_student_info()` | 学生基本信息和分组信息 |
| `exam.py` | `get_exams()` | 考试安排 |
| `calendars.py` | `get_calendars()` | 当日日历日程 |
| `course_table.py` | `get_course_table()` | 指定学期的课程表 |
| `course.py` | `get_courses()` | 可选课程列表 |

## JSON 输出

### 成绩

`get_grades()` 返回以学期名称为键的对象。每门课程包含 `courseName`、`gaGrade`、`gp` 和 `credits`。

```json
{
  "2025-2026 第一学期": [
    {
      "courseName": "课程名称",
      "gaGrade": "成绩",
      "gp": 3.5,
      "credits": 2.0
    }
  ]
}
```

缺少的数据可能为 `null`。

### 学生信息

`get_student_info()` 返回学生信息对象。头部字段和分组名称取决于页面内容。

```json
{
  "姓名": "姓名",
  "其他头部字段": "字段值",
  "分组信息": {
    "基本信息": {
      "字段名称": "字段值"
    }
  },
  "学籍照片_base64": "data:image/..."
}
```

`学籍照片_base64` 只在页面包含图片时出现。

### 考试安排

`get_exams()` 返回考试安排数组。

```json
[
  {
    "time": "考试时间",
    "location": ["考试地点"],
    "course": "课程名称",
    "type": "考试类型",
    "status": "考试状态",
    "finished": false
  }
]
```

### 当日日程

`get_calendars()` 返回当前日期的日程数组。

```json
[
  {
    "date": "2026-12-25",
    "title": "日程标题",
    "start": "开始时间",
    "end": "结束时间",
    "address": "地点",
    "type": "日程类型",
    "color": "颜色值"
  }
]
```

### 课程表

`get_course_table()` 返回一个对象，包含 `student`、`courses` 和 `unscheduledCourses`。

- `student` 包含学生编号、姓名、学号、年级、院系、专业、班级和学分信息。
- `courses` 包含课程代码、课程名称、星期、节次、时间、周次、教室和教师等字段。
- `unscheduledCourses` 包含未安排时间或状态为“未安排”的课程。

```json
{
  "student": {"name": "姓名"},
  "courses": [
    {
      "lessonCode": "教学班代码",
      "courseName": "课程名称",
      "weekday": 1,
      "weekdayCn": "周一",
      "startUnit": 1,
      "endUnit": 2,
      "weeks": [1, 2, 3],
      "room": "教室",
      "teachers": ["教师"]
    }
  ],
  "unscheduledCourses": []
}
```

### 可选课程

`get_courses()` 返回可选课程数组。

```json
[
  {
    "课程代码": "课程代码",
    "课程名称": "课程名称",
    "教学班代码": "教学班代码",
    "学时/学分": "学时/学分",
    "课程类别": "课程类别",
    "授课教师": "授课教师"
  }
]
```

## 错误情况

- Cookie 文件不存在时，抛出 `FileNotFoundError`。
- 网络请求失败时，抛出 `requests.RequestException`。
- 学生信息接口返回登录页时，抛出 `RuntimeError`。
- Cookie 失效时，需要更新 `cookies.txt` 后重新调用函数。
