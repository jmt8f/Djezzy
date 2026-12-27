#REDA&JULIAN
import os, asyncio
from REDAcFg import *
from REDAuTl import (
    stats_inc, stats_add_fail,
    get_next_avatar, optimize_tcp_socket,
    safe_close_writer, resolve_host_cloudflare,
    build_tcp_startup_packet_mm, send_keep_alive_mm,
    reda_SendInv_packet,
    online_accounts, online_lock,
)
from REDAuTl  import TARGET_UID as _TU
import REDAuTl as _U
from REDAaUt  import process_account_uid_pass_mm

ACCOUNTS_TXT_FILE = "REDA.txt"


def load_accounts_from_reda_txt():
    accounts = []
    if os.path.exists(ACCOUNTS_TXT_FILE):
        try:
            with open(ACCOUNTS_TXT_FILE, "r", encoding="utf-8") as f:
                for line in f.readlines():
                    l = line.strip()
                    if not l or l.startswith("#") or l.startswith("//"): continue
                    parts = None
                    for delim in [":", "|", ",", " "]:
                        if delim in l:
                            p = [x.strip() for x in l.split(delim, 1)]
                            if len(p) == 2 and p[0] and p[1]:
                                parts = p; break
                    if parts:
                        u, p = parts
                        if u.isdigit():
                            accounts.append({"uid": u, "password": p})
        except Exception as e:
            print(f"{RED}[✕] File read error: {e}{RS}")
    return accounts

async def RuN_AcCoUnT_OnLiNe_WoRkEr(AcCoUnT_DaTa):
    AcC_Id   = str(AcCoUnT_DaTa['account_id'])
    NiCkNaMe = AcCoUnT_DaTa.get('nickname', 'REDA')
    LeVeL    = AcCoUnT_DaTa.get('level', 1)
    FuNc_AdDrS = AcCoUnT_DaTa.get('functional_addrs')
    KeY      = AcCoUnT_DaTa.get('aes_ak')
    Iv       = AcCoUnT_DaTa.get('iv_i')
    if not FuNc_AdDrS: return
    iP, PoRt = FuNc_AdDrS.split(":")
    while True:
        WrItEr = None; ReAdEr = None
        try:
            TcP_StArTuP = await build_tcp_startup_packet_mm(
                AcCoUnT_DaTa['account_id'], AcCoUnT_DaTa['token'],
                AcCoUnT_DaTa['server_time'], AcCoUnT_DaTa['aes_ak'],
                AcCoUnT_DaTa['iv_i'], typ='OnLine'
            )
            ReS_iP = await resolve_host_cloudflare(iP)
            ReAdEr, WrItEr = await asyncio.open_connection(ReS_iP, int(PoRt))
            RaW_SoCk = WrItEr.get_extra_info('socket')
            if RaW_SoCk: optimize_tcp_socket(RaW_SoCk)
            WrItEr.write(bytes.fromhex(TcP_StArTuP)); await WrItEr.drain()
            InIt_Ka = await send_keep_alive_mm()
            if InIt_Ka and not WrItEr.is_closing():
                WrItEr.write(InIt_Ka); await WrItEr.drain()
            print(f"{GOLD}=>{RS}  {GREEN}CoNNeCTeD{RS} | {CYAN}UiD{RS} {GOLD}{AcC_Id}{RS} | {CYAN}NaMe{RS} {GOLD}{NiCkNaMe}{RS} | {CYAN}LvL{RS} {VIOLET}{LeVeL}{RS}")
            stats_inc("connected")
            with online_lock:
                online_accounts.append({'uid': AcC_Id, 'nickname': NiCkNaMe, 'level': LeVeL, 'writer': WrItEr, 'key': KeY, 'iv': Iv})
            Ka_ByTeS = await send_keep_alive_mm()
            while True:
                WrItEr.write(Ka_ByTeS); await WrItEr.drain()
                try:
                    DaTa = await asyncio.wait_for(ReAdEr.read(1024), timeout=KEEP_ALIVE_INTERVAL)
                    if DaTa == b'': raise ConnectionError("Server closed")
                except asyncio.TimeoutError: pass
        except asyncio.CancelledError:
            try:
                with online_lock:
                    online_accounts[:] = [a for a in online_accounts if a['uid'] != AcC_Id]
            except: pass
            await safe_close_writer(WrItEr)
            raise
        except Exception as e:
            stats_inc("connected", -1 if _U._stats.get("connected", 0) > 0 else 0)
            stats_inc("failed")
            stats_inc("total_fail")
            stats_add_fail(AcC_Id, str(e)[:60])
            try:
                with online_lock:
                    online_accounts[:] = [a for a in online_accounts if a['uid'] != AcC_Id]
            except: pass
            await safe_close_writer(WrItEr)
            await asyncio.sleep(5)

async def run_account_online_worker_mm(account_data):
    return await RuN_AcCoUnT_OnLiNe_WoRkEr(account_data)

async def REDA_WoRkEr_LoGiN_QuEuE(WoRkEr_Id, QuEuE):
    while True:
        try:
            AcC_InFo = await QuEuE.get()
        except asyncio.CancelledError:
            break
        if AcC_InFo is None:
            QuEuE.task_done(); break
        UiD = AcC_InFo['uid']; PwD = AcC_InFo['password']
        AcCoUnT_DaTa = None
        for AtTeMpT in range(1, MAX_LOGIN_ATTEMPTS + 1):
            try:
                AcCoUnT_DaTa = await process_account_uid_pass_mm(UiD, PwD)
                if AcCoUnT_DaTa: break
                else:
                    if AtTeMpT < MAX_LOGIN_ATTEMPTS: await asyncio.sleep(1.5)
            except:
                if AtTeMpT < MAX_LOGIN_ATTEMPTS: await asyncio.sleep(1.5)
        if not AcCoUnT_DaTa:
            stats_inc("failed"); stats_inc("total_fail")
            stats_add_fail(UiD, "Login failed after retries")
            QuEuE.task_done(); continue
        asyncio.create_task(RuN_AcCoUnT_OnLiNe_WoRkEr(AcCoUnT_DaTa))
        await asyncio.sleep(0.8)
        QuEuE.task_done()

async def worker_login_queue(worker_id, queue):
    return await REDA_WoRkEr_LoGiN_QuEuE(worker_id, queue)

async def REDA_MaIn_LoOp():
    AcCoUnTs = load_accounts_from_reda_txt()
    if not AcCoUnTs:
        print(f"{RED}[✕] No accounts found in '{ACCOUNTS_TXT_FILE}'!{RS}")
        print(f"{GOLD}[💡] Format required: UID:PASSWORD{RS}")
        return
    ToTaL = len(AcCoUnTs)
    QuEuE = asyncio.Queue()
    for IdX, AcC in enumerate(AcCoUnTs, start=1):
        await QuEuE.put({'idx': IdX, 'total': ToTaL, 'uid': AcC['uid'], 'password': AcC['password']})
    for _ in range(NUM_WORKERS):
        await QuEuE.put(None)
    WoRkErS = []
    for W in range(1, NUM_WORKERS + 1):
        T = asyncio.create_task(REDA_WoRkEr_LoGiN_QuEuE(W, QuEuE))
        WoRkErS.append(T)
    await asyncio.gather(*WoRkErS, return_exceptions=True)
    while True:
        await asyncio.sleep(60)

async def mm_main_loop():
    return await REDA_MaIn_LoOp()

async def REDA_SeNd_BuRsT(AcC, TaRgEt_UiD):
    SeNt = 0
    for i in range(BURST_REQUESTS):
        if TaRgEt_UiD is None or _U.TARGET_UID is None:
            break
        try:
            AvAtAr_Id = get_next_avatar()
            PkT = await reda_SendInv_packet(AcC['uid'], TaRgEt_UiD, AvAtAr_Id, AcC['key'], AcC['iv'])
            if PkT and not AcC['writer'].is_closing():
                AcC['writer'].write(PkT)
                await AcC['writer'].drain()
                SeNt += 1
                stats_inc("sent")
        except Exception as e:
            stats_inc("total_fail")
            stats_add_fail(AcC['uid'], f"Blast: {str(e)[:50]}")
        if i < BURST_REQUESTS - 1:
            await asyncio.sleep(BURST_SEND_WAIT)
    return SeNt

async def REDA_AcCoUnT_BlAsT_LoOp(AcC):
    while True:
        try:
            TaRgEt = _U.TARGET_UID
            if TaRgEt is None:
                await asyncio.sleep(1.0); continue
            if AcC['writer'].is_closing(): break
            await REDA_SeNd_BuRsT(AcC, TaRgEt)
            await asyncio.sleep(BURST_PAUSE_WAIT)
        except asyncio.CancelledError: break
        except Exception: await asyncio.sleep(2.0)

async def vbadge_dispatcher_loop():
    while True:
        with online_lock:
            if len(online_accounts) > 0: break
        await asyncio.sleep(0.5)
    AcTiVe_TaSkS = {}
    while True:
        try:
            with online_lock:
                SnApShOt = list(online_accounts)
            for AcC in SnApShOt:
                UiD_Key = AcC['uid']
                if UiD_Key not in AcTiVe_TaSkS or AcTiVe_TaSkS[UiD_Key].done():
                    TaSk = asyncio.create_task(REDA_AcCoUnT_BlAsT_LoOp(AcC))
                    AcTiVe_TaSkS[UiD_Key] = TaSk
            DeAd = [k for k, t in AcTiVe_TaSkS.items() if t.done()]
            for k in DeAd: AcTiVe_TaSkS.pop(k, None)
            await asyncio.sleep(2.0)
        except asyncio.CancelledError:
            for t in AcTiVe_TaSkS.values(): t.cancel()
            break
        except Exception: await asyncio.sleep(2)

async def bot_blast_task(acc, cycle_no):
    return await REDA_SeNd_BuRsT(acc, _U.TARGET_UID)
