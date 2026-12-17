# -*- coding: utf-8 -*-
import re, html, json, time, gzip, urllib.request
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        def init(self, extend=""): pass
        def getName(self): return "抖音直播"
try:
    from concurrent.futures import ThreadPoolExecutor
except Exception:
    ThreadPoolExecutor = None

NAME = "抖音直播"
# 全部直播间：web_rid 是固定房间号，加主播在空间里加完重新发布即可。
# 列表显示正在开播的；确认没开播的不出现，开播后刷新就出现。
# 探活失败（网络/VPN 拦截）的显示「状态未知，点开试试」，不误报没人开播。
STREAMERS = [{"web_rid":"52349692163","name":"王楚淇直播间"},{"web_rid":"504448096643","name":"林树直播间"},{"web_rid":"411617302681","name":"予无直播间"},{"web_rid":"725644733082","name":"成成大王（三角洲行动）直播间"},{"web_rid":"417767430437","name":"可是X无解（打野英雄海）直播间"},{"web_rid":"163732685750","name":"王者荣耀天梯直播间"},{"web_rid":"563679139359","name":"无念（虎天帝集团）直播间"}]
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"
_cache = {}  # web_rid -> (探测时间, 当场线路)，点开时复用刚探到的线路
_offline_cache = {}  # web_rid -> 确认未开播的时间，60 秒内切回来不重复探

def fetch(url, timeout=10):
    # 与空间服务端查开播同一 UA/接口，再补浏览器常规头并支持 gzip，
    # 手机网络下更稳、页面也小得多。
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Accept-Encoding": "gzip",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
        return data.decode("utf-8", "ignore")

def resolve(web_rid, use_cache=False, timeout=10):
    # 返回当场线路列表；空列表 = 请求成功但确认未开播。
    # 网络失败/超时/被拦截会抛异常，调用方据此区分「没开播」和「查不到」。
    if use_cache:
        hit = _cache.get(web_rid)
        if hit and time.time() - hit[0] < 90:
            return hit[1]
    page = fetch("https://live.douyin.com/" + web_rid, timeout)
    m = re.search(r'roomId\D{0,8}?(\d{15,})', page)
    if not m:
        # 真直播间页面（哪怕未开播）也有 roomId；没有多半是验证码/
        # 拦截页，不能当成确认未开播，按探活失败抛出去重试。
        raise ValueError("直播间页面无效，可能被网络/VPN拦截")
    room_id = m.group(1)
    reflow = html.unescape(fetch("https://webcast.amemv.com/douyin/webcast/reflow/" + room_id, timeout))
    if "webcast" not in reflow and room_id not in reflow:
        raise ValueError("直播数据页面无效，可能被网络/VPN拦截")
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
    if out:
        _cache[web_rid] = (time.time(), out)
    return out

def _probe(s):
    # 返回 (主播, 线路, 探活是否成功)。刚探到的结果 60~90 秒内直接
    # 复用，切到别的站点再切回来不重复打抖音；失败/超时隔 1 秒重试
    # 一次并放宽超时；两次都失败 = 状态未知，不能当成没开播。
    rid = s["web_rid"]
    hit = _cache.get(rid)
    if hit and time.time() - hit[0] < 90:
        return s, hit[1], True
    if time.time() - _offline_cache.get(rid, 0) < 60:
        return s, [], True
    for attempt, timeout in enumerate((8, 14)):
        try:
            streams = resolve(rid, timeout=timeout)
            if not streams:
                _offline_cache[rid] = time.time()
            return s, streams, True
        except Exception:
            if attempt == 0:
                time.sleep(1)
    return s, [], False

def room_list():
    # 低并发（最多 3 个同时）查每个主播开播没有，避免一口气十几个
    # 请求触发抖音风控。正常只显示正在播的；实在探不到的才以
    # 「状态未知，点开试试」兜底显示；全部探活成功且确认无人在线，
    # 才显示「现在没人开播」。
    if not STREAMERS:
        return []
    if ThreadPoolExecutor:
        with ThreadPoolExecutor(max_workers=min(3, len(STREAMERS))) as ex:
            results = list(ex.map(_probe, STREAMERS))
    else:
        results = [_probe(s) for s in STREAMERS]
    out = [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
            "vod_remarks": "正在直播 " + st[0][0].split("-")[0] + " · 点开播放，可暂停延迟"}
           for s, st, ok in results if st]
    out += [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
             "vod_remarks": "状态未知，点开试试"}
            for s, st, ok in results if not ok]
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
        streams = None
        for timeout in (10, 15):
            try:
                streams = resolve(web_rid, use_cache=True, timeout=timeout)
                break
            except Exception:
                time.sleep(0.5)
        if streams is None:
            return {"list": [{"vod_id": web_rid, "vod_name": room["name"] + "（解析失败）",
                              "vod_play_from": "直播",
                              "vod_play_url": "解析失败，关掉VPN或换个网络再试$"}]}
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
        return {"parse": 0, "url": id, "header": {"User-Agent": UA}}
    def isVideoFormat(self, url):
        return ".m3u8" in url or ".flv" in url
    def manualVideoCheck(self):
        return False
    def localProxy(self, param):
        return {}
