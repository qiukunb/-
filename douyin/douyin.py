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
# 列表只显示正在开播的；手机探活失败时按空间的开播状态快照过滤。
STREAMERS = [{"web_rid":"52349692163","name":"王楚淇直播间"},{"web_rid":"504448096643","name":"林树直播间"},{"web_rid":"411617302681","name":"予无直播间"},{"web_rid":"725644733082","name":"成成大王（三角洲行动）直播间"},{"web_rid":"417767430437","name":"可是X无解（打野英雄海）直播间"},{"web_rid":"163732685750","name":"王者荣耀天梯直播间"},{"web_rid":"563679139359","name":"无念（虎天帝集团）直播间"}]
# 空间服务器查开播后写到仓库的快照（gh-proxy 优先，raw 直连备用）
STATUS_URLS = ["https://gh-proxy.com/https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json","https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json"]
SNAPSHOT_MAX_AGE = 45 * 60  # 快照超过 45 分钟算过期，不再拿它过滤
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"
_cache = {}  # web_rid -> (时间, 当场线路) 在播缓存 5 分钟，点开复用
_offline_cache = {}  # web_rid -> 确认未开播时间，5 分钟内不重复探
_fail_cache = {}  # web_rid -> 探活失败时间，3 分钟内不重复打，防越刷越封
_snapshot_cache = [0, None]  # (拉取时间, 快照内容或 None)

def fetch(url, timeout=15):
    # 与最初实测可用的版本完全一致：只带 UA 头，不加 gzip/浏览器头
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")

def resolve(web_rid, use_cache=False, timeout=15):
    # 返回当场线路列表；空列表 = 请求成功但确认未开播。
    # 网络失败/超时/被拦截会抛异常，调用方据此区分「没开播」和「查不到」。
    if use_cache:
        hit = _cache.get(web_rid)
        if hit and time.time() - hit[0] < 300:
            return hit[1]
    page = fetch("https://live.douyin.com/" + web_rid, timeout)
    m = re.search(r'roomId\D{0,8}?(\d{15,})', page)
    if not m:
        # 真直播间页面（哪怕未开播）也有 roomId；没有多半是验证码/
        # 拦截页，不能当成确认未开播，按探活失败抛出去。
        raise ValueError("直播间页面无效，可能被网络/VPN拦截")
    room_id = m.group(1)
    if "shareTitle" in page and "webcast" in page:
        # live.douyin.com 本身就重定向到 reflow 分享页，在播时这一页就
        # 带线路，不用再发第二个请求——请求减半，更不易触发限流也更快。
        # 不是分享页（没重定向）时走下面旧的二次请求，不误判未开播。
        reflow = html.unescape(page)
    else:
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
        _fail_cache.pop(web_rid, None)
    return out

def _probe(s):
    # 返回 (主播, 线路, 状态, 是否真的发了请求)。
    # 状态 live/offline/unknown；缓存命中不发请求。
    # 列表探活只试一次、不重试，避免越刷越被抖音限流。
    rid = s["web_rid"]
    now = time.time()
    hit = _cache.get(rid)
    if hit and now - hit[0] < 300:
        return s, hit[1], "live", False
    if now - _offline_cache.get(rid, 0) < 300:
        return s, [], "offline", False
    if now - _fail_cache.get(rid, 0) < 180:
        return s, [], "unknown", False
    try:
        streams = resolve(rid, timeout=8)
    except Exception:
        _fail_cache[rid] = time.time()
        return s, [], "unknown", True
    if streams:
        return s, streams, "live", True
    _offline_cache[rid] = time.time()
    return s, [], "offline", True

def _load_snapshot():
    # 读空间写到仓库的开播状态快照；新鲜（45 分钟内）才返回。
    # 拉取结果缓存 60 秒，失败也缓存，避免反复请求。
    now = time.time()
    if now - _snapshot_cache[0] < 60:
        snap = _snapshot_cache[1]
    else:
        snap = None
        for url in STATUS_URLS:
            try:
                data = json.loads(fetch(url, timeout=8))
                if isinstance(data, dict) and isinstance(data.get("streamers"), list):
                    snap = data
                    break
            except Exception:
                continue
        _snapshot_cache[0] = now
        _snapshot_cache[1] = snap
    if not snap:
        return None
    try:
        age = now - float(snap.get("updated_at") or 0)
    except Exception:
        return None
    if age < 0 or age > SNAPSHOT_MAX_AGE:
        return None
    return snap

def _snapshot_live(snap):
    # 快照里在播的 web_rid -> (名字, 画质)，以及快照时间文案
    live = {}
    for it in snap.get("streamers", []):
        if isinstance(it, dict) and it.get("live") and it.get("web_rid"):
            live[str(it["web_rid"])] = it
    text = snap.get("updated_at_text") or ""
    return live, text

def room_list():
    # 串行逐个探活、间隔 0.8 秒，不并发不重试，尽量不触发抖音限流。
    # 探到的在播直接显示；探不到的按新鲜快照过滤，只显示快照里在播的
    # 并标注快照时间；快照也过期才全列状态未知兜底。
    if not STREAMERS:
        return []
    results = []
    probed = 0
    for s in STREAMERS:
        if probed:
            time.sleep(0.8)
        item = _probe(s)
        if item[3]:
            probed += 1
        results.append(item)
    out = [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
            "vod_remarks": "正在直播 " + st[0][0].split("-")[0] + " · 点开播放，可暂停延迟"}
           for s, st, state, _p in results if state == "live"]
    unknown = [s for s, st, state, _p in results if state == "unknown"]
    if unknown:
        snap = _load_snapshot()
        if snap:
            live_map, snap_text = _snapshot_live(snap)
            for s in unknown:
                if s["web_rid"] in live_map:
                    out.append({"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
                                "vod_remarks": "快照显示在播 · " + snap_text + " 更新，点开播放"})
            if not out:
                return [{"vod_id": "none", "vod_name": "现在没人开播", "vod_pic": "",
                         "vod_remarks": "手机探活被限流，按 " + snap_text + " 快照没人开播；打开空间刷新状态后再回来"}]
        else:
            out += [{"vod_id": s["web_rid"], "vod_name": s["name"], "vod_pic": "",
                     "vod_remarks": "状态未知，点开试试"} for s in unknown]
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
        for timeout in (12, 15):
            try:
                streams = resolve(web_rid, use_cache=True, timeout=timeout)
                break
            except Exception:
                time.sleep(1)
        if streams is None:
            snap = _load_snapshot()
            hint = "解析失败，关掉VPN或换个网络再试"
            if snap:
                live_map, snap_text = _snapshot_live(snap)
                if web_rid in live_map:
                    hint = "快照 " + snap_text + " 显示在播，但手机解析失败，关掉VPN或换个网络再试"
            return {"list": [{"vod_id": web_rid, "vod_name": room["name"] + "（解析失败）",
                              "vod_play_from": "直播",
                              "vod_play_url": hint + "$"}]}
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
