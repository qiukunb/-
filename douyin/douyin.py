# -*- coding: utf-8 -*-
import re, html, json, urllib.request
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        def init(self, extend=""): pass
        def getName(self): return "抖音直播"

NAME = "抖音直播"
# 全部直播间：web_rid 是固定房间号，加主播在空间里加完重新发布即可
STREAMERS = [{"web_rid":"504448096643","name":"林树直播间"},{"web_rid":"411617302681","name":"予无直播间"},{"web_rid":"725644733082","name":"成成大王（三角洲行动）直播间"},{"web_rid":"417767430437","name":"可是X无解（打野英雄海）直播间"},{"web_rid":"163732685750","name":"王者荣耀天梯直播间"}]
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", "ignore")

def resolve(web_rid):
    page = fetch("https://live.douyin.com/" + web_rid)
    m = re.search(r'roomId\D{0,8}?(\d{15,})', page)
    if not m:
        return []
    room_id = m.group(1)
    reflow = html.unescape(fetch("https://webcast.amemv.com/douyin/webcast/reflow/" + room_id))
    out = []
    for attr, kind in (("hlsResolution", "m3u8"),):
        mm = re.search(attr + r'="(\[.*?\])"', reflow)
        if not mm:
            continue
        for it in json.loads(mm.group(1)):
            if it.get("url") and it.get("quality") in ("uhd", "hd", "sd"):
                u = it["url"]
                if u.startswith("//"):
                    u = "https:" + u
                out.append((it["quality"] + "-" + kind, u))
    order = {"uhd": 0, "hd": 1, "sd": 2}
    out.sort(key=lambda x: order.get(x[0].split("-")[0], 9))
    return out

def room_list():
    return [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
             "vod_remarks": "点开播放，可暂停延迟"} for s in STREAMERS]

class Spider(BaseSpider):
    def getName(self):
        return NAME
    def init(self, extend=""):
        pass
    def homeContent(self, filter=False):
        # 不分类：没有分类标签，首页直接平铺全部直播间
        return {"class": [], "filters": {}}
    def homeVideoContent(self):
        return {"list": room_list()}
    def categoryContent(self, tid, pg, filter=False, extend=None):
        lst = room_list()
        return {"list": lst, "page": 1, "pagecount": 1, "limit": 20, "total": len(lst)}
    def detailContent(self, ids):
        web_rid = str(ids[0]) if ids else ""
        room = next((s for s in STREAMERS if s["web_rid"] == web_rid), None)
        if room is None:
            return {"list": [{"vod_id": web_rid, "vod_name": "直播间不存在",
                              "vod_play_from": "直播", "vod_play_url": "不存在$"}]}
        try:
            streams = resolve(web_rid)
        except Exception:
            streams = []
        if not streams:
            return {"list": [{"vod_id": web_rid, "vod_name": room["name"] + "（未开播或解析失败）",
                              "vod_play_from": "直播", "vod_play_url": "未开播$"}]}
        urls = "#".join("%s$%s" % (name, url) for name, url in streams)
        return {"list": [{"vod_id": web_rid, "vod_name": room["name"], "vod_pic": "",
                          "vod_play_from": "直播", "vod_play_url": urls}]}
    def searchContent(self, key, quick=False, pg="1"):
        if not key:
            return {"list": room_list()}
        return {"list": [v for v in room_list() if key in v["vod_name"]]}
    def playerContent(self, flag, id, vipFlags):
        return {"parse": 0, "url": id, "header": {"User-Agent": UA}}
    def isVideoFormat(self, url):
        return ".m3u8" in url or ".flv" in url
    def manualVideoCheck(self):
        return False
    def localProxy(self, param):
        return {}
