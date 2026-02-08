import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

# ======== 配置区 ========
# 你要抓取的频道列表（epgCode）
CHANNELS = [
    "CCTV1",
    "CCTV2",
    "CCTV3",
    "CCTV4",
    # 可以继续加更多
]

# 抓取未来几天的节目（0=今天，1=明天...）
MAX_DAYS = 3

# 输出文件名
OUTPUT_FILE = "epg_combined.xml"
# ======================

def fetch_epg(epg_code: str, day: int):
    url = (
        "https://lighttv.tvmao.com/qa/qachannelschedule"
        f"?epgCode={epg_code}&op=getProgramByChnid&epgName=&isNew=on&day={day}"
    )
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and len(data) >= 3 and data[0] == 1:
            return data[2].get("pro", [])
    except Exception as e:
        print(f"[{datetime.now()}] {epg_code} day={day} 请求失败:", e)
    return []

def build_xmltv(channels, max_days):
    # XML 根节点
    tv = ET.Element("tv")

    # 添加频道定义
    for ch in channels:
        channel_node = ET.SubElement(tv, "channel", id=ch)
        ET.SubElement(channel_node, "display-name").text = ch

    # 抓取每个频道的节目
    for ch in channels:
        for day in range(0, max_days + 1):
            epg_list = fetch_epg(ch, day)
            if not epg_list:
                continue

            base_date = datetime.now().date() + timedelta(days=day)

            for p in epg_list:
                name = p.get("name", "").strip()
                start_time = p.get("time", "").strip()
                if not start_time:
                    continue

                try:
                    dt = datetime.strptime(f"{base_date} {start_time}", "%Y-%m-%d %H:%M")
                except:
                    continue

                # XMLTV 时间格式 (UTC)
                start_str = dt.strftime("%Y%m%d%H%M%S +0000")

                prog = ET.SubElement(tv, "programme", start=start_str, channel=ch)
                ET.SubElement(prog, "title").text = name

    return tv

def save_xml(tv_elem, filename):
    tree = ET.ElementTree(tv_elem)
    tree.write(filename, encoding="utf-8", xml_declaration=True)
    print(f"生成总合成 EPG XML: {filename}")

if __name__ == "__main__":
    xml_tree = build_xmltv(CHANNELS, MAX_DAYS)
    save_xml(xml_tree, OUTPUT_FILE)
