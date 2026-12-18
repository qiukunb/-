# -*- coding: utf-8 -*-
import re, html, json, time, urllib.request
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        def init(self, extend=""): pass
        def getName(self): return "抖音直播"

NAME = "抖音直播"
# 全部直播间：web_rid 是固定房间号，加主播在空间里加完重新发布即可。
# 列表只显示正在开播的，没开播的不出现，开播后刷新就会出现。
STREAMERS = [{"web_rid":"52349692163","name":"王楚淇直播间"},{"web_rid":"504448096643","name":"林树直播间"},{"web_rid":"411617302681","name":"予无直播间"},{"web_rid":"725644733082","name":"成成大王（三角洲行动）直播间"},{"web_rid":"417767430437","name":"可是X无解（打野英雄海）直播间"},{"web_rid":"163732685750","name":"王者荣耀天梯直播间"},{"web_rid":"563679139359","name":"无念（虎天帝集团）直播间"},{"web_rid":"73542036368","name":"王权富贵（巅峰第一蒙恬）直播间"},{"web_rid":"856719312313","name":"FC新疆AR九直播间"},{"web_rid":"76085773947","name":"小软日记（尊师陈伯）直播间"},{"web_rid":"902975719509","name":"小东直播间"},{"web_rid":"797971992813","name":"王者荣耀孔乙己（游走万花筒）直播间"}]
# 服务器每 1 分钟查开播并更新这个名单文件，列表优先读它
STATUS_URLS = ["https://gh-proxy.com/https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json","https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0"
REFERER = "https://live.douyin.com/"
_cache = {}  # web_rid -> (时间, 当场线路)，探活结果缓存 90 秒，点开复用

def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": REFERER})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")

def resolve(web_rid, use_cache=False):
    # 返回当场线路列表（只留 uhd/hd/sd 的 m3u8）；空列表 = 没开播
    if use_cache:
        hit = _cache.get(web_rid)
        if hit and time.time() - hit[0] < 90:
            return hit[1]
    page = fetch("https://live.douyin.com/" + web_rid)
    m = re.search(r'roomId\D{0,8}?(\d{15,})', page)
    if not m:
        return []
    reflow = html.unescape(fetch("https://webcast.amemv.com/douyin/webcast/reflow/" + m.group(1)))
    out = []
    mm = re.search(r'hlsResolution="(\[.*?\])"', reflow)
    if mm:
        for it in json.loads(mm.group(1)):
            if it.get("url") and it.get("quality") in ("uhd", "hd", "sd"):
                u = it["url"]
                if u.startswith("//"):
                    u = "https:" + u
                out.append((it["quality"] + "-m3u8", u))
    if not out:
        # 桌面 UA 下 reflow 页没有 hlsResolution，线路在转义 JSON 的
        # data.<画质>.main.hls 里，直接扫 _<画质>.m3u8 链接；游戏直播
        # （thirdgame）是 _uhd/index.m3u8 形式，也要扫到
        text = reflow.replace("\u0026", "&").replace(chr(92), '"')
        seen = {}
        for token in re.split(r'["\s]', text):
            qm = re.search(r'_(uhd|hd|sd|md|ld)(/index)?\.m3u8', token)
            if qm and token.startswith("http"):
                u = token
                if u.startswith("http://"):
                    u = "https://" + u[7:]
                seen.setdefault(qm.group(1), u)
        picked = {q: u for q, u in seen.items() if q in ("uhd", "hd", "sd")}
        out = [(q + "-m3u8", u) for q, u in (picked or seen).items()]
    order = {"uhd": 0, "hd": 1, "sd": 2, "md": 3, "ld": 4}
    out.sort(key=lambda x: order.get(x[0].split("-")[0], 9))
    if out:
        _cache[web_rid] = (time.time(), out)
    return out

def _probe(s):
    try:
        return s, resolve(s["web_rid"])
    except Exception:
        return s, []

def _fetch_status_from(url):
    try:
        data = json.loads(fetch(url + "?t=" + str(int(time.time() // 60)), timeout=8))
        if time.time() - float(data.get("updated_at") or 0) > 1200:
            return None
        return data
    except Exception:
        return None

def _fetch_status():
    # 读服务器写的开播名单文件；读不到/太旧（超20分钟）返回 None
    for url in STATUS_URLS:
        data = _fetch_status_from(url)
        if data is not None:
            return data
    return None

def _live_from_status():
    # 按服务器开播名单只返回正在开播的；读不到返回 None
    data = _fetch_status()
    if data is None:
        return None
    live = {str(s.get("web_rid")): s for s in data.get("streamers") or [] if s.get("live")}
    out = []
    for s in STREAMERS:
        hit = live.get(s["web_rid"])
        if hit:
            q = str(hit.get("quality") or "")
            out.append({"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
                        "vod_remarks": "正在直播" + ((" " + q) if q else "") + " · 点开播放，可暂停延迟"})
    return out

def _status_streams(web_rid):
    # 服务器解析好的当场线路（每1分钟刷新）：手机实时解析失败时用它播。
    # 第一条线路可能缓存了没带线路的旧文件，拿不到就换下一条再读。
    for url in STATUS_URLS:
        data = _fetch_status_from(url)
        if data is None:
            continue
        for s in data.get("streamers") or []:
            if str(s.get("web_rid")) == web_rid and s.get("live"):
                out = []
                for it in s.get("streams") or []:
                    if it.get("url") and it.get("quality") in ("uhd", "hd", "sd", "md", "ld"):
                        u = it["url"]
                        if u.startswith("//"):
                            u = "https:" + u
                        out.append((it["quality"] + "-m3u8", u))
                order = {"uhd": 0, "hd": 1, "sd": 2, "md": 3, "ld": 4}
                out.sort(key=lambda x: order.get(x[0].split("-")[0], 9))
                if out:
                    return out
    return []

def room_list():
    # 优先按服务器开播名单列在播的；读不到才在手机上并行探活
    out = _live_from_status()
    if out is None:
        try:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=8) as ex:
                results = list(ex.map(_probe, STREAMERS))
        except Exception:
            results = [_probe(s) for s in STREAMERS]
        out = [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
                "vod_remarks": "正在直播 " + st[0][0].split("-")[0] + " · 点开播放，可暂停延迟"}
               for s, st in results if st]
    if not out:
        return [{"vod_id": "none", "vod_name": "现在没人开播", "vod_pic": "",
                 "vod_remarks": "有人开播后刷新就会出现"}]
    return out

class Spider(BaseSpider):
    def getName(self):
        return NAME
    def init(self, extend=""):
        pass
    def homeContent(self, filter=False):
        # 不分类：没有分类标签，首页直接显示正在开播的直播间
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
            return {"list": [{"vod_id": web_rid, "vod_name": "现在没人开播",
                              "vod_play_from": "直播", "vod_play_url": "有人开播后刷新就会出现$"}]}
        # 先手机实时解析当场线路；解析不到就用服务器写进状态文件的
        # 线路播，不把正在播的人显示成未开播
        try:
            streams = resolve(web_rid, use_cache=True)
        except Exception:
            streams = []
        if not streams:
            streams = _status_streams(web_rid)
        if not streams:
            return {"list": [{"vod_id": web_rid, "vod_name": room["name"] + "（未开播）",
                              "vod_play_from": "直播", "vod_play_url": "未开播$"}]}
        urls = "#".join("%s$%s" % (name, url) for name, url in streams)
        return {"list": [{"vod_id": web_rid, "vod_name": room["name"], "vod_pic": "",
                          "vod_play_from": "直播", "vod_play_url": urls}]}
    def searchContent(self, key, quick=False, pg="1"):
        if not key:
            return {"list": room_list()}
        return {"list": [v for v in room_list() if key in v["vod_name"]]}
    def playerContent(self, flag, id, vipFlags):
        return {"parse": 0, "url": id, "header": {"User-Agent": UA, "Referer": REFERER}}
    def isVideoFormat(self, url):
        return ".m3u8" in url or ".flv" in url
    def manualVideoCheck(self):
        return False
    def localProxy(self, param):
        return {}
