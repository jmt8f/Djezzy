#REDA&JULIAN
import os, json, time, random, uuid, socket, struct, asyncio
from threading import Lock
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from REDAcFg import *

import httpx
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

_stats       = {"connected": 0, "failed": 0, "sent": 0, "total_fail": 0}
_stats_lock  = Lock()
_failed_accounts = []

online_accounts = []
online_lock     = Lock()

TARGET_UID      = None

_avatar_cursor  = 0
_avatar_lock    = Lock()

_DNS_CACHE: dict = {}

_client_mm = httpx.Client(
    verify=False,
    timeout=15.0,
    limits=httpx.Limits(max_connections=1000, max_keepalive_connections=500)
)

def stats_inc(key, by=1):
    with _stats_lock:
        _stats[key] = _stats.get(key, 0) + by

def stats_add_fail(uid, reason):
    with _stats_lock:
        _failed_accounts.insert(0, {"uid": str(uid), "reason": str(reason)})
        if len(_failed_accounts) > 100:
            _failed_accounts.pop()

def get_next_avatar():
    global _avatar_cursor
    with _avatar_lock:
        if _avatar_cursor >= len(AVATAR_POOL):
            _avatar_cursor = 0
        avatar = AVATAR_POOL[_avatar_cursor]
        _avatar_cursor += 1
    return avatar

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def animate_logo():
    clear_screen()
    print()

def _generate_new_device_mm():
    device_list = [
        ("Xiaomi",   "M2006C3LII", "PowerVR Rogue GE8320", "Android OS 10 / API-29 (QP1A.190711.020/V12.0.26.0.QCDINXM)"),
        ("Samsung",  "SM-G998B",   "Adreno (TM) 660",      "Android OS 12 / API-31"),
        ("OnePlus",  "CPH2451",    "Adreno (TM) 740",      "Android OS 13 / API-33"),
    ]
    brand, model, gpu, os_ver = random.choice(device_list)
    return {
        "unique_device_id": f"Google|{uuid.uuid4()}",
        "brand": brand, "model": model,
        "gpu_renderer": gpu, "system_software": os_ver,
        "screen_width":  random.choice([1080, 1600]),
        "screen_height": random.choice([2400, 720]),
        "screen_dpi":    str(random.randint(300, 420)),
        "memory":        random.randint(2800, 6500),
        "processor_details": f"ARM64 FP ASIMD AES VMH | {random.randint(2200, 3200)} | {random.randint(6, 12)}",
        "client_ip": f"103.{random.randint(10,250)}.{random.randint(10,250)}.{random.randint(10,250)}"
    }

def get_device_for_account_mm(account_identifier):
    devices = {}
    if os.path.exists(DEVICES_FILE):
        try:
            with open(DEVICES_FILE, "r", encoding="utf-8") as f:
                devices = json.load(f)
                if not isinstance(devices, dict): devices = {}
        except: devices = {}
    acc_key = str(account_identifier).strip()
    if acc_key in devices: return devices[acc_key]
    new_device = _generate_new_device_mm()
    devices[acc_key] = new_device
    try:
        with open(DEVICES_FILE, "w", encoding="utf-8") as f:
            json.dump(devices, f, indent=4)
    except: pass
    return new_device

async def resolve_host_cloudflare(hostname):
    if not hostname: return hostname
    parts = hostname.split('.')
    if len(parts) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
        return hostname
    now = time.time()
    if hostname in _DNS_CACHE:
        ip, exp = _DNS_CACHE[hostname]
        if now < exp: return ip

    def _query_cloudflare(server_ip):
        s = None
        try:
            tx_id  = random.randint(1000, 65535)
            header = struct.pack(">HHHHHH", tx_id, 0x0100, 1, 0, 0, 0)
            qname  = b"".join(bytes([len(part)]) + part.encode('ascii') for part in hostname.split('.')) + b"\x00"
            query_pkt = header + qname + struct.pack(">HH", 1, 1)
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1.2)
            s.sendto(query_pkt, (server_ip, 53))
            resp, _ = s.recvfrom(1024)
            if len(resp) >= 12:
                ancount = struct.unpack(">H", resp[6:8])[0]
                if ancount > 0:
                    offset = 12 + len(qname) + 4
                    for _ in range(ancount):
                        if offset >= len(resp): break
                        if (resp[offset] & 0xC0) == 0xC0: offset += 2
                        else:
                            while offset < len(resp) and resp[offset] != 0:
                                offset += 1 + resp[offset]
                            offset += 1
                        if offset + 10 > len(resp): break
                        rtype, rclass, ttl, rdlen = struct.unpack(">HHIH", resp[offset:offset+10])
                        offset += 10
                        if rtype == 1 and rdlen == 4 and offset + 4 <= len(resp):
                            return socket.inet_ntoa(resp[offset:offset+4])
                        offset += rdlen
        except: pass
        finally:
            if s:
                try: s.close()
                except: pass
        return None

    loop = asyncio.get_running_loop()
    ip = await loop.run_in_executor(None, _query_cloudflare, CLOUDFLARE_PRIMARY_DNS)
    if not ip:
        ip = await loop.run_in_executor(None, _query_cloudflare, CLOUDFLARE_SECONDARY_DNS)
    if not ip:
        try:
            ip_info = await loop.getaddrinfo(hostname, None, family=socket.AF_INET)
            if ip_info: ip = ip_info[0][4][0]
        except: ip = hostname
    if ip:
        _DNS_CACHE[hostname] = (ip, now + _DNS_CACHE_TTL)
    return ip or hostname

def optimize_tcp_socket(sock):
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.setsockopt(socket.SOL_SOCKET,  socket.SO_KEEPALIVE, 1)
        sock.setsockopt(socket.SOL_SOCKET,  socket.SO_RCVBUF, 131072)
        sock.setsockopt(socket.SOL_SOCKET,  socket.SO_SNDBUF, 131072)
    except: pass

async def safe_close_writer(writer):
    if not writer: return
    try:
        if not writer.is_closing(): writer.close()
        await asyncio.wait_for(writer.wait_closed(), timeout=1.5)
    except: pass

def _json_serializer(obj):
    if isinstance(obj, (bytes, bytearray)):
        return {"__bytes_hex__": bytes(obj).hex()}
    raise TypeError(f"Type {type(obj)} not serializable")

def _json_deserializer(obj):
    if isinstance(obj, dict):
        if "__bytes_hex__" in obj and len(obj) == 1:
            try: return bytes.fromhex(obj["__bytes_hex__"])
            except: return b""
        return {k: _json_deserializer(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_deserializer(x) for x in obj]
    return obj

def _load_token_cache():
    if not os.path.exists(TOKEN_CACHE_FILE): return {}
    try:
        with open(TOKEN_CACHE_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content: return {}
        return _json_deserializer(json.loads(content))
    except: return {}

def _save_token_cache(cache):
    try:
        tmp = TOKEN_CACHE_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, default=_json_serializer)
        os.replace(tmp, TOKEN_CACHE_FILE)
    except: pass

def cache_get(uid):
    cache = _load_token_cache()
    entry = cache.get(str(uid))
    if not entry: return None
    if time.time() - entry.get("cached_at", 0) > TOKEN_CACHE_TTL:
        cache_invalidate(uid); return None
    if str(entry.get("account_id", "")).isdigit():
        entry["account_id"] = int(entry["account_id"])
    if not isinstance(entry.get("login_payload_data"), (bytes, bytearray)):
        cache_invalidate(uid); return None
    return entry

def cache_set(uid, account_data):
    cache = _load_token_cache()
    entry = dict(account_data)
    entry["cached_at"] = time.time()
    cache[str(uid)] = entry
    _save_token_cache(cache)

def cache_invalidate(uid):
    cache = _load_token_cache()
    if str(uid) in cache:
        del cache[str(uid)]
        _save_token_cache(cache)

async def aes_encrypt_mm(payload, key, iv):
    return AES.new(key, AES.MODE_CBC, iv).encrypt(pad(payload, AES.block_size))

def get_proto_field(d, key, default=None):
    if not d or not isinstance(d, dict): return default
    if key in d:
        val = d[key].get('data')
        return val if val is not None else default
    if str(key) in d:
        val = d[str(key)].get('data')
        return val if val is not None else default
    return default

async def EnC_PacKeT_async(HeX, K, V):
    return AES.new(K, AES.MODE_CBC, V).encrypt(pad(bytes.fromhex(HeX), 16)).hex()

async def _dec_hex_async(H):
    F = str(hex(H))[2:]
    return ('0' + F) if len(F) == 1 else F

async def _enc_varint_async(N):
    H = []
    while True:
        B = N & 0x7F; N >>= 7
        if N: B |= 0x80
        H.append(B)
        if not N: break
    return bytes(H)

async def _create_variant_async(fn, val):
    return await _enc_varint_async((fn << 3) | 0) + await _enc_varint_async(val)

async def _create_length_async(fn, val):
    ev = val.encode() if isinstance(val, str) else val
    return await _enc_varint_async((fn << 3) | 2) + await _enc_varint_async(len(ev)) + ev

async def create_proto_async(fields):
    packet = bytearray()
    for field, value in fields.items():
        if isinstance(value, dict):
            nested = await create_proto_async(value)
            packet.extend(await _create_length_async(field, nested))
        elif isinstance(value, int):
            packet.extend(await _create_variant_async(field, value))
        elif isinstance(value, (str, bytes)):
            packet.extend(await _create_length_async(field, value))
    return bytes(packet)

async def generate_packet_async(hex_payload, ptype, K, V):
    enc = await EnC_PacKeT_async(hex_payload, K, V)
    length_hex = await _dec_hex_async(len(enc) // 2)
    if   len(length_hex) == 2: header = ptype + "000000"
    elif len(length_hex) == 3: header = ptype + "00000"
    elif len(length_hex) == 4: header = ptype + "0000"
    elif len(length_hex) == 5: header = ptype + "000"
    else:                      header = ptype + "0000"
    return bytes.fromhex(header + length_hex + enc)

async def reda_SendInv_packet(bot_uid, target_uid, avatar_id, K, V):
    fields = {
        1: 33,
        2: {
            1: int(target_uid), 2: "REDA", 3: 1, 4: 1,
            6: "reda", 7: 330, 8: 1000, 9: 100,
            10: "BD", 12: 1, 13: int(target_uid),
            16: 1,
            17: {2: 159, 4: "REDA-VIP", 6: 11, 8: "1.118.1", 9: 3, 10: 1},
            18: 306, 19: 18, 24: 902000306,
            26: {}, 27: {1: 11, 2: int(bot_uid), 3: 999},
            28: {},
            31: {1: 1, 2: 32768},
            32: 32768,
            34: {
                1: int(bot_uid),
                2: 8,
                3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006",
                4: int(avatar_id),
            }
        }
    }
    proto = await create_proto_async(fields)
    return await generate_packet_async(proto.hex(), '0515', K, V)

async def build_tcp_startup_packet_mm(account_id, token, server_time, key, iv, typ='OnLine'):
    uid_hex       = f"{int(account_id):016x}"
    timestamp_hex = f"{int(server_time):08x}"
    encode_token  = token.encode()
    encrypted_packet        = (await aes_encrypt_mm(encode_token, key, iv)).hex()
    encrypted_packet_length = f"{len(encrypted_packet) // 2:08x}"
    if typ == 'OnLine':
        return f"7219{uid_hex}{timestamp_hex}00000000{encrypted_packet_length}{encrypted_packet}"
    else:
        return f"8119{uid_hex}{timestamp_hex}{encrypted_packet_length}{encrypted_packet}"

async def send_keep_alive_mm():
    return bytes.fromhex("0219")
