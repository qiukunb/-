import gzip
import hashlib
import json
import threading
import time
import urllib.parse
import urllib.request
try:
    import base.spider
except Exception:
    class _B:
        class spider:
            class Spider:
                pass
    base = _B()
API = "https://api.ikz66r8.xyz"
SITE = "https://www.mwx43zd.xyz"
STREAM = "https://xkm.m3.arvfiss.top"
def _fast_host(u):
    return str(u or "").replace("://xkmts.djycmc.com/", "://xkm.m3.arvfiss.top/")
_KEY = b"x;j/6olSp})&{ZJD"
_IV = b"znbV%$JN5olCpt<c"
_SALT = 'ohI}-bFpD*z8)W7~REusVa]U`YKQ=[C1&XZ."n5:dl<{?@J6NkO+f%c^"$tevxB>j2M_9;G#y3Tw|gL/HS,Pqr0!Ami(49Y_.~Tan#z{5ZLO,_E(7!vJ^HC5_{Xq5$z*'
_CATS = [("2", "最新"), ("9", "付费"), ("vip", "VIP专享"), ("1", "精选"), ("11", "原创"), ("3", "热门")]
_VIP_TAGS = [(31, 22), (16, 10), (30, 12), (1, 466), (2, 390), (3, 1753), (5, 1779), (6, 2568), (7, 1045), (8, 222), (9, 4690), (10, 705), (11, 7), (14, 1000), (15, 32), (17, 106)]
_VIP_TOTAL = 14807
_PAID_BASE = 10726
_PAID_TOTAL = 417205
_NEXT_START = {}
_CACHE = {}
_ITEMS = {}
_INFO = {}
_INFO_AT = {}
_PAGES = {}
_PAGE_SIZE = 120
_RELAY = {}
_RELAY_PORT = [0]
_PLAYLIST = {}
_EXPAND = {}
_PREFETCH = set()
_PREFETCH_EV = {}
_SEG_CACHE = {}
_MP4_CACHE = {}
_MP4_TOTAL = {}
_MP4_ACTIVE = [0]
_MP4_TOTAL_LOCK = threading.Lock()
_MP4_PREFETCHED = set()
_RELAY_VID = {}
_PREFETCH_SEM = threading.Semaphore(2)
_VID_TOKEN = {}
_INFO_LOCKS = {}
_REC_WARM = [False]
_PROBE = {}
_REC_LOCK = threading.Lock()
_PAGE_LOCKS = {}
_LIST_LOCKS = {}
_WARM_AT = [0]
_REC_REFRESH = [False]
_REC_EV = [None]
_REC_FAIL = [0]
_COVER_WARM = set()
_COVER_SEM = threading.Semaphore(3)
_LIST_FAIL = {}
_FAST_AES = [None]
_LOCK = threading.Lock()
_SBOX = []
_ISBOX = []
_MUL = {}
def _aes_init():
    if _SBOX:
        return
    exp = [0] * 256
    lg = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        lg[x] = i
        x ^= ((x << 1) ^ (0x11b if x & 0x80 else 0)) & 0xff
        x &= 0xff
    def rotl(b, n):
        return ((b << n) | (b >> (8 - n))) & 0xff
    for a in range(256):
        inv = 0 if a == 0 else exp[(255 - lg[a]) % 255]
        s = inv ^ rotl(inv, 1) ^ rotl(inv, 2) ^ rotl(inv, 3) ^ rotl(inv, 4) ^ 0x63
        _SBOX.append(s)
        _ISBOX.append(0)
    for i, s in enumerate(_SBOX):
        _ISBOX[s] = i
    def gmul(a, b):
        return exp[(lg[a] + lg[b]) % 255] if a and b else 0
    for n in (2, 3, 9, 11, 13, 14):
        _MUL[n] = [gmul(a, n) for a in range(256)]
def _expand(key):
    hit = _EXPAND.get(key)
    if hit:
        return hit
    _aes_init()
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[i * 4:(i + 1) * 4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = [_SBOX[t[1]] ^ rcon, _SBOX[t[2]], _SBOX[t[3]], _SBOX[t[0]]]
            rcon = _MUL[2][rcon]
        elif nk > 6 and i % nk == 4:
            t = [_SBOX[c] for c in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    _EXPAND[key] = (w, nr)
    return w, nr
def _aes_block(data, key, decrypt):
    w, nr = _expand(key)
    s = [[data[r + 4 * c] for c in range(4)] for r in range(4)]
    def add_rk(r):
        for c in range(4):
            for row in range(4):
                s[row][c] ^= w[r * 4 + c][row]
    if not decrypt:
        add_rk(0)
        for r in range(1, nr + 1):
            s = [[_SBOX[s[row][c]] for c in range(4)] for row in range(4)]
            s = [[s[row][(c + row) % 4] for c in range(4)] for row in range(4)]
            if r < nr:
                out = [[0] * 4 for _ in range(4)]
                for c in range(4):
                    a = [s[row][c] for row in range(4)]
                    out[0][c] = _MUL[2][a[0]] ^ _MUL[3][a[1]] ^ a[2] ^ a[3]
                    out[1][c] = a[0] ^ _MUL[2][a[1]] ^ _MUL[3][a[2]] ^ a[3]
                    out[2][c] = a[0] ^ a[1] ^ _MUL[2][a[2]] ^ _MUL[3][a[3]]
                    out[3][c] = _MUL[3][a[0]] ^ a[1] ^ a[2] ^ _MUL[2][a[3]]
                s = out
            add_rk(r)
    else:
        add_rk(nr)
        for r in range(nr - 1, -1, -1):
            s = [[s[row][(c - row) % 4] for c in range(4)] for row in range(4)]
            s = [[_ISBOX[s[row][c]] for c in range(4)] for row in range(4)]
            add_rk(r)
            if r > 0:
                out = [[0] * 4 for _ in range(4)]
                for c in range(4):
                    a = [s[row][c] for row in range(4)]
                    out[0][c] = _MUL[14][a[0]] ^ _MUL[11][a[1]] ^ _MUL[13][a[2]] ^ _MUL[9][a[3]]
                    out[1][c] = _MUL[9][a[0]] ^ _MUL[14][a[1]] ^ _MUL[11][a[2]] ^ _MUL[13][a[3]]
                    out[2][c] = _MUL[13][a[0]] ^ _MUL[9][a[1]] ^ _MUL[14][a[2]] ^ _MUL[11][a[3]]
                    out[3][c] = _MUL[11][a[0]] ^ _MUL[13][a[1]] ^ _MUL[9][a[2]] ^ _MUL[14][a[3]]
                s = out
    return bytes(s[r][c] for c in range(4) for r in range(4))
def _aes_cbc_fast(data, key, iv, decrypt):
    mode = _FAST_AES[0]
    if mode is None:
        mode = "pure"
        try:
            from java import jclass
            _FAST_AES.append((jclass("javax.crypto.Cipher"), jclass("javax.crypto.spec.SecretKeySpec"), jclass("javax.crypto.spec.IvParameterSpec")))
            mode = "javax"
        except Exception:
            try:
                import ctypes
                import ctypes.util
                lib = None
                for name in ("libcrypto.so", ctypes.util.find_library("crypto")):
                    if name:
                        try:
                            lib = ctypes.CDLL(name)
                            break
                        except Exception:
                            pass
                if lib is not None and hasattr(lib, "AES_cbc_encrypt"):
                    lib.AES_set_encrypt_key.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
                    lib.AES_set_decrypt_key.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
                    lib.AES_cbc_encrypt.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
                    _FAST_AES.append((ctypes, lib))
                    mode = "ctypes"
            except Exception:
                pass
        _FAST_AES[0] = mode
    if mode == "javax":
        try:
            Cipher, SecretKeySpec, IvParameterSpec = _FAST_AES[1]
            cipher = Cipher.getInstance("AES/CBC/NoPadding")
            cipher.init(2 if decrypt else 1, SecretKeySpec(bytes(key), "AES"), IvParameterSpec(bytes(iv)))
            return bytes(cipher.doFinal(bytes(data)))
        except Exception:
            _FAST_AES[0] = "pure"
            return None
    if mode == "ctypes":
        try:
            ctypes, lib = _FAST_AES[1]
            ks = ctypes.create_string_buffer(244)
            key_buf = ctypes.create_string_buffer(bytes(key), len(key))
            setter = lib.AES_set_decrypt_key if decrypt else lib.AES_set_encrypt_key
            if setter(key_buf, len(key) * 8, ks) != 0:
                raise ValueError("key")
            data_buf = ctypes.create_string_buffer(bytes(data), len(data))
            iv_buf = ctypes.create_string_buffer(bytes(iv), len(iv))
            out = ctypes.create_string_buffer(len(data))
            lib.AES_cbc_encrypt(data_buf, out, len(data), ks, iv_buf, 0 if decrypt else 1)
            return out.raw
        except Exception:
            _FAST_AES[0] = "pure"
            return None
    return None
def _aes_cbc(data, key, iv, decrypt):
    if data and len(data) % 16 == 0:
        fast = _aes_cbc_fast(data, key, iv, decrypt)
        if fast is not None and len(fast) == len(data):
            return fast
    out = b""
    prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i + 16]
        if decrypt:
            dec = _aes_block(blk, key, True)
            out += bytes(dec[j] ^ prev[j] for j in range(16))
            prev = blk
        else:
            x = bytes(blk[j] ^ prev[j] for j in range(16))
            prev = _aes_block(x, key, False)
            out += prev
    return out

def _enc_text(text):
    data = text.encode()
    pad = 16 - len(data) % 16
    data += bytes([pad]) * pad
    return _aes_cbc(data, _KEY, _IV, False).hex().upper()
def _dec_text(hexs):
    data = _aes_cbc(bytes.fromhex(hexs.strip()), _KEY, _IV, True)
    return data[:-data[-1]].decode("utf-8", "ignore")
def _api(path, params, timeout=10):
    params = dict(params)
    q = "&".join(urllib.parse.quote(str(k), safe="") + "=" + urllib.parse.quote(str(params[k]), safe="") for k in sorted(params))
    params["signature"] = hashlib.md5((q + _SALT).encode()).hexdigest().upper()
    body = urllib.parse.urlencode({"data": _enc_text(json.dumps(params, separators=(",", ":"))), "device_version": "h5", "device_type": "", "version_code": "1.0", "device": "h5", "api_token": "", "c_name": "developer-default"}).encode()
    req = urllib.request.Request(API + path, data=body, headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "User-Agent": "Mozilla/5.0", "Origin": SITE, "Referer": SITE + "/"})
    raw = urllib.request.urlopen(req, timeout=timeout).read()
    if raw[:1] == b"\x1f":
        raw = gzip.decompress(raw)
    return json.loads(_dec_text(raw.decode()))
def _cover_stream(cover):
    if cover and "/cover/" in cover:
        path = cover.split("/cover/", 1)[1].rsplit(".", 1)[0]
        return STREAM + "/uploads/video/" + path + "_wm.mp4/index.m3u8"
    if cover and "vip.cover" in cover:
        return cover.rsplit(".", 1)[0] + ".mp4"
    return ""
def _warm_covers(items):
    todo = []
    for it in items[:12]:
        u = it.get("vod_pic") or ""
        if u.startswith("http") and u not in _COVER_WARM:
            _COVER_WARM.add(u)
            todo.append(u)
    if len(_COVER_WARM) > 2000:
        _COVER_WARM.clear()
        _COVER_WARM.update(todo)
    def run(u):
        with _COVER_SEM:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-511"})
                with urllib.request.urlopen(req, timeout=1.8) as r:
                    r.read(512)
            except Exception:
                pass
    for u in todo:
        threading.Thread(target=run, args=(u,), daemon=True).start()
def _item(x):
    vid = str(x.get("id") or "")
    cover = x.get("cover") or ""
    if not vid or not cover:
        return None
    if any(k in str(x.get("title") or "") for k in ("萝莉", "幼女", "未成年", "小学生", "初中生", "小女孩", "儿童", "幼童")):
        return None
    _ITEMS[vid] = x
    remarks = []
    if x.get("gold"):
        remarks.append(str(x["gold"]) + "金币")
    if x.get("play_time"):
        remarks.append(str(x["play_time"]))
    if x.get("nickname"):
        remarks.append(str(x["nickname"]))
    return {"vod_id": vid, "vod_name": x.get("title") or vid, "vod_pic": cover, "vod_remarks": " ".join(remarks)}
def _cover_date(cover):
    parts = str(cover or "").split("/cover/")
    if len(parts) < 2:
        return ""
    return parts[1].split("/", 1)[0]
def _playable(x):
    if not x.get("gold"):
        return True
    return _cover_date(x.get("cover")) <= "20261019"
def _cover_ok(x):
    cover = str(x.get("cover") or "")
    if not cover.startswith("http"):
        return False
    try:
        req = urllib.request.Request(cover, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-15"})
        with urllib.request.urlopen(req, timeout=1.8) as r:
            if r.status not in (200, 206):
                return None
            data = r.read(16)
        if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or data[:4] in (b"GIF8", b"RIFF") or data[:2] == b"BM":
            return True
        return False
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return False
        return None
    except Exception:
        return None
def _cache_clear_keep_rec():
    rec = _CACHE.get(("rec", 1))
    _CACHE.clear()
    if rec and rec[1]:
        _CACHE[("rec", 1)] = rec
def _probe_ok(x):
    vid = str(x.get("id") or "")
    hit = _PROBE.get(vid)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    if not vid:
        return None
    cover_state = _cover_ok(x)
    if cover_state is False:
        _PROBE[vid] = (time.time(), False)
        _cache_clear_keep_rec()
        return False
    date = _cover_date(x.get("cover"))
    url = ""
    if "vip.cover" in str(x.get("cover") or ""):
        url = _cover_stream(x.get("cover") or "")
    elif date and date <= "20261019":
        url = _cover_stream(x.get("cover") or "")
    else:
        try:
            r = _api("/api/video/info", {"video_id": int(vid)}, timeout=1.8)
        except Exception:
            return None
        vi = ((r.get("data") or {}).get("video_info") or {}) if isinstance(r, dict) else {}
        if vi:
            _INFO[vid] = vi
            _INFO_AT[vid] = time.time()
            url = vi.get("m3u8_url") or vi.get("vip_m3u8_url") or ""
            if not url:
                _PROBE[vid] = (time.time(), False)
                _cache_clear_keep_rec()
                return False
        else:
            msg = str((r or {}).get("msg") or (r or {}).get("message") or "")
            if "付费" in msg or "VIP" in msg:
                _PROBE[vid] = (time.time(), False)
                _cache_clear_keep_rec()
                return False
            return None
    if not url:
        return None
    try:
        if url.endswith(".mp4"):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-15"})
            with urllib.request.urlopen(req, timeout=1.8) as r:
                ok = r.status in (200, 206)
                crange = r.headers.get("Content-Range") or ""
                if "/" in crange and crange.rsplit("/", 1)[-1].isdigit():
                    _MP4_TOTAL[url] = int(crange.rsplit("/", 1)[-1])
                data = r.read(16) if ok else b""
            if ok and (len(data) < 8 or data[4:8] not in (b"ftyp", b"styp", b"moov", b"free", b"skip", b"mdat", b"wide", b"pnot")):
                ok = False
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-16383"})
            with urllib.request.urlopen(req, timeout=1.8) as r:
                if r.status not in (200, 206):
                    return None
                text = r.read(16384).decode("utf-8", "ignore")
            ok = "#EXTM3U" in text and "#EXTINF" in text
            if ok:
                key_url = ""
                seg_url = ""
                for line in text.splitlines():
                    line = line.strip()
                    if 'URI="' in line and not key_url:
                        key_url = urllib.parse.urljoin(url, line.split('URI="', 1)[1].split('"', 1)[0])
                    elif line and not line.startswith("#") and not seg_url:
                        seg_url = urllib.parse.urljoin(url, line)
                if not seg_url:
                    ok = False
                else:
                    deep = {}
                    def fetch_deep(name, u, rng, want):
                        try:
                            rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Range": rng})
                            with urllib.request.urlopen(rq, timeout=1.8) as rr:
                                if rr.status not in (200, 206):
                                    deep[name] = None
                                    return
                                deep[name] = len(rr.read(want)) >= (16 if name == "key" else 188)
                        except urllib.error.HTTPError as e:
                            deep[name] = False if e.code in (404, 410) else None
                        except Exception:
                            deep[name] = None
                    ths = [threading.Thread(target=fetch_deep, args=("seg", _fast_host(seg_url), "bytes=0-4095", 4096), daemon=True)]
                    if key_url:
                        ths.append(threading.Thread(target=fetch_deep, args=("key", _fast_host(key_url), "bytes=0-15", 16), daemon=True))
                    for th in ths:
                        th.start()
                    deadline = time.time() + 1.9
                    for th in ths:
                        left = deadline - time.time()
                        if left <= 0:
                            break
                        th.join(left)
                    if deep.get("seg") is False or deep.get("key") is False:
                        ok = False
                    elif deep.get("seg") is not True or (key_url and deep.get("key") is not True):
                        return None
        if ok and cover_state is not True:
            return None
        _PROBE[vid] = (time.time(), ok)
        if not ok:
            _cache_clear_keep_rec()
        return ok
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            _PROBE[vid] = (time.time(), False)
            _cache_clear_keep_rec()
            return False
        return None
    except Exception:
        return None
def _filter_dead(pairs, wait=4, strict_fill=0, stats=None):
    if not pairs:
        if stats is not None:
            stats["confirmed"] = 0
            stats["unknown"] = 0
        return pairs
    pairs = [(x, it) for x, it in pairs if not (_PROBE.get(str(x.get("id") or "")) and not _PROBE[str(x.get("id") or "")][1] and time.time() - _PROBE[str(x.get("id") or "")][0] < 900)]
    results = {}
    def run(x):
        try:
            results[str(x.get("id") or "")] = _probe_ok(x)
        except Exception:
            results[str(x.get("id") or "")] = None
    threads = []
    sem = threading.Semaphore(48)
    def guarded(x):
        with sem:
            run(x)
    for x, it in pairs:
        hit = _PROBE.get(str(x.get("id") or ""))
        if hit and time.time() - hit[0] < 900:
            results[str(x.get("id") or "")] = hit[1]
            continue
        th = threading.Thread(target=guarded, args=(x,), daemon=True)
        th.start()
        threads.append(th)
    deadline = time.time() + wait
    while time.time() < deadline:
        if strict_fill and sum(1 for v in results.values() if v is True) >= strict_fill:
            break
        if len(results) >= len(pairs):
            break
        time.sleep(0.03)
    confirmed = [(x, it) for x, it in pairs if results.get(str(x.get("id") or "")) is True]
    unknown = [(x, it) for x, it in pairs if results.get(str(x.get("id") or "")) is None]
    if stats is not None:
        stats["confirmed"] = len(confirmed)
        stats["unknown"] = len(unknown)
    if strict_fill and len(confirmed) >= strict_fill:
        return confirmed
    return [(x, it) for x, it in pairs if results.get(str(x.get("id") or "")) is not False]
def _raw_page(typ, page, timeout=10, per_page=200):
    key = (typ, page, per_page)
    hit = _PAGES.get(key)
    if hit and time.time() - hit[0] < 600:
        return hit[1]
    lock = _PAGE_LOCKS.setdefault(key, threading.Lock())
    with lock:
        hit = _PAGES.get(key)
        if hit and time.time() - hit[0] < 600:
            return hit[1]
        return _raw_page_load(typ, page, timeout, per_page, key)
def _raw_page_load(typ, page, timeout, per_page, key):
    r = None
    last = None
    cap = 2.2 if per_page <= 40 else min(12, max(4, per_page / 80))
    for _ in range(1 if per_page >= 500 else 2):
        try:
            if str(typ).startswith("vip"):
                params = {"type": 10, "page": page, "perPage": per_page, "tag_id": int(str(typ)[3:])}
            else:
                params = {"type": int(typ), "page": page, "perPage": per_page}
            r = _api("/api/video/index", params, timeout=min(timeout, cap))
            break
        except Exception as e:
            last = e
    if r is None:
        if per_page > 40 and str(typ) != "1":
            ratio = per_page // 40
            subs = {}
            def load_sub(n):
                try:
                    subs[n] = _raw_page(typ, n, timeout=timeout, per_page=40)
                except Exception:
                    subs[n] = []
            ths = [threading.Thread(target=load_sub, args=(n,), daemon=True) for n in range((page - 1) * ratio + 1, page * ratio + 1)]
            for th in ths:
                th.start()
            for th in ths:
                th.join(2.8)
            real = []
            for n in sorted(subs):
                real.extend(subs[n])
            if real:
                _PAGES[key] = (time.time(), real)
                return real
        raise last
    lst = ((r.get("data") or {}).get("video_list") or []) if isinstance(r, dict) else []
    real = [x for x in lst if x.get("type") == 1]
    _PAGES[key] = (time.time(), real)
    return real
def _list_type(typ, pg):
    key = (typ, pg)
    hit = _CACHE.get(key)
    if hit and hit[1]:
        if time.time() - hit[0] < 600:
            _warm_covers(hit[1])
            return hit[1]
        def refresh():
            lock = _LIST_LOCKS.setdefault(key, threading.Lock())
            if lock.acquire(blocking=False):
                try:
                    _list_type_load(typ, pg)
                except Exception:
                    pass
                finally:
                    lock.release()
        threading.Thread(target=refresh, daemon=True).start()
        _warm_covers(hit[1])
        return hit[1]
    if time.time() - _LIST_FAIL.get(key, 0) < 15:
        return []
    lock = _LIST_LOCKS.setdefault(key, threading.Lock())
    with lock:
        hit = _CACHE.get(key)
        if hit and hit[1] and time.time() - hit[0] < 600:
            return hit[1]
        if time.time() - _LIST_FAIL.get(key, 0) < 15:
            return []
        out = _list_type_load(typ, pg)
        _warm_covers(out)
        if not out:
            _LIST_FAIL[key] = time.time()
        return out
def _finish_window(typ, pg, cand, started, exhausted):
    window = cand[:220]
    pos = {}
    for x, it, pp in window:
        pos[it["vod_id"]] = pp
    stats = {}
    wait = max(0.6, min(1.5, 5 - (time.time() - started)))
    pairs = _filter_dead([(x, it) for x, it, pp in window], wait=wait, strict_fill=_PAGE_SIZE, stats=stats)
    items = [it for x, it in pairs][:_PAGE_SIZE]
    if items:
        _NEXT_START[(typ, pg + 1)] = pos.get(items[-1]["vod_id"], 0) + 1
        if stats.get("confirmed", 0) >= _PAGE_SIZE or stats.get("unknown", 0) == 0 or exhausted:
            _CACHE[(typ, pg)] = (time.time(), items)
    return items
def _list_vip_load(pg):
    if pg > (_VIP_TOTAL + _PAGE_SIZE - 1) // _PAGE_SIZE:
        return []
    started = time.time()
    start = _NEXT_START.get(("vip", pg), (pg - 1) * _PAGE_SIZE)
    segs = []
    acc = 0
    for tag, cnt in _VIP_TAGS:
        segs.append((tag, acc, acc + cnt))
        acc += cnt
    jobs = {}
    pos = start
    want_end = min(_VIP_TOTAL, start + 420)
    while pos < want_end:
        seg = None
        for tag, a, b in segs:
            if a <= pos < b:
                seg = (tag, a, b)
                break
        if not seg:
            break
        tag, a, b = seg
        local = pos - a
        chunk = local // 40 + 1
        jobs.setdefault(("vip" + str(tag), chunk), None)
        pos = min(want_end, b, a + chunk * 40)
    got = {}
    def load(job):
        try:
            got[job] = _raw_page(job[0], job[1], timeout=6, per_page=40)
        except Exception:
            got[job] = []
    threads = [threading.Thread(target=load, args=(job,), daemon=True) for job in jobs]
    for th in threads:
        th.start()
    for th in threads:
        left = started + 6 - time.time()
        if left <= 0:
            break
        th.join(left)
    cand = []
    seen = set()
    pos = start
    while pos < want_end and len(cand) < 240:
        seg = None
        for tag, a, b in segs:
            if a <= pos < b:
                seg = (tag, a, b)
                break
        if not seg:
            break
        tag, a, b = seg
        local = pos - a
        chunk = local // 40 + 1
        raw = got.get(("vip" + str(tag), chunk)) or []
        off = local - (chunk - 1) * 40
        take = min(len(raw) - off, b - pos, want_end - pos)
        if take <= 0:
            pos = min(want_end, b, a + chunk * 40)
            continue
        for i in range(take):
            x = raw[off + i]
            hit = _PROBE.get(str(x.get("id") or ""))
            if hit and not hit[1] and time.time() - hit[0] < 900:
                continue
            it = _item(x)
            if it and it["vod_id"] not in seen:
                seen.add(it["vod_id"])
                cand.append((x, it, pos + i))
        pos += take
    return _finish_window("vip", pg, cand, started, pos >= _VIP_TOTAL)
def _list_paid_load(pg):
    if pg > (_PAID_TOTAL + _PAGE_SIZE - 1) // _PAGE_SIZE:
        return []
    started = time.time()
    start = _NEXT_START.get(("9", pg), _PAID_BASE + (pg - 1) * _PAGE_SIZE)
    cand = []
    seen = set()
    raw_pos = start
    exhausted = False
    for _round in range(3):
        first_page = raw_pos // 200 + 1
        pages = list(range(first_page, first_page + 4))
        got = {}
        def load(pgno):
            try:
                got[pgno] = _raw_page("9", pgno, timeout=8, per_page=200)
            except Exception:
                got[pgno] = []
        threads = [threading.Thread(target=load, args=(n,), daemon=True) for n in pages]
        for th in threads:
            th.start()
        for th in threads:
            left = started + 6 - time.time()
            if left <= 0:
                break
            th.join(left)
        progressed = False
        for n in pages:
            raw = got.get(n) or []
            base = (n - 1) * 200
            if base + len(raw) <= raw_pos:
                continue
            if len(raw) < 200:
                exhausted = True
            for i, x in enumerate(raw):
                pp = base + i
                if pp < raw_pos:
                    continue
                progressed = True
                if not _playable(x):
                    continue
                hit = _PROBE.get(str(x.get("id") or ""))
                if hit and not hit[1] and time.time() - hit[0] < 900:
                    continue
                it = _item(x)
                if it and it["vod_id"] not in seen:
                    seen.add(it["vod_id"])
                    cand.append((x, it, pp))
            raw_pos = max(raw_pos, base + len(raw))
        if len(cand) >= 220 or exhausted or not progressed or time.time() > started + 6:
            break
    return _finish_window("9", pg, cand, started, exhausted)
def _list_big_load(typ, pg):
    key = (typ, pg)
    need = _PAGE_SIZE * pg
    target = need + 50
    started = time.time()
    jobs = []
    if typ == "1":
        per = min(3500, max(425, int(target * 2.5)))
        cached = [(k[2], v[1]) for k, v in list(_PAGES.items()) if k[0] == "1" and k[1] == 1 and k[2] >= per and time.time() - v[0] < 600]
        if cached:
            jobs = [(1, max(cached)[0])]
        else:
            jobs = [(1, per)]
    else:
        jobs = [(p, 200) for p in range(1, 5)]
    got = {}
    def load(job):
        page, per = job
        try:
            got[job] = _raw_page(typ, page, timeout=12, per_page=per)
        except Exception:
            got[job] = []
    threads = [threading.Thread(target=load, args=(job,), daemon=True) for job in jobs]
    for th in threads:
        th.start()
    deadline = started + 8
    for th in threads:
        left = deadline - time.time()
        if left <= 0:
            break
        th.join(left)
    if typ == "1" and not any(got.values()):
        try:
            got[(1, 200)] = _raw_page("1", 1, timeout=8, per_page=200)
            jobs = [(1, 200)]
        except Exception:
            pass
    pairs = []
    seen = set()
    for job in jobs:
        for x in got.get(job) or []:
            if not _playable(x):
                continue
            hit = _PROBE.get(str(x.get("id") or ""))
            if hit and not hit[1] and time.time() - hit[0] < 900:
                continue
            it = _item(x)
            if it and it["vod_id"] not in seen:
                seen.add(it["vod_id"])
                pairs.append((x, it))
    stats = {}
    wait = max(0.6, min(1.5, 9.5 - (time.time() - started)))
    pairs = _filter_dead(pairs, wait=wait, strict_fill=need, stats=stats)
    items = [it for x, it in pairs][(pg - 1) * _PAGE_SIZE:pg * _PAGE_SIZE]
    exhausted = typ == "3" and len(got) >= len(jobs)
    if items and (stats.get("confirmed", 0) >= need or stats.get("unknown", 0) == 0 or exhausted):
        _CACHE[key] = (time.time(), items)
    return items
def _list_type_load(typ, pg):
    if typ == "vip":
        return _list_vip_load(pg)
    if typ == "9":
        return _list_paid_load(pg)
    if typ in ("1", "3"):
        return _list_big_load(typ, pg)
    key = (typ, pg)
    need = _PAGE_SIZE * pg
    page = 270 if typ == "9" else 1
    pairs = []
    seen = set()
    batches = 0
    max_batches = pg * 10 + 12
    started = time.time()
    deadline = started + 3.5
    target = need + 50
    while len(pairs) < target and batches < max_batches:
        batch = list(range(page, page + 8))
        got = {}
        def load(pgno):
            try:
                got[pgno] = _raw_page(typ, pgno, per_page=40)
            except Exception:
                got[pgno] = []
        threads = [threading.Thread(target=load, args=(n,), daemon=True) for n in batch]
        for th in threads:
            th.start()
        for th in threads:
            left = deadline - time.time()
            if left <= 0:
                break
            th.join(left)
        if not any(got.values()):
            extra = time.time() + 1
            for th in threads:
                left = extra - time.time()
                if left <= 0:
                    break
                th.join(left)
        empty = True
        for n in batch:
            raw = got.get(n) or []
            if raw:
                empty = False
            for x in raw:
                if not _playable(x):
                    continue
                hit = _PROBE.get(str(x.get("id") or ""))
                if hit and not hit[1] and time.time() - hit[0] < 900:
                    continue
                it = _item(x)
                if it and it["vod_id"] not in seen:
                    seen.add(it["vod_id"])
                    pairs.append((x, it))
        page += len(batch)
        batches += 1
        if empty or time.time() > deadline:
            break
    stats = {}
    wait = max(0.6, min(1.5, 5 - (time.time() - started)))
    pairs = _filter_dead(pairs, wait=wait, strict_fill=need, stats=stats)
    items = [it for x, it in pairs][(pg - 1) * _PAGE_SIZE:pg * _PAGE_SIZE]
    if items and (stats.get("confirmed", 0) >= need or stats.get("unknown", 0) == 0):
        _CACHE[key] = (time.time(), items)
    return items
def _info(vid):
    vid = str(vid)
    if vid in _INFO and time.time() - _INFO_AT.get(vid, 0) < 600:
        return _INFO[vid]
    lock = _INFO_LOCKS.setdefault(vid, threading.Lock())
    with lock:
        if vid in _INFO and time.time() - _INFO_AT.get(vid, 0) < 600:
            return _INFO[vid]
        return _info_fetch(vid)
def _info_fetch(vid):
    result = {}
    done = threading.Event()
    def attempt():
        try:
            r = _api("/api/video/info", {"video_id": int(vid)}, timeout=3)
            vi = ((r.get("data") or {}).get("video_info") or {}) if isinstance(r, dict) else {}
            if vi and not done.is_set():
                result["vi"] = vi
                done.set()
                return
            msg = str((r or {}).get("msg") or (r or {}).get("message") or "")
            if ("付费" in msg or "VIP" in msg) and not done.is_set():
                result["vi"] = {}
                done.set()
        except Exception:
            pass
    threads = [threading.Thread(target=attempt, daemon=True) for _ in range(2)]
    for th in threads:
        th.start()
    done.wait(2)
    vi = result.get("vi") or {}
    if vi:
        _INFO[vid] = vi
        _INFO_AT[vid] = time.time()
        x = _ITEMS.get(vid) or {}
        _ITEMS[vid] = dict(x, **vi)
    return vi
def _stream_url(vid, force_info=False):
    x0 = _ITEMS.get(str(vid)) or {}
    if "vip.cover" in str(x0.get("cover") or ""):
        u = _cover_stream(x0.get("cover") or "")
        if u:
            return u
    probe = _PROBE.get(str(vid))
    if not force_info and not (probe and not probe[1]) and _cover_date(x0.get("cover")) and _cover_date(x0.get("cover")) <= "20261019":
        u = _cover_stream(x0.get("cover") or "")
        if u:
            return u
    vi = _info(vid)
    url = vi.get("m3u8_url") or vi.get("vip_m3u8_url") or ""
    if url:
        return url
    x = _ITEMS.get(str(vid)) or {}
    return _cover_stream(x.get("cover") or "") or _cover_stream(vi.get("cover") or "")
def _verify_stream(url, timeout=1.4):
    try:
        if url.endswith(".mp4"):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-4095"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                crange = r.headers.get("Content-Range") or ""
                if "/" in crange and crange.rsplit("/", 1)[-1].isdigit():
                    _MP4_TOTAL[url] = int(crange.rsplit("/", 1)[-1])
                return r.status in (200, 206) and len(r.read(4096)) >= 16
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-16383"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if r.status not in (200, 206):
                return False
            text = r.read(16384).decode("utf-8", "ignore")
        if "#EXTM3U" not in text or "#EXTINF" not in text:
            return False
        key_url = ""
        seg_url = ""
        for line in text.splitlines():
            line = line.strip()
            if 'URI="' in line and not key_url:
                key_url = urllib.parse.urljoin(url, line.split('URI="', 1)[1].split('"', 1)[0])
            elif line and not line.startswith("#") and not seg_url:
                seg_url = urllib.parse.urljoin(url, line)
        if not seg_url:
            return False
        got = {}
        def fetch_one(name, u, rng, want):
            try:
                rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Range": rng})
                with urllib.request.urlopen(rq, timeout=timeout) as rr:
                    got[name] = rr.status in (200, 206) and len(rr.read(want)) >= (16 if name == "key" else 188)
            except Exception:
                got[name] = False
        ths = [threading.Thread(target=fetch_one, args=("seg", _fast_host(seg_url), "bytes=0-4095", 4096), daemon=True)]
        if key_url:
            ths.append(threading.Thread(target=fetch_one, args=("key", _fast_host(key_url), "bytes=0-15", 16), daemon=True))
        for th in ths:
            th.start()
        deadline = time.time() + timeout
        for th in ths:
            left = deadline - time.time()
            if left <= 0:
                break
            th.join(left)
        return got.get("seg") is True and (not key_url or got.get("key") is True)
    except Exception:
        return False
def _best_stream(vid):
    started = time.time()
    primary = _stream_url(vid)
    if not primary:
        return primary
    hit = _PROBE.get(str(vid))
    if hit and hit[1] is True and time.time() - hit[0] < 900:
        return primary
    x = _ITEMS.get(str(vid)) or {}
    alt = _cover_stream(x.get("cover") or "")
    cands = [primary]
    if alt and alt != primary:
        cands.append(alt)
    results = {}
    def run(u):
        results[u] = _verify_stream(u)
    ths = [threading.Thread(target=run, args=(u,), daemon=True) for u in cands]
    for th in ths:
        th.start()
    deadline = time.time() + 1.5
    while time.time() < deadline:
        if results.get(primary):
            return primary
        for u in cands[1:]:
            if results.get(u):
                return u
        if len(results) >= len(cands):
            break
        time.sleep(0.05)
    if results.get(primary):
        return primary
    for u in cands[1:]:
        if results.get(u):
            return u
    if time.time() - started > 2.5:
        return primary
    try:
        fresh = _stream_url(vid, force_info=True)
    except Exception:
        fresh = ""
    if fresh and fresh not in cands:
        if time.time() - started < 3 and _verify_stream(fresh, timeout=1):
            return fresh
        return fresh
    return primary
def _warm_stream(vid):
    try:
        url = _stream_url(vid)
        if url and url.endswith(".mp4"):
            _start_relay()
            _mp4_prefetch(url)
        elif url:
            _verify_stream(url, timeout=1.2)
    except Exception:
        pass
def _fetch(url):
    urls = []
    for u in (_fast_host(url), url):
        if u and u not in urls:
            urls.append(u)
    result = {}
    def run(u):
        for _ in range(2):
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as r:
                    data = r.read()
                if data and "data" not in result:
                    result["data"] = (data, r.headers.get("Content-Type") or "application/octet-stream")
                return
            except Exception as e:
                result.setdefault("err", e)
    ths = [threading.Thread(target=run, args=(u,), daemon=True) for u in urls]
    for th in ths:
        th.start()
    deadline = time.time() + 9
    while time.time() < deadline:
        if "data" in result:
            return result["data"]
        if not any(th.is_alive() for th in ths):
            break
        time.sleep(0.03)
    if "data" in result:
        return result["data"]
    raise result.get("err") or Exception("fetch failed")
def _proxy_base(spider):
    for name in ("getProxyUrl", "proxyUrl", "getProxyURL"):
        try:
            fn = getattr(spider, name, None)
            if fn:
                base = str(fn() or "").strip()
                if base.startswith("http"):
                    if "do=" not in base:
                        base += ("&" if "?" in base else "?") + "do=py"
                    return base
        except Exception:
            pass
    return "http://127.0.0.1:9978/proxy?do=py"
def _proxy_url(spider, typ, url):
    base = _proxy_base(spider)
    sep = "&" if "?" in base else "?"
    ext = ".m3u8" if typ == "m3u8" else ".ts" if typ == "ts" else ".mp4" if typ == "mp4" else ".key"
    return base + sep + "type=" + typ + "&url=" + urllib.parse.quote(url, safe="") + "&ext=" + ext
def _relay_fetch(url, range_header="", race=False):
    last = None
    for _ in range(2):
        try:
            headers = {"User-Agent": "Mozilla/5.0", "Referer": SITE + "/", "Origin": SITE}
            if range_header:
                headers["Range"] = range_header
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=4) as r:
                return r.status, r.headers.get("Content-Type") or "application/octet-stream", r.headers.get("Content-Range") or "", r.read()
        except urllib.error.HTTPError:
            raise
        except Exception as e:
            last = e
            time.sleep(0.15)
    raise last
def _rewrite_playlist(url, text, token):
    out = []
    first_ts = ""
    key_url = ""
    for line in text.splitlines():
        line = line.strip()
        if 'URI="' in line:
            a, rest = line.split('URI="', 1)
            uri, b = rest.split('"', 1)
            full = urllib.parse.urljoin(url, uri)
            key_url = full
            tok = hashlib.md5(full.encode()).hexdigest()[:16]
            _RELAY[tok] = full
            line = a + 'URI="http://127.0.0.1:' + str(_RELAY_PORT[0]) + '/km.key?u=' + tok + '"' + b
        elif line and not line.startswith("#"):
            full = urllib.parse.urljoin(url, line)
            if not first_ts:
                first_ts = full
            tok = hashlib.md5(full.encode()).hexdigest()[:16]
            _RELAY[tok] = full
            line = "http://127.0.0.1:" + str(_RELAY_PORT[0]) + "/km.ts?u=" + tok
        out.append(line)
    data = "\n".join(out).encode()
    _PLAYLIST[token] = (time.time(), data)
    return data, key_url, first_ts
def _cache_seg(url):
    tok = hashlib.md5(url.encode()).hexdigest()[:16]
    _RELAY[tok] = url
    if tok in _SEG_CACHE:
        return
    try:
        status, ctype, crange, data = _relay_fetch(url, race=True)
        if status == 200 and data:
            if len(_SEG_CACHE) >= 16:
                _SEG_CACHE.pop(next(iter(_SEG_CACHE)), None)
            _SEG_CACHE[tok] = (ctype, data)
    except Exception:
        pass
def _cache_key_seg(key_url, first_ts):
    if key_url:
        _cache_seg(key_url)
    if first_ts:
        _cache_seg(first_ts)
def _mp4_range(url, rng, timeout=15):
    key = (url, rng)
    hit = _MP4_CACHE.get(key)
    if hit:
        return hit
    start = None
    end = None
    suffix = None
    if rng.startswith("bytes="):
        a, _, b = rng[6:].partition("-")
        if a.isdigit():
            start = int(a)
            end = int(b) if b.isdigit() else None
        elif b.isdigit():
            suffix = int(b)
    buf = b""
    status = 206 if rng else 200
    ctype = "video/mp4"
    crange = ""
    total = None
    want = None
    last = None
    for _ in range(24):
        try:
            cur = rng
            if buf and total is not None:
                base = start if start is not None else total - suffix
                cur = "bytes=" + str(base + len(buf)) + ("-" + str(end) if end is not None else "")
            headers = {"User-Agent": "Mozilla/5.0"}
            if cur:
                headers["Range"] = cur
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if not buf:
                    status = r.status
                    ctype = r.headers.get("Content-Type") or ctype
                    crange = r.headers.get("Content-Range") or ""
                    clen = r.headers.get("Content-Length") or ""
                    want = int(clen) if clen.isdigit() else None
                    if "/" in crange and crange.rsplit("/", 1)[-1].isdigit():
                        total = int(crange.rsplit("/", 1)[-1])
                        _MP4_TOTAL[url] = total
                    elif want is not None and not rng:
                        total = want
                        _MP4_TOTAL[url] = total
                while True:
                    try:
                        chunk = r.read1(65536) if hasattr(r, "read1") else r.read(65536)
                    except Exception:
                        chunk = b""
                    if not chunk:
                        break
                    buf += chunk
            if want is None or len(buf) >= want:
                break
        except urllib.error.HTTPError:
            raise
        except Exception as e:
            last = e
            if want is not None and len(buf) >= want:
                break
            time.sleep(0.2)
    if want is not None and len(buf) < want:
        raise last or Exception("mp4 incomplete")
    out = (status, ctype, crange, buf[:want] if want is not None else buf)
    if rng and len(out[3]) <= 2097152:
        if len(_MP4_CACHE) >= 24:
            _MP4_CACHE.pop(next(iter(_MP4_CACHE)), None)
        _MP4_CACHE[key] = out
    return out
def _mp4_prefetch(url):
    if url in _MP4_PREFETCHED:
        return
    _MP4_PREFETCHED.add(url)
    for rng in ("bytes=-1048576", "bytes=0-262143"):
        if _MP4_ACTIVE[0]:
            return
        try:
            _mp4_range(url, rng, timeout=10)
        except Exception:
            pass
def _mp4_total(url):
    total = _MP4_TOTAL.get(url)
    if total:
        return total
    with _MP4_TOTAL_LOCK:
        total = _MP4_TOTAL.get(url)
        if total:
            return total
        return _mp4_total_fetch(url)
def _mp4_total_fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"})
        with urllib.request.urlopen(req, timeout=6) as r:
            crange = r.headers.get("Content-Range") or ""
            r.read(1)
        if "/" in crange and crange.rsplit("/", 1)[-1].isdigit():
            total = int(crange.rsplit("/", 1)[-1])
            _MP4_TOTAL[url] = total
            return total
    except Exception:
        pass
    return 0
def _start_relay():
    if _RELAY_PORT[0]:
        return _RELAY_PORT[0]
    try:
        import http.server
        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *args):
                pass
            def do_HEAD(self):
                self._handle(True)
            def do_GET(self):
                self._handle(False)
            def _handle(self, head_only):
                try:
                    parsed = urllib.parse.urlsplit(self.path)
                    token = (urllib.parse.parse_qs(parsed.query).get("u") or [""])[0]
                    url = token if token.startswith("http") else (_RELAY.get(token) or "")
                    if not url:
                        self.send_response(404)
                        self.end_headers()
                        return
                    if parsed.path.endswith(".key") and token not in _SEG_CACHE:
                        for _ in range(40):
                            if token in _SEG_CACHE:
                                break
                            time.sleep(0.1)
                    if (parsed.path.endswith(".ts") or parsed.path.endswith(".key")) and token in _SEG_CACHE:
                        ctype, data = _SEG_CACHE[token]
                        rng = self.headers.get("Range") or ""
                        if rng.startswith("bytes=") and parsed.path.endswith(".ts"):
                            try:
                                a, b = rng[6:].split("-", 1)
                                start = int(a) if a else 0
                                end = int(b) if b else len(data) - 1
                                end = min(end, len(data) - 1)
                                chunk = data[start:end + 1]
                                self.send_response(206)
                                self.send_header("Content-Type", ctype)
                                self.send_header("Content-Length", str(len(chunk)))
                                self.send_header("Content-Range", "bytes " + str(start) + "-" + str(end) + "/" + str(len(data)))
                                self.send_header("Accept-Ranges", "bytes")
                                self.end_headers()
                                if not head_only:
                                    self.wfile.write(chunk)
                                return
                            except Exception:
                                pass
                        if not rng:
                            self.send_response(200)
                            self.send_header("Content-Type", ctype)
                            self.send_header("Content-Length", str(len(data)))
                            self.send_header("Accept-Ranges", "bytes")
                            self.end_headers()
                            if not head_only:
                                self.wfile.write(data)
                            return
                    if parsed.path.endswith(".mp4"):
                        rng = self.headers.get("Range") or ""
                        total = _MP4_TOTAL.get(url) or 0
                        if not total:
                            total = _mp4_total(url)
                        start = 0
                        end = total - 1 if total else None
                        if rng.startswith("bytes=") and total:
                            a, _, b = rng[6:].partition("-")
                            if a.isdigit():
                                start = min(int(a), total - 1)
                                end = min(int(b), total - 1) if b.isdigit() else total - 1
                            elif b.isdigit():
                                start = max(0, total - int(b))
                                end = total - 1
                        if head_only:
                            self.send_response(200)
                            self.send_header("Content-Type", "video/mp4")
                            if total:
                                self.send_header("Content-Length", str(total))
                            self.send_header("Accept-Ranges", "bytes")
                            self.send_header("Access-Control-Allow-Origin", "*")
                            self.send_header("Connection", "close")
                            self.end_headers()
                            self.close_connection = True
                            return
                        if total and end is not None and end >= start:
                            want = end - start + 1
                            self.send_response(206 if rng else 200)
                            self.send_header("Content-Type", "video/mp4")
                            self.send_header("Content-Length", str(want))
                            if rng:
                                self.send_header("Content-Range", "bytes " + str(start) + "-" + str(end) + "/" + str(total))
                            self.send_header("Accept-Ranges", "bytes")
                            self.send_header("Access-Control-Allow-Origin", "*")
                            self.send_header("Access-Control-Expose-Headers", "Content-Range, Content-Length, Accept-Ranges, Content-Type")
                            self.send_header("Connection", "close")
                            self.end_headers()
                            self.close_connection = True
                            _MP4_ACTIVE[0] += 1
                            try:
                                written = 0
                                cached = b""
                                for crng in ("bytes=0-262143", "bytes=-1048576"):
                                    hit = _MP4_CACHE.get((url, crng))
                                    if not hit:
                                        continue
                                    cdata = hit[3]
                                    cstart = 0 if crng.startswith("bytes=0") else total - len(cdata)
                                    if start >= cstart and start < cstart + len(cdata):
                                        cached = cdata[start - cstart:start - cstart + want]
                                        break
                                if cached:
                                    self.wfile.write(cached)
                                    self.wfile.flush()
                                    written = len(cached)
                                deadline = time.time() + 90
                                while written < want and time.time() < deadline:
                                    try:
                                        cur = "bytes=" + str(start + written) + "-" + str(end)
                                        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": cur})
                                        with urllib.request.urlopen(req, timeout=15) as r:
                                            while written < want:
                                                try:
                                                    chunk = r.read1(65536) if hasattr(r, "read1") else r.read(65536)
                                                except Exception:
                                                    chunk = b""
                                                if not chunk:
                                                    break
                                                chunk = chunk[:want - written]
                                                self.wfile.write(chunk)
                                                self.wfile.flush()
                                                written += len(chunk)
                                    except (BrokenPipeError, ConnectionResetError):
                                        raise
                                    except Exception:
                                        time.sleep(0.3)
                            except (BrokenPipeError, ConnectionResetError):
                                pass
                            finally:
                                _MP4_ACTIVE[0] -= 1
                            return
                        status, ctype, crange, data = _mp4_range(url, rng or "bytes=0-1048575")
                        self.send_response(status)
                        self.send_header("Content-Type", ctype)
                        self.send_header("Content-Length", str(len(data)))
                        if crange:
                            self.send_header("Content-Range", crange)
                        self.send_header("Accept-Ranges", "bytes")
                        self.send_header("Connection", "close")
                        self.end_headers()
                        self.close_connection = True
                        self.wfile.write(data)
                        return
                    if parsed.path.endswith(".ts") and not head_only:
                        headers = {"User-Agent": "Mozilla/5.0", "Referer": SITE + "/", "Origin": SITE}
                        if self.headers.get("Range"):
                            headers["Range"] = self.headers.get("Range")
                        req = urllib.request.Request(url, headers=headers)
                        with urllib.request.urlopen(req, timeout=8) as r:
                            self.send_response(r.status)
                            self.send_header("Content-Type", r.headers.get("Content-Type") or "video/MP2T")
                            if r.headers.get("Content-Length"):
                                self.send_header("Content-Length", r.headers.get("Content-Length"))
                            if r.headers.get("Content-Range"):
                                self.send_header("Content-Range", r.headers.get("Content-Range"))
                            self.send_header("Accept-Ranges", "bytes")
                            self.end_headers()
                            while True:
                                chunk = r.read1(32768) if hasattr(r, 'read1') else r.read(32768)
                                if not chunk:
                                    break
                                self.wfile.write(chunk)
                        return
                    hit = _PLAYLIST.get(token)
                    if parsed.path.endswith(".m3u8") and hit and time.time() - hit[0] < 180:
                        data = hit[1]
                        self.send_response(200)
                        self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                        self.send_header("Content-Length", str(len(data)))
                        self.end_headers()
                        if not head_only:
                            self.wfile.write(data)
                        return
                    try:
                        status, ctype, crange, data = _relay_fetch(url, self.headers.get("Range") or "", race=parsed.path.endswith((".m3u8", ".key")))
                    except Exception:
                        vid = _RELAY_VID.get(token) or ""
                        if not (parsed.path.endswith(".m3u8") and vid):
                            raise
                        _INFO.pop(vid, None)
                        url2 = _stream_url(vid, force_info=True)
                        if not url2 or url2 == url:
                            raise
                        url = url2
                        _RELAY[token] = url
                        status, ctype, crange, data = _relay_fetch(url, race=True)
                    if parsed.path.endswith(".m3u8"):
                        text = data.decode("utf-8", "ignore")
                        if "#EXTM3U" not in text:
                            self.send_response(404)
                            self.end_headers()
                            return
                        data, key_url, first_ts = _rewrite_playlist(url, text, token)
                        ctype = "application/vnd.apple.mpegurl"
                        status = 200
                        crange = ""
                        threading.Thread(target=_cache_key_seg, args=(key_url, first_ts), daemon=True).start() if key_url or first_ts else None
                    self.send_response(status)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Accept-Ranges", "bytes")
                    if crange:
                        self.send_header("Content-Range", crange)
                    self.end_headers()
                    if not head_only:
                        self.wfile.write(data)
                except Exception:
                    try:
                        self.send_response(404)
                        self.end_headers()
                    except Exception:
                        pass
        for port in (10041, 10042, 10043, 10044, 10045):
            try:
                http.server.ThreadingHTTPServer.allow_reuse_address = True
                server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
                server.daemon_threads = True
                _RELAY_PORT[0] = port
                threading.Thread(target=server.serve_forever, daemon=True).start()
                return port
            except Exception:
                continue
    except Exception:
        pass
    return 0
def _prefetch(vid, wait=0):
    vid = str(vid)
    ev = _PREFETCH_EV.get(vid)
    if vid in _PREFETCH and ev is not None:
        if wait:
            ev.wait(wait)
        return ev
    _PREFETCH.add(vid)
    ev = threading.Event()
    _PREFETCH_EV[vid] = ev
    def run():
        ok = False
        try:
            sem = _PREFETCH_SEM.acquire(timeout=0 if wait else 30)
            try:
                url = _stream_url(vid)
                if url:
                    tok = hashlib.md5(url.encode()).hexdigest()[:16]
                    _RELAY[tok] = url
                    _RELAY_VID[tok] = vid
                    _start_relay()
                    hit = _PLAYLIST.get(tok)
                    if hit and time.time() - hit[0] < 180:
                        _VID_TOKEN[vid] = tok
                        ok = True
                    else:
                        try:
                            status, ctype, crange, data = _relay_fetch(url, race=True)
                        except Exception:
                            _INFO.pop(vid, None)
                            url2 = _stream_url(vid, force_info=True)
                            if not url2 or url2 == url:
                                raise
                            url = url2
                            tok = hashlib.md5(url.encode()).hexdigest()[:16]
                            _RELAY[tok] = url
                            _RELAY_VID[tok] = vid
                            status, ctype, crange, data = _relay_fetch(url, race=True)
                        text = data.decode("utf-8", "ignore")
                        if "#EXTM3U" in text:
                            data, key_url, first_ts = _rewrite_playlist(url, text, tok)
                            ok = True
                            _VID_TOKEN[vid] = tok
                            if key_url or first_ts:
                                threading.Thread(target=_cache_key_seg, args=(key_url, first_ts), daemon=True).start()
            except Exception:
                ok = False
            finally:
                if sem:
                    _PREFETCH_SEM.release()
        except Exception:
            ok = False
        finally:
            if not ok:
                _PREFETCH.discard(vid)
            ev.set()
    threading.Thread(target=run, daemon=True).start()
    if wait:
        ev.wait(wait)
    return ev
def _recommend(force=False):
    hit = _CACHE.get(("rec", 1))
    if hit and hit[1] and not force and time.time() - hit[0] < 600:
        return hit[1]
    ev = _REC_EV[0]
    waited = False
    if ev is not None and not force and not (hit and hit[1]):
        waited = True
        ev.wait(4.5)
        hit = _CACHE.get(("rec", 1))
        if hit and hit[1]:
            return hit[1]
    if not _REC_LOCK.acquire(timeout=2 if waited else 5):
        hit = _CACHE.get(("rec", 1))
        return hit[1] if hit else []
    try:
        hit = _CACHE.get(("rec", 1))
        if hit and hit[1] and not force and time.time() - hit[0] < 600:
            return hit[1]
        ev = threading.Event()
        _REC_EV[0] = ev
        try:
            out = _recommend_inner(force)
            if not out:
                _REC_FAIL[0] = time.time()
            return out
        finally:
            _REC_EV[0] = None
            ev.set()
    finally:
        _REC_LOCK.release()
def _recommend_inner(force=False):
    hit = _CACHE.get(("rec", 1))
    if hit and hit[1] and not force:
        if time.time() - hit[0] < 600:
            return hit[1]
        if not _REC_REFRESH[0]:
            _REC_REFRESH[0] = True
            def refresh():
                try:
                    _recommend(True)
                except Exception:
                    pass
                finally:
                    _REC_REFRESH[0] = False
            threading.Thread(target=refresh, daemon=True).start()
        return hit[1]
    got = {}
    def load(typ, page, per=40):
        try:
            got[(typ, page)] = _raw_page(typ, page, timeout=12, per_page=per)
        except Exception:
            got[(typ, page)] = []
    threads = [threading.Thread(target=load, args=(t, pg), daemon=True) for t in ("3", "2", "11") for pg in (1, 2)]
    threads.append(threading.Thread(target=load, args=("1", 1, 425), daemon=True))
    for th in threads:
        th.start()
    deadline = time.time() + 2.2
    for th in threads:
        left = deadline - time.time()
        if left <= 0:
            break
        th.join(left)
    def rows(typ):
        out_rows = []
        for pg in ((1,) if typ == "1" else (1, 2)):
            out_rows.extend(got.get((typ, pg)) or [])
        return out_rows
    skip = set(str(x.get("id") or "") for x in rows("1"))
    pools = []
    for typ in ("3", "2", "11"):
        pool = []
        for x in rows(typ):
            if not _playable(x):
                continue
            it = _item(x)
            if it and it["vod_id"] not in skip:
                pool.append((x, it))
        pools.append(pool)
    cand = []
    seen = set()
    i = 0
    while i < 300:
        added = False
        for pool in pools:
            if i < len(pool):
                added = True
                x, it = pool[i]
                if it["vod_id"] not in seen:
                    seen.add(it["vod_id"])
                    cand.append((x, it))
        if not added:
            break
        i += 1
    rec_stats = {}
    filtered = _filter_dead(cand[:180], wait=1, strict_fill=120, stats=rec_stats)
    out = [it for x, it in filtered][:120]
    if len(out) < 120:
        have = set(it["vod_id"] for it in out)
        for x, it in cand[180:]:
            hit = _PROBE.get(it["vod_id"])
            if hit and not hit[1] and time.time() - hit[0] < 900:
                continue
            if it["vod_id"] not in have:
                have.add(it["vod_id"])
                out.append(it)
                if len(out) >= 120:
                    break
    if out:
        if len(out) >= 120:
            _CACHE[("rec", 1)] = (time.time(), out)
        else:
            _CACHE[("rec", 1)] = (time.time() - 480, out)
        _warm_covers(out)
    elif hit:
        return hit[1]
    return out
def _warm_recommend():
    if time.time() - _WARM_AT[0] < 600:
        return
    _WARM_AT[0] = time.time()
    def run():
        try:
            if not _recommend():
                return
        except Exception:
            return
        ths = []
        for typ, name in _CATS[:3]:
            th = threading.Thread(target=lambda t=typ: _list_type(t, 1), daemon=True)
            th.start()
            ths.append(th)
        for th in ths:
            th.join(5)
    threading.Thread(target=run, daemon=True).start()
class Spider(base.spider.Spider):
    def getName(self, *args, **kwargs):
        return "快猫视频"
    def init(self, extend="", *args, **kwargs):
        _warm_recommend()
    def homeContent(self, filter=False, *args, **kwargs):
        _warm_recommend()
        return {"class": [{"type_id": t, "type_name": n} for t, n in _CATS], "filters": {}}
    def homeVideoContent(self, *args, **kwargs):
        try:
            out = _recommend()
            return {"list": out}
        except Exception:
            return {"list": []}
    def categoryContent(self, tid, pg=1, filter=False, extend=None, *args, **kwargs):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        try:
            items = _list_type(str(tid), pg)
        except Exception:
            items = []
        total = _PAID_TOTAL if str(tid) == "9" else _VIP_TOTAL if str(tid) == "vip" else 9999
        pagecount = (total + _PAGE_SIZE - 1) // _PAGE_SIZE if str(tid) in ("9", "vip") else pg + 1 if items else pg
        return {"list": items, "page": pg, "pagecount": pagecount, "limit": len(items) or _PAGE_SIZE, "total": total}
    def detailContent(self, ids, *args, **kwargs):
        if isinstance(ids, (list, tuple)):
            vid = str(ids[0]) if ids else ""
        else:
            vid = str(ids or "").split(",")[0]
        x = _ITEMS.get(vid) or {}
        name = x.get("title") or vid
        pic = x.get("cover") or ""
        if not pic:
            try:
                vi = _info(vid)
                if vi:
                    name = vi.get("title") or name
                    pic = vi.get("cover") or ""
            except Exception:
                pass
        elif "vip.cover" not in pic and not (_cover_date(pic) and _cover_date(pic) <= "20261019") and vid not in _INFO:
            threading.Thread(target=lambda: _info(vid), daemon=True).start()
        threading.Thread(target=_warm_stream, args=(vid,), daemon=True).start()
        return {"list": [{"vod_id": vid, "vod_name": name, "vod_pic": pic, "vod_remarks": str(x.get("nickname") or ""), "vod_content": str(x.get("description") or ""), "vod_play_from": "完整", "vod_play_url": "完整$" + vid}]}
    def searchContent(self, key, quick=False, pg=1, *args, **kwargs):
        key = str(key or "").strip()
        out = []
        seen = set()
        for typ in ("1", "2", "11", "9"):
            try:
                for it in _list_type(typ, 1):
                    if key and key in it["vod_name"] and it["vod_id"] not in seen:
                        seen.add(it["vod_id"])
                        out.append(it)
            except Exception:
                pass
        return {"list": out, "page": 1, "pagecount": 1, "limit": len(out) or 200, "total": len(out)}
    def playerContent(self, flag, id, vipFlags=None, *args, **kwargs):
        url = ""
        try:
            url = _best_stream(str(id))
        except Exception:
            url = ""
        if url and ".mp4" in url:
            try:
                if not _MP4_TOTAL.get(url):
                    threading.Thread(target=_mp4_total, args=(url,), daemon=True).start()
                port = _start_relay()
                if port:
                    return {"parse": 0, "jx": 0, "url": "http://127.0.0.1:" + str(port) + "/km.mp4?u=" + urllib.parse.quote(url, safe=""), "header": {"User-Agent": "Mozilla/5.0"}}
                return {"parse": 0, "jx": 0, "url": _proxy_url(self, "mp4", url), "header": {"User-Agent": "Mozilla/5.0"}}
            except Exception:
                pass
        if url and ".m3u8" in url:
            try:
                return {"parse": 0, "jx": 0, "url": _proxy_url(self, "m3u8", url), "header": {"User-Agent": "Mozilla/5.0"}}
            except Exception:
                pass
        return {"parse": 0, "jx": 0, "url": url, "header": {"User-Agent": "Mozilla/5.0"}}
    def localProxy(self, params=None, *args, **kwargs):
        try:
            if isinstance(params, str):
                params = dict(urllib.parse.parse_qsl(params))
            elif not isinstance(params, dict):
                params = {}
            typ = str(params.get("type") or "")
            url = str(params.get("url") or "")
            if isinstance(params.get("url"), (list, tuple)):
                url = str(params["url"][0])
            if typ not in ("m3u8", "ts", "key", "mp4") or not url.startswith("http"):
                return [404, "text/plain", "not found", {}]
            if typ == "mp4":
                rng = str(params.get("range") or params.get("Range") or "bytes=0-1048575")
                status, ctype, crange, data = _mp4_range(url, rng)
                hdrs = {"Accept-Ranges": "bytes"}
                if crange:
                    hdrs["Content-Range"] = crange
                return [status, ctype, data, hdrs]
            data, ctype = _fetch(url)
            if typ == "m3u8":
                text = data.decode("utf-8", "ignore")
                if "#EXTM3U" not in text:
                    return [404, "text/plain", "not found", {}]
                out = []
                for line in text.splitlines():
                    line = line.strip()
                    if 'URI="' in line:
                        a, rest = line.split('URI="', 1)
                        uri, b = rest.split('"', 1)
                        full = urllib.parse.urljoin(url, uri)
                        line = a + 'URI="' + _proxy_url(self, "key", full) + '"' + b
                    elif line and not line.startswith("#"):
                        full = urllib.parse.urljoin(url, line)
                        if ".m3u8" in full:
                            line = _proxy_url(self, "m3u8", full)
                        else:
                            line = _proxy_url(self, "ts", full)
                    out.append(line)
                return [200, "application/vnd.apple.mpegurl", "\n".join(out), {}]
            return [200, "video/MP2T" if typ == "ts" else "application/octet-stream", data, {}]
        except Exception:
            return [404, "text/plain", "not found", {}]
    def proxy(self, params=None, *args, **kwargs):
        return self.localProxy(params)
    def destroy(self, *args, **kwargs):
        pass
    def isVideoFormat(self, url="", *args, **kwargs):
        return ".m3u8" in str(url) or ".mp4" in str(url)
    def manualVideoCheck(self, *args, **kwargs):
        return False
    def getDependence(self, *args, **kwargs):
        return []
    def action(self, *args, **kwargs):
        return {}
    def liveContent(self, *args, **kwargs):
        return {"list": []}
