#REDA&JULIAN
import os, sys, time, asyncio, signal, webbrowser
from threading import Thread

import REDAuTl as _U
from REDAcFg import *
from REDAuTl  import animate_logo
from REDAwRk  import (
    load_accounts_from_reda_txt,
    REDA_MaIn_LoOp,
    vbadge_dispatcher_loop,
)
from REDAdSh  import start_flask_server

def REDA_PrInT_BaNnEr(PoRt=3197, AcCoUnTs_CoUnT=0):
    G=GOLD; C=CYAN; Mg=MAGENTA; Gr=GREEN; V=VIOLET; W=WHITE; B=BOLD; Rs=RS
    Ar=f"{G}=>{Rs}"
    print()
    print(f"{G}[+]{W}{B}               R32 x ViP SpaM               {Rs}{G}[+]{Rs}")
    print()
    print(f"{Ar}  {C}DeV   {Rs}: {Mg}{B}REDA{Rs}")
    print(f"{Ar}  {C}DeV   {Rs}: {Mg}{B}JULIAN{Rs}")
    print(f"{Ar}  {C}TeaM  {Rs}: {V}{B}R32 TEAM{Rs}")
    print()
    print(f"{Ar}  {C}FiLe SoUrCe{Rs} : {W}{ACCOUNTS_TXT_FILE}{Rs}")
    print()
    print(f"  {Gr}[🌐] DaShBoaRD{Rs} : {C}http://127.0.0.1:{PoRt}{Rs}")
    print()
    if AcCoUnTs_CoUnT > 0:
        print(f"  {Gr}[+] LOaDeD {B}{AcCoUnTs_CoUnT}{Rs}{Gr} aCcOuNTs FrOm {W}{ACCOUNTS_TXT_FILE}{Rs}")
    print()

def _REDA_SiGnAl_HaNdLeR(sig, frame):
    sys.exit(0)

def main():
    animate_logo()

    signal.signal(signal.SIGINT,  _REDA_SiGnAl_HaNdLeR)
    signal.signal(signal.SIGTERM, _REDA_SiGnAl_HaNdLeR)

    PoRt      = start_flask_server(3197)
    DaSh_UrL  = f"http://127.0.0.1:{PoRt}" if PoRt else "http://127.0.0.1:3197"
    accounts  = load_accounts_from_reda_txt() if os.path.exists(ACCOUNTS_TXT_FILE) else []

    REDA_PrInT_BaNnEr(PoRt=3197, AcCoUnTs_CoUnT=len(accounts))

    if PoRt:
        try: webbrowser.open(DaSh_UrL)
        except: pass

    def REDA_RuN_EnGiNe():
        async def RuN_AlL():
            if accounts:
                asyncio.create_task(REDA_MaIn_LoOp())
                await asyncio.sleep(2)
            while _U.TARGET_UID is None:
                await asyncio.sleep(0.5)
            await vbadge_dispatcher_loop()
        asyncio.run(RuN_AlL())

    Thread(target=REDA_RuN_EnGiNe, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    try:
        import aiohttp, httpx, google_play_scraper, protobuf_decoder
    except ImportError:
        os.system("pip install aiohttp httpx google-play-scraper protobuf-decoder")
    try:
        from flask import Flask, jsonify, request, render_template_string
        FLASK_AVAILABLE = True
    except ImportError:
        os.system("pip install flask")
        try:
            from flask import Flask, jsonify, request, render_template_string
            FLASK_AVAILABLE = True
        except ImportError:
            FLASK_AVAILABLE = False

    main()
