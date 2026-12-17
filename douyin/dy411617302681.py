# -*- coding: utf-8 -*-
import re, html, json, urllib.request
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        def init(self, extend=""): pass
        def getName(self): return "抖音直播"

WEB_RID = "411617302681"  # 予无固定房间号，换主播改这里
NAME = "予无直播"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", "ignore")

def resolve():
    page = fetch("https://live.douyin.com/" + WEB_RID)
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

class Spider(BaseSpider):
    def getName(self):
        return NAME
    def init(self, extend=""):
        pass
    def homeContent(self, filter=False):
        return {"class": [{"type_id": "live", "type_name": "直播"}], "filters": {}}
    def homeVideoContent(self):
        return {"list": [{"vod_id": "live", "vod_name": NAME, "vod_pic": "", "vod_remarks": "点开播放，可暂停延迟"}]}
    def categoryContent(self, tid, pg, filter=False, extend=None):
        return {"list": self.homeVideoContent()["list"], "page": 1, "pagecount": 1, "limit": 20, "total": 1}
    def detailContent(self, ids):
        try:
            streams = resolve()
        except Exception:
            streams = []
        if not streams:
            return {"list": [{"vod_id": "live", "vod_name": NAME + "（未开播或解析失败）",
                              "vod_play_from": "直播", "vod_play_url": "未开播$"}]}
        urls = "#".join("%s$%s" % (name, url) for name, url in streams)
        return {"list": [{"vod_id": "live", "vod_name": NAME, "vod_pic": "",
                          "vod_play_from": "直播", "vod_play_url": urls}]}
    def searchContent(self, key, quick=False, pg="1"):
        return {"list": self.homeVideoContent()["list"]}
    def playerContent(self, flag, id, vipFlags):
        return {"parse": 0, "url": id, "header": {"User-Agent": UA}}
    def isVideoFormat(self, url):
        return ".m3u8" in url or ".flv" in url
    def manualVideoCheck(self):
        return False
    def localProxy(self, param):
        return {}
