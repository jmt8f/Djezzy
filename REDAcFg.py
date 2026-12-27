#REDA&JULIAN

MAGENTA = "\033[38;5;201m"
CYAN    = "\033[38;5;51m"
GREEN   = "\033[38;5;46m"
GOLD    = "\033[38;5;220m"
VIOLET  = "\033[38;5;141m"
RED     = "\033[38;5;196m"
WHITE   = "\033[38;5;231m"
GRAY    = "\033[38;5;242m"
RS      = "\033[0m"
BOLD    = "\033[1m"

ACCOUNTS_TXT_FILE = "REDA.txt"
TOKEN_CACHE_FILE  = "token_cache.json"
DEVICES_FILE      = "devices.json"

TOKEN_CACHE_TTL      = 1200
KEEP_ALIVE_INTERVAL  = 5.0
MAX_LOGIN_ATTEMPTS   = 2
NUM_WORKERS          = 3
REQ_PER_BOT_PER_SEC  = 8
V_INTERVAL           = 1.0

BURST_REQUESTS   = 3    
BURST_SEND_WAIT  = 6.0   
BURST_PAUSE_WAIT = 6.0   

AVATAR_POOL = [
    902055033, 902055004, 902055031, 902055001, 902055032,
    902055006, 902055006, 902055005, 902055003, 902055001,
    902054017, 902054007, 902052027, 902051038, 902027016,
    902027017, 902028018, 902034023, 902000067,
]


AES_KEY_MM = b'Yg&tc%DEuh6%Zc^8'
AES_IV_MM  = b'6oyZDr22E3ychjM%'


headers_mm = {
    'User-Agent':       'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
    'Connection':       'Keep-Alive',
    'Accept-Encoding':  'gzip',
    'Content-Type':     'application/x-www-form-urlencoded',
    'Expect':           '100-continue',
    'X-Unity-Version':  '2018.4.12f1',
    'X-GA-SV':          '1789535859',
    'X-GA':             'v1 1',
    'ReleaseVersion':   'OB55'
}

CLOUDFLARE_PRIMARY_DNS   = "1.1.1.1"
CLOUDFLARE_SECONDARY_DNS = "1.0.0.1"
_DNS_CACHE_TTL = 300.0
