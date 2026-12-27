#REDA&JULIAN
import asyncio, json
from datetime import datetime
from protobuf_decoder.protobuf_decoder import Parser
from google_play_scraper import app as play_scraper

from REDAcFg  import *
from REDAuTl  import (
    _client_mm, aes_encrypt_mm, get_device_for_account_mm,
    cache_get, cache_set, get_proto_field
)
from REDApB2  import MajorLogin_pb, MajorLoginRes_pb, GetLoginDataRes_pb

async def parse_results_mm(parsed_results):
    result_dict = {}
    for result in parsed_results:
        field_data = {"wire_type": result.wire_type}
        if   result.wire_type == "varint":  field_data["data"] = result.data
        elif result.wire_type == "string":  field_data["data"] = result.data
        elif result.wire_type == "bytes":   field_data["data"] = result.data
        elif result.wire_type == "length_delimited":
            if hasattr(result.data, "results"):
                field_data["data"] = await parse_results_mm(result.data.results)
            elif isinstance(result.data, list):
                field_data["data"] = await parse_results_mm(result.data)
            else:
                field_data["data"] = str(result.data)
        result_dict[str(result.field)] = field_data
    return result_dict

async def get_playstore_version_mm():
    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            None, lambda: play_scraper('com.dts.freefireth', lang='hi', country='id')
        )
        return result.get("version")
    except: return "1.132.6"

async def version_config_mm():
    try:
        app_version = await get_playstore_version_mm() or "1.132.6"
        api_url = (
            f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
            "&lang=hi&device=android&channel=android&appstore=googleplay&region=BD"
            "&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
        )
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: _client_mm.get(api_url, timeout=8.0)
        )
        if response.status_code == 200:
            data  = response.json()
            s_url = data.get("server_url")
            r_ver = data.get("remote_version")
            l_rel = data.get("latest_release_version")
            if s_url and r_ver and l_rel:
                return (l_rel, r_ver, s_url)
    except: pass
    return ("OB55", "1.132.6", "https://clientbp.ggpolarbear.com/live/")

async def get_access_token_mm(uid, password):
    url  = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    hdrs = {
        "Host":             "100067.connect.garena.com",
        "User-Agent":       "GarenaMSDK/4.0.19P4(G011A ;Android 13;en;IN;)",
        "Content-Type":     "application/json",
        "Accept-Encoding":  "gzip, deflate, br",
        "Connection":       "close"
    }
    payload = {
        "client_id":     100067,
        "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_type":   2,
        "password":      str(password).strip(),
        "response_type": "token",
        "uid":           int(str(uid).strip())
    }
    for attempt in range(2):
        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None, lambda: _client_mm.post(url, headers=hdrs, json=payload)
            )
            if response.status_code == 200:
                res_data     = response.json()
                inner        = res_data.get("data", res_data)
                open_id      = inner.get("open_id")
                access_token = inner.get("access_token")
                platform     = inner.get("platform", 4)
                if open_id and access_token:
                    return open_id, access_token, platform
            elif response.status_code == 429:
                await asyncio.sleep(1.0); continue
        except: pass
        await asyncio.sleep(0.3)
    return None

async def BuIlD_MaJoRlOgIn_PaYlOaD(OpEn_Id, AcCeSs_ToKeN, PlAtFoRm, ClIeNt_VeRsIoN, DeViCe_InFo):
    try:
        mL = MajorLogin_pb()
        mL.open_id          = OpEn_Id
        mL.access_token     = AcCeSs_ToKeN
        mL.client_version   = ClIeNt_VeRsIoN
        mL.event_time       = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        mL.game_name        = "free fire"
        mL.platform_id      = 1
        mL.system_software  = "Android OS 15 / API-35 (AP3A.240617.008/T.R4T2.24e2a71-650ec)"
        mL.system_hardware  = "Handheld"
        mL.telecom_operator = "airtel now cirkle"
        mL.network_type     = "WIFI"
        mL.screen_width     = 1666
        mL.screen_height    = 750
        mL.screen_dpi       = "360"
        mL.processor_details = "ARM64 FP ASIMD AES | 2000 | 8"
        mL.memory           = 7723
        mL.gpu_renderer     = "Mali-G52 MC2"
        mL.gpu_version      = "OpenGL ES 3.2 v1.r49p1-03bet0.19498e0ae1d5dac223383c39a2e58f04"
        mL.unique_device_id = "Google|3744f365-78fe-424a-871e-f77a0a095356"
        mL.client_ip        = DeViCe_InFo.get("account_ip", "103.109.214.50")
        mL.language         = "bn"
        mL.open_id_type     = "8"
        mL.device_type      = "Handheld"
        mL.device_model     = "realme RMX3710"
        mL.country_code     = "ME"
        mL.platform_sdk_id  = 1
        mL.network_operator_a    = "airtel now cirkle"
        mL.network_type_a        = "WIFI"
        mL.client_using_version  = "7428b253defc164018c604a1ebbfebdf"
        mL.external_storage_total      = 225554
        mL.external_storage_available  = 155321
        mL.internal_storage_total      = 733
        mL.game_disk_storage_available = 155845
        mL.game_disk_storage_total     = 225554
        mL.external_sdcard_avail_storage = 155845
        mL.external_sdcard_total_storage = 225554
        mL.login_by     = 2
        mL.library_path = "/data/app/ln8dFa29BUuPBtG4A-WwXQ==/com.dts.freefireth-tXx7bnxvKbykwJzwnEHs2Q==/lib/arm64"
        mL.reg_avatar   = 1
        mL.library_token = (
            "b8e0cd5e295eee42f5860d3c86e483dd|"
            "/data/app/ln8dFa29BUuPBtG4A-WwXQ==/com.dts.freefireth-tXx7bnxvKbykwJzwnEHs2Q==/base.apk"
        )
        mL.channel_type         = 3
        mL.cpu_type             = 2
        mL.cpu_architecture     = "64"
        mL.client_version_code  = "2019121229"
        mL.field_85             = 3
        mL.graphics_api         = "OpenGLES2"
        mL.supported_astc_bitset = 8191
        mL.login_open_id_type   = 8
        mL.loading_time         = 9754
        mL.release_channel      = "android"
        mL.extra_info = "KqsHT+PFj/2sTPjf+unI9C5rnnStUzOFVqOADw9TI8tgL2bTnmzrBM/dEzyqy4BtAVua+w9mgLRIMrjXa67/qXm0pz5uQWsxC6sd8Um7OmMNHRmy"
        mL.android_engine_init_flag = 111207
        mL.field_96  = json.dumps({"cur_rate": [60, 45, 90], "support_etc2": False}, separators=(',', ':'))
        mL.if_push   = 1
        mL.origin_platform_type  = "4"
        mL.primary_platform_type = "4"
        mL.field_102 = bytes.fromhex("4455414f055f5f0336")
        mL.field_104 = 52972
        mL.field_105 = 1
        mL.field_106 = (
            "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|"
            "https://core-bs.ggpolarbear.com/live/ABHotUpdates/|"
            "ac2c27398b1d5d95a4b6b6e04fa94066"
        )
        mL.field_107 = "1.7808b26c4b1c200c"
        return await aes_encrypt_mm(mL.SerializeToString(), AES_KEY_MM, AES_IV_MM)
    except Exception as e:
        print(f"{RED}[✕] [REDA] Login error: {e}{RS}")
        return None

async def build_majorlogin_payload_mm(open_id, access_token, platform, client_version, device_info):
    return await BuIlD_MaJoRlOgIn_PaYlOaD(open_id, access_token, platform, client_version, device_info)

async def send_majorlogin_mm(data, release_version, server_url):
    try:
        url = f"{server_url}MajorLogin"
        req_headers = headers_mm.copy()
        req_headers["ReleaseVersion"] = release_version
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: _client_mm.post(url, headers=req_headers, data=data)
        )
        if response.status_code != 200: return None
        response_content = response.content
        if len(response_content) < 40: return None
        proto_payload = response_content[64:] if len(response_content) > 64 else response_content
        res_proto = MajorLoginRes_pb()
        try:
            res_proto.ParseFromString(proto_payload)
            if res_proto.token: return res_proto
        except: pass
        for offset in range(min(128, len(proto_payload))):
            try:
                candidate = MajorLoginRes_pb()
                candidate.ParseFromString(proto_payload[offset:])
                if candidate.token: return candidate
            except: pass
        try:
            res_proto = MajorLoginRes_pb()
            res_proto.ParseFromString(response_content)
            return res_proto
        except: return None
    except: return None

async def send_getlogin_mm(data, base_url, token, release_version):
    try:
        url = f"{base_url.rstrip('/')}/GetLoginData"
        req_headers = headers_mm.copy()
        req_headers["ReleaseVersion"] = release_version
        req_headers['Authorization']  = f"Bearer {token}"
        req_headers['Host']           = "clientbp.ppmainecoonghj.com"
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: _client_mm.post(url, headers=req_headers, data=data)
        )
        if response.status_code != 200: return None
        response_content = response.content
        res_proto = GetLoginDataRes_pb()
        parsed_successfully = False
        try:
            res_proto.ParseFromString(response_content)
            if res_proto.functional_addrs or res_proto.informational_addrs:
                parsed_successfully = True
        except: pass
        if not parsed_successfully:
            for offset in range(min(128, len(response_content))):
                try:
                    candidate = GetLoginDataRes_pb()
                    candidate.ParseFromString(response_content[offset:])
                    if candidate.functional_addrs or candidate.informational_addrs:
                        res_proto = candidate; break
                except: pass
        dict_res = {}
        try:
            parsed   = Parser().parse(response_content.hex())
            dict_res = await parse_results_mm(parsed)
        except: pass
        return res_proto, dict_res
    except: return None

async def process_account_uid_pass_mm(uid, password):
    cached = cache_get(uid)
    if cached: return cached
    try:
        verconfig_res = await version_config_mm()
        if not verconfig_res: return None
        release_version, client_version, server_url = verconfig_res

        tokengrant_res = await get_access_token_mm(uid, password)
        if not tokengrant_res: return None
        open_id, access_token, platform = tokengrant_res

        device_info        = get_device_for_account_mm(uid)
        login_payload_data = await build_majorlogin_payload_mm(
            open_id, access_token, platform, client_version, device_info
        )
        if not login_payload_data: return None

        majorlogin_res = await send_majorlogin_mm(login_payload_data, release_version, server_url)
        if not majorlogin_res: return None

        getlogin_res = await send_getlogin_mm(
            login_payload_data, majorlogin_res.server_url, majorlogin_res.token, release_version
        )
        if not getlogin_res: return None
        res_proto, dict_res = getlogin_res

        acc_id   = str(majorlogin_res.account_id)
        level    = int(get_proto_field(dict_res, 6, 1))
        exp      = int(get_proto_field(dict_res, 7, 0))
        likes    = int(get_proto_field(dict_res, 8, 0))
        nickname = res_proto.nickname or get_proto_field(dict_res, 4, f"REDA_{acc_id}")
        region   = majorlogin_res.noti_region or get_proto_field(dict_res, 3, "BD")

        account_data = {
            'account_id':          majorlogin_res.account_id,
            'nickname':            nickname,
            'region':              region,
            'level':               level,
            'exp':                 exp,
            'likes':               likes,
            'open_id':             open_id,
            'access_token':        access_token,
            'platform':            str(platform),
            'token':               majorlogin_res.token,
            'server_time':         majorlogin_res.kts,
            'aes_ak':              majorlogin_res.ak,
            'iv_i':                majorlogin_res.aiv,
            'functional_addrs':    res_proto.functional_addrs or get_proto_field(dict_res, 14),
            'informational_addrs': res_proto.informational_addrs or get_proto_field(dict_res, 32),
            'release_version':     release_version,
            'client_version':      client_version,
            'server_url':          majorlogin_res.server_url,
            'login_payload_data':  login_payload_data,
            'auth_type':           'guest',
            'auth_uid':            uid,
            'auth_password':       password
        }
        cache_set(uid, account_data)
        return account_data
    except Exception as e:
        print(f"{RED}[✕] [REDA] Auth error: {e}{RS}")
        return None
