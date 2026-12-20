# -*- coding: utf-8 -*-
import re, html, json, time, urllib.request, urllib.parse
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider:
        def init(self, extend=""): pass
        def getName(self): return "抖音直播"

NAME = "抖音直播"
# 全部直播间：web_rid 是固定房间号，加主播在空间里加完重新发布即可。
# 列表只显示正在开播的，没开播的不出现，开播后刷新就会出现。
STREAMERS = [{"web_rid":"52349692163","name":"王楚淇直播间"},{"web_rid":"504448096643","name":"林树直播间"},{"web_rid":"411617302681","name":"予无直播间"},{"web_rid":"725644733082","name":"成成大王（三角洲行动）直播间"},{"web_rid":"417767430437","name":"可是X无解（打野英雄海）直播间"},{"web_rid":"163732685750","name":"王者荣耀天梯直播间"},{"web_rid":"563679139359","name":"无念（虎天帝集团）直播间"},{"web_rid":"73542036368","name":"王权富贵（巅峰第一蒙恬）直播间"},{"web_rid":"856719312313","name":"FC新疆AR九直播间"},{"web_rid":"76085773947","name":"小软日记（尊师陈伯）直播间"},{"web_rid":"902975719509","name":"小东直播间"},{"web_rid":"797971992813","name":"王者荣耀孔乙己（游走万花筒）直播间"},{"web_rid":"305249978869","name":"南荔直播间"},{"web_rid":"244817214032","name":"佳尤（单挑教父）中午12点播直播间"},{"web_rid":"116707531044","name":"猪猪小悠直播间"},{"web_rid":"921169302662","name":"陈伯(全能王)直播间"},{"web_rid":"615189692839","name":"陈泽直播间"}]
# 服务器每 1 分钟查开播并更新这个名单文件，列表优先读它；
# 文件里还带当场场次 room_id，点开时手机拿它现解析新鲜线路
STATUS_URLS = ["https://gh-proxy.com/https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json","https://raw.githubusercontent.com/qiukunb/-/main/douyin/status.json"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0"
UA_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
UA_ANDROID = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36"
REFERER = "https://live.douyin.com/"
_cache = {}  # web_rid -> (时间, 当场线路)，列表探活缓存 90 秒；点开不吃缓存现解析

def fetch(url, timeout=10, ua=None):
    req = urllib.request.Request(url, headers={"User-Agent": ua or UA, "Referer": REFERER})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")

def _sort_streams(out):
    order = {"uhd": 0, "hd": 1, "sd": 2, "md": 3, "ld": 4}
    seen = set()
    uniq = []
    for name, url in out:
        q = name.split("-")[0]
        if q in seen:
            continue
        seen.add(q)
        uniq.append((name, url))
    uniq.sort(key=lambda x: order.get(x[0].split("-")[0], 9))
    # 有 uhd/hd/sd 就不列 md/ld，跟以前一样只给三档
    preferred = [x for x in uniq if x[0].split("-")[0] in ("uhd", "hd", "sd")]
    return preferred or uniq

def _parse_reflow(reflow):
    # reflow 页解析当场线路（只留 uhd/hd/sd，实在只有 md/ld 也用）
    out = []
    mm = re.search(r'hlsResolution="(\[.*?\])"', reflow)
    if mm:
        try:
            for it in json.loads(mm.group(1)):
                if it.get("url") and it.get("quality") in ("uhd", "hd", "sd", "md", "ld"):
                    u = it["url"]
                    if u.startswith("//"):
                        u = "https:" + u
                    elif u.startswith("http://"):
                        u = "https://" + u[7:]
                    out.append((it["quality"] + "-m3u8", u))
        except Exception:
            out = []
    if not out:
        # 桌面 UA 下 reflow 页没有 hlsResolution，线路在转义 JSON 的
        # data.<画质>.main.hls 里，直接扫 _<画质>.m3u8 链接；游戏直播
        # （thirdgame）是 _uhd/index.m3u8 形式，也要扫到
        text = reflow.replace("\\u0026", "&").replace("\\/", "/")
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
    return _sort_streams(out)

def _resolve_room(room_id, ua):
    # 直查当场场次 reflow 页现解析线路：不经过直播页，不吃验证码拦截，
    # 线路是按手机自己的网络签发的（服务器签发的线路手机播可能 403）
    reflow = html.unescape(fetch("https://webcast.amemv.com/douyin/webcast/reflow/" + room_id, ua=ua))
    return _parse_reflow(reflow)

def _discover_room(web_rid):
    # 去直播页找当前场次 roomId：iPhone UA 先试（页面小、原版就是它），
    # 被验证码拦了换桌面/安卓 UA 再试
    for ua in (UA_IPHONE, UA, UA_ANDROID):
        try:
            page = fetch("https://live.douyin.com/" + web_rid, ua=ua)
            m = re.search(r'roomId\D{0,8}?(\d{15,})', page)
            if m:
                return m.group(1)
        except Exception:
            pass
    return ""

def resolve(web_rid, use_cache=False):
    # 返回当场线路列表；空列表 = 没解析到（没开播或被拦）
    if use_cache:
        hit = _cache.get(web_rid)
        if hit and time.time() - hit[0] < 90:
            return hit[1]
    room_id = _discover_room(web_rid)
    if not room_id:
        return []
    for ua in (UA_IPHONE, UA):
        try:
            out = _resolve_room(room_id, ua)
            if out:
                _cache[web_rid] = (time.time(), out)
                return out
        except Exception:
            pass
    return []

def _probe(s):
    try:
        return s, resolve(s["web_rid"])
    except Exception:
        return s, []

def _fetch_status_from(url):
    try:
        # 秒级防缓存：点开要拿最新 room_id，分钟级参数会吃到旧文件
        data = json.loads(fetch(url + "?t=" + str(int(time.time())), timeout=8))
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

def _status_entry(web_rid):
    # 读状态文件里这个人的当场 room_id 和服务器线路。第一条线路可能
    # 缓存了旧文件（没 room_id），两条都读、互相补齐再返回
    room_id = ""
    streams = []
    for url in STATUS_URLS:
        data = _fetch_status_from(url)
        if data is None:
            continue
        for s in data.get("streamers") or []:
            if str(s.get("web_rid")) == web_rid and s.get("live"):
                if not room_id:
                    room_id = str(s.get("room_id") or "")
                if not streams:
                    out = []
                    for it in s.get("streams") or []:
                        if it.get("url") and it.get("quality") in ("uhd", "hd", "sd", "md", "ld"):
                            u = it["url"]
                            if u.startswith("//"):
                                u = "https:" + u
                            out.append((it["quality"] + "-m3u8", u))
                    streams = _sort_streams(out)
        if room_id and streams:
            break
    return room_id, streams

def _check_stream(url):
    # 用播放器同款请求头在手机上验一遍这条线路：播放列表 -> 变体
    # -> 分片，任一步 403/404 就判它在手机上播不了，换下一条
    def _get(target, extra=None):
        headers = {"User-Agent": UA, "Referer": REFERER}
        if extra:
            headers.update(extra)
        req = urllib.request.Request(target, headers=headers)
        with urllib.request.urlopen(req, timeout=3) as r:
            return r.status, r.read(65536)
    try:
        status, body = _get(url)
        if status != 200 or b"#EXTM3U" not in body:
            return False
        text = body.decode("utf-8", "ignore")
        lines = [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
        if not lines:
            return False
        if "#EXT-X-STREAM-INF" in text:
            variant = urllib.parse.urljoin(url, lines[0])
            status, body = _get(variant)
            if status != 200:
                return False
            text = body.decode("utf-8", "ignore")
            lines = [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
            if not lines:
                return False
            seg = urllib.parse.urljoin(variant, lines[-1])
        else:
            seg = urllib.parse.urljoin(url, lines[-1])
        status, body = _get(seg, {"Range": "bytes=0-1023"})
        return status in (200, 206) and len(body) > 0
    except Exception:
        return False

def _validated(groups):
    # groups = [(组名, [(画质名, url), ...]), ...]，并行验活全部线路。
    # 验通的组排前面（组内只留验通的画质，播放器自动播第一条就是
    # 能播的）；全没验通的组不丢弃、排后面作备用标签。返回
    # (排好序的组, 有没有任一组验通)
    # 快路径：第一组最高清验通就直接返回（其余组原样作备用标签），
    # 不用把十几条线路全验一遍，点开不用等太久；最高清 403 才全验
    if groups and groups[0][1] and _check_stream(groups[0][1][0][1]):
        return groups, True
    # 快路径已验过第一组最高清且没通，全验时不再重复验它
    pre_failed = (0, groups[0][1][0][0]) if groups and groups[0][1] else None
    jobs = []
    for gi, group in enumerate(groups):
        for name, url in group[1]:
            if (gi, name) != pre_failed:
                jobs.append((gi, name, url))
    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=6) as ex:
            results = list(ex.map(lambda j: _check_stream(j[2]), jobs))
    except Exception:
        results = [_check_stream(j[2]) for j in jobs]
    ok = set()
    for job, passed in zip(jobs, results):
        if passed:
            ok.add((job[0], job[1]))
    good = []
    bad = []
    for gi, group in enumerate(groups):
        passed = [(n, u) for n, u in group[1] if (gi, n) in ok]
        if passed:
            good.append((group[0], passed))
        elif group[1]:
            bad.append(group)
    return good + bad, bool(good)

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
        # 点开现解析，不吃缓存：先拿状态文件里的当场 room_id 在手机
        # 直查 reflow 现解析两组线路（iPhone UA 一组、桌面 UA 一组，
        # 拿到的 CDN 节点不同），服务器线路作第三组。每条都验活，
        # 403 的剔掉，验通的排前面自动播，其余作备用标签可手动切。
        room_id, server_streams = _status_entry(web_rid)
        if not room_id:
            room_id = _discover_room(web_rid)
        groups = []
        if room_id:
            def _try_resolve(pair):
                try:
                    return pair[0], _resolve_room(room_id, pair[1])
                except Exception:
                    return pair[0], []
            pairs = [("直播", UA_IPHONE), ("备用线路", UA)]
            try:
                from concurrent.futures import ThreadPoolExecutor
                with ThreadPoolExecutor(max_workers=2) as ex:
                    resolved = list(ex.map(_try_resolve, pairs))
            except Exception:
                resolved = [_try_resolve(p) for p in pairs]
            for gname, streams in resolved:
                if streams and all(streams[0][1] != g[1][0][1] for g in groups):
                    groups.append((gname, streams))
        if server_streams and all(server_streams[0][1] != g[1][0][1] for g in groups):
            groups.append(("服务器线路", server_streams))
        if not groups:
            try:
                streams = resolve(web_rid)
            except Exception:
                streams = []
            if streams:
                groups = [("直播", streams)]
        if not groups:
            return {"list": [{"vod_id": web_rid, "vod_name": room["name"] + "（未开播）",
                              "vod_play_from": "直播", "vod_play_url": "未开播$"}]}
        groups, any_ok = _validated(groups)
        if not any_ok:
            # 一组都没验通：可能状态文件里的场次已经换了，去直播页
            # 找新场次再现解析一组，验通就排最前面
            fresh_room = _discover_room(web_rid)
            if fresh_room and fresh_room != room_id:
                try:
                    streams = _resolve_room(fresh_room, UA_IPHONE)
                except Exception:
                    streams = []
                if streams:
                    fresh_groups, fresh_ok = _validated([("直播", streams)])
                    if fresh_ok:
                        groups = fresh_groups + groups
        play_from = "$$$".join(g[0] for g in groups)
        play_url = "$$$".join("#".join("%s$%s" % (name, url) for name, url in g[1]) for g in groups)
        return {"list": [{"vod_id": web_rid, "vod_name": room["name"], "vod_pic": "",
                          "vod_play_from": play_from, "vod_play_url": play_url}]}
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
