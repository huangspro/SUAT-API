# 文件功能：读取 Cookie 文件，获取学生信息并返回 JSON。

import json
from pathlib import Path
from typing import Any, Optional

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

URL: str = "https://jw.suat-sz.edu.cn/student/for-std/student-info/info/1964"
COOKIE_FILE: str = "cookies.txt"
PARAMS: dict[str, str] = {"baseURI": "/for-std/student-info"}
HEADERS: dict[str, str] = {
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8,"
        "application/signed-exchange;v=b3;q=0.7"
    ),
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "Referer": "https://jw.suat-sz.edu.cn/home/",
    "Sec-Fetch-Dest": "iframe",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0.0"
    ),
    "sec-ch-ua": (
        '"Chromium";v="158", "Not.A/Brand";v="24", '
        '"Microsoft Edge";v="158"'
    ),
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"',
}


def get_student_info(cookie_file: str = COOKIE_FILE) -> str:
    """获取学生信息并返回 JSON 字符串。

    用法示例：
        from info import get_student_info

        output: str = get_student_info("cookies.txt")

    参数：
        cookie_file: 保存 Cookie 请求头的文本文件路径。

    返回：
        包含基本信息和分组的 JSON 字符串。

    异常：
        requests.RequestException: 网络请求失败时抛出。
        RuntimeError: Cookie 已失效时抛出。
    """
    cookie: str = Path(cookie_file).read_text(encoding="utf-8").strip()
    headers: dict[str, str] = {**HEADERS, "Cookie": cookie}
    response: requests.Response = requests.get(
        URL, params=PARAMS, headers=headers, timeout=30
    )
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    html: str = response.text

    # 登录页表示当前 Cookie 无法用于查询学生信息。
    if "<title>登入页面</title>" in html:
        raise RuntimeError("Cookie 已失效，请更新 cookies.txt 后重试。")

    soup: BeautifulSoup = BeautifulSoup(html, "html.parser")
    result: dict[str, Any] = {}

    # 提取姓名和其他头部信息。
    name_element: Optional[Tag] = soup.select_one(".person-name")
    if name_element is not None:
        result["姓名"] = name_element.get_text(strip=True)

    for item in soup.select(".person-title-other-info .person-info-item"):
        label: Optional[Tag] = item.select_one(".person-info-label")
        value: Optional[Tag] = item.select_one(".person-info-content")
        if label is not None and value is not None:
            label_text: str = label.get_text(strip=True).rstrip(":：")
            result[label_text] = value.get_text(strip=True)

    # 按页面分组提取详细信息。
    groups: dict[str, dict[str, str]] = {}
    for wrapper in soup.select(".content-item-wrapper"):
        title: Optional[Tag] = wrapper.select_one(".content-item_title-title")
        group_name: str = title.get_text(strip=True) if title else "未分组"
        group: dict[str, str] = {}

        for item in wrapper.select(".content-item_content-item"):
            label_element: Optional[Tag] = item.select_one(
                ".content-item_content-item-label span"
            )
            value_element: Optional[Tag] = item.select_one(
                ".no-detail-info"
            ) or item.select_one(".detail-info")
            if label_element is not None and value_element is not None:
                key: str = label_element.get_text(strip=True)
                group[key] = value_element.get_text(strip=True)

        groups[group_name] = group

    result["分组信息"] = groups

    # 只在页面包含 base64 图片时写入照片。
    photo: Optional[Tag] = soup.select_one(".file-img img") or soup.select_one(
        "img.file-camera"
    )
    if photo is not None:
        photo_source: str = str(photo.get("src", ""))
        if photo_source.startswith("data:image"):
            result["学籍照片_base64"] = photo_source

    return json.dumps(result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print(get_student_info())
