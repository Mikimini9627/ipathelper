import os
import atexit
import importlib.resources as pkg_resources
from ctypes import cdll, windll, wintypes, POINTER, c_bool, c_int, c_uint, c_ushort, c_char_p, c_void_p, c_ubyte
from sys import maxsize

from .ipathelper import (
    # 定数: 開催場
    KAISAI_SAPPORO, KAISAI_HAKODATE, KAISAI_FUKUSHIMA, KAISAI_NIIGATA,
    KAISAI_TOKYO, KAISAI_NAKAYAMA, KAISAI_CHUKYO, KAISAI_KYOTO,
    KAISAI_HANSHIN, KAISAI_KOKURA, KAISAI_SONODA, KAISAI_HIMEJI,
    KAISAI_NAGOYA, KAISAI_MONBETSU, KAISAI_MORIOKA, KAISAI_MIZUSAWA,
    KAISAI_URAWA, KAISAI_FUNABASHI, KAISAI_OI, KAISAI_KAWASAKI,
    KAISAI_KASAMATSU, KAISAI_KANAZAWA, KAISAI_KOCHI, KAISAI_SAGA,
    KAISAI_LONGCHAMP, KAISAI_SHATIN, KAISAI_SANTAANITA,
    KAISAI_DEAUVILLE, KAISAI_DEAUVILE,
    KAISAI_CHURCHILLDOWNS, KAISAI_ABDULAZIZ, KAISAI_ASCOT,
    KAISAI_BELMONTPARK,
    # 定数: 方式
    HOUSHIKI_NORMAL, HOUSHIKI_FORMATION, HOUSHIKI_BOX,
    HOUSHIKI_WHEEL_1ST, HOUSHIKI_WHEEL_2ND, HOUSHIKI_WHEEL_3RD,
    HOUSHIKI_WHEEL_1ST_2ND, HOUSHIKI_WHEEL_1ST_3RD, HOUSHIKI_WHEEL_2ND_3RD,
    HOUSHIKI_WHEEL_MULTI_AXIS1, HOUSHIKI_WHEEL_MULTI_AXIS2,
    # 定数: 式別
    SHIKIBETSU_WIN, SHIKIBETSU_PLACE, SHIKIBETSU_BRACKETQUINELLA,
    SHIKIBETSU_QUINELLA, SHIKIBETSU_QUINELLAPLACE, SHIKIBETSU_EXACTA,
    SHIKIBETSU_TRIO, SHIKIBETSU_TRIFECTA, SHIKIBETSU_WINPLACE,
    # 定数: オッズ状態
    ODDS_STATUS_NORMAL, ODDS_STATUS_CANCEL, ODDS_STATUS_UNACQUIRED,
    # 定数: レースの発売状態(ST_RACECARD_DATA.RaceStatus)
    RACE_STATUS_ON_SALE, RACE_STATUS_CLOSED, RACE_STATUS_CANCELED,
    RACE_STATUS_BEFORE_SALE, RACE_STATUS_UNKNOWN,
    # 定数: その他
    DAYTYPE_TODAY, DAYTYPE_BEFORE,
    BETFLAG_NORMAL, BETFLAG_WIN5, BETFLAG_INTERNATIONAL, BETFLAG_INTERNAL,
    DECISIONFLAG_PARSE_FAILED,
    DECISIONFLAG_DEFAULT, DECISIONFLAG_NORMAL, DECISIONFLAG_DEADLINE,
    DECISIONFLAG_CANCEL, DECISIONFLAG_FLATMATESCANCEL, DECISIONFLAG_HIT,
    DECISIONFLAG_MISS, DECISIONFLAG_BACK, DECISIONFLAG_PARTCANCEL,
    DECISIONFLAG_INVALID, DECISIONFLAG_SALECANCEL,
    WEEKDAY_SUNDAY, WEEKDAY_MONDAY, WEEKDAY_TUESDAY, WEEKDAY_WEDNESDAY,
    WEEKDAY_THURSDAY, WEEKDAY_FRIDAY, WEEKDAY_SATURDAY,
    SUCCESS, UNSUCCESS, FAILED_CHUOU, FAILED_CHIHOU,
    FAILED_COMMUNICATE_CHUOU, FAILED_COMMUNICATE_CHIHOU,
    FAILED_OUT_OF_SERVICE, RESULT_UNKNOWN, PARTIALLY_PURCHASED,
    # 定数: 列数・上限
    UMABAN_COLUMN_COUNT, UMABAN_TICKET_COLUMN_COUNT, WIN5_RACE_COUNT,
    MAX_TOTAL_AMOUNT_PER_SEND, MAX_WIN5_AUTO_BET_COUNT,
    DEFAULT_RETRY_COUNT, DEPOSIT_DEFAULT_VALUE, DEFAULT_CONFIRM_TIMEOUT,
    DEFAULT_BET_INTERVAL, DEFAULT_WAIT_TIME,
    # 定数: WIN5 の購入方式
    WIN5_AUTO_SELECT, WIN5_AUTO_RANDOM,
    # 定数: ログ
    LOG_LEVEL_TRACE, LOG_LEVEL_INFO, LOG_LEVEL_WARN, LOG_LEVEL_ERROR,
    LOG_CALLBACK,
    # クラス
    ST_TICKET_DATA, ST_PURCHASE_DATA,
    ST_TICKET_DATA_DETAIL, ST_TICKET_DATA_INTERNAL,
    ST_PURCHASE_DATA_INTERNAL, ST_BET_DATA, ST_BET_DATA_WIN5,
    ST_ODDS_DATA, ST_ODDS_DETAIL, ST_ODDS_DATA_INTERNAL,
    ST_RACECARD_DATA, ST_ENTRY_DETAIL, ST_RACECARD_DATA_INTERNAL,
    ST_NOTICE_DATA, ST_NOTICE_ITEM, ST_NOTICE_DATA_INTERNAL,
    ST_KAISAI_DATA, ST_KAISAI_ITEM, ST_KAISAI_RACE,
    ST_KAISAI_DATA_INTERNAL, ST_KAISAI_ITEM_INTERNAL,
    ST_VENUE_RESULT, ST_LAST_RESULT,
    # 関数
    login, logout, deposit, withdraw, get_purchase_data,
    get_bet_instance, get_bet_instance_win5, bet, bet_win5,
    set_auto_deposit_flag, get_odds, get_race_card, get_notice,
    set_log_callback, bet_win5_auto, get_kaisai_list,
    get_purchase_summary, get_receipt_numbers, get_last_result,
)
import ipathelper.ipathelper as _core


def _get_dll_path():
    '''
        アーキテクチャに応じたDLLのパスを取得する。
        インストール済み環境・ソースからの実行どちらでも動作する。
    '''
    arch = "x64" if maxsize > 2 ** 32 else "x86"
    dll_name = "IpatHelper.dll"

    try:
        ref = pkg_resources.files("ipathelper") / arch / dll_name
        with pkg_resources.as_file(ref) as dll_path:
            return str(dll_path)
    except (TypeError, FileNotFoundError, ModuleNotFoundError):
        pass

    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, arch, dll_name)


def _init():
    '''
        モジュールのイニシャライズ（import時に自動実行）
    '''
    dll_path = _get_dll_path()

    if not os.path.exists(dll_path):
        return False

    # 公開関数はすべて __cdecl。WinDLL(=windll) は StdCall のため x86 で規約が食い違う。
    _core.lib = cdll.LoadLibrary(dll_path)

    _core.lib.SetLogCallback.restype = None
    _core.lib.SetLogCallback.argtypes = [LOG_CALLBACK, c_int]

    _core.lib.Login.restype = c_uint
    _core.lib.Login.argtypes = [c_char_p, c_char_p, c_char_p, c_char_p]

    _core.lib.Logout.restype = c_uint
    _core.lib.Logout.argtypes = []

    _core.lib.Deposit.restype = c_uint
    _core.lib.Deposit.argtypes = [c_uint, c_ushort]

    _core.lib.Withdraw.restype = c_uint
    _core.lib.Withdraw.argtypes = [c_ushort]

    _core.lib.GetPurchaseData.restype = c_uint
    _core.lib.GetPurchaseData.argtypes = [c_void_p]

    _core.lib.ReleasePurchaseData.restype = None
    _core.lib.ReleasePurchaseData.argtypes = [POINTER(ST_PURCHASE_DATA_INTERNAL)]

    # 第1引数(開催場)はネイティブ側が unsigned short。
    # 残りの1バイト引数は unsigned char のため c_ubyte を使う。
    _core.lib.GetBetInstance.restype = c_uint
    _core.lib.GetBetInstance.argtypes = [c_ushort, c_ubyte, c_ushort, c_ubyte, c_ubyte, c_ubyte, c_ubyte, c_uint, c_char_p, c_void_p]

    _core.lib.Bet.restype = c_uint
    _core.lib.Bet.argtypes = [c_void_p, c_ushort, c_ushort]

    _core.lib.GetBetInstanceWin5.restype = c_uint
    _core.lib.GetBetInstanceWin5.argtypes = [c_uint, c_ushort, c_ubyte, c_ubyte, c_char_p, c_void_p]

    _core.lib.BetWin5.restype = c_uint
    _core.lib.BetWin5.argtypes = [ST_BET_DATA_WIN5, c_ushort]

    _core.lib.BetWin5Auto.restype = c_uint
    _core.lib.BetWin5Auto.argtypes = [c_ubyte, c_char_p, c_ushort, c_uint, c_ushort, c_ubyte, c_ubyte]

    # 入金額はネイティブ側が unsigned int。c_ushort にすると 65,535 円を超える
    # 自動入金額が切り捨てられる。
    _core.lib.SetAutoDepositFlag.restype = c_uint
    _core.lib.SetAutoDepositFlag.argtypes = [c_bool, c_uint, c_ushort]

    _core.lib.GetOdds.restype = c_uint
    _core.lib.GetOdds.argtypes = [c_ushort, c_ubyte, c_ubyte, c_void_p]

    _core.lib.ReleaseOddsData.restype = None
    _core.lib.ReleaseOddsData.argtypes = [POINTER(ST_ODDS_DATA_INTERNAL)]

    _core.lib.GetRaceCard.restype = c_uint
    _core.lib.GetRaceCard.argtypes = [c_ushort, c_ubyte, c_void_p]

    _core.lib.ReleaseRaceCardData.restype = None
    _core.lib.ReleaseRaceCardData.argtypes = [POINTER(ST_RACECARD_DATA_INTERNAL)]

    _core.lib.GetNotice.restype = c_uint
    _core.lib.GetNotice.argtypes = [c_void_p]

    _core.lib.ReleaseNoticeData.restype = None
    _core.lib.ReleaseNoticeData.argtypes = [POINTER(ST_NOTICE_DATA_INTERNAL)]

    _core.lib.GetKaisaiList.restype = c_uint
    _core.lib.GetKaisaiList.argtypes = [c_void_p]

    _core.lib.ReleaseKaisaiData.restype = None
    _core.lib.ReleaseKaisaiData.argtypes = [POINTER(ST_KAISAI_DATA_INTERNAL)]

    # 以下の3つは後から追加された関数。旧版のDLLでも import は成功するよう、
    # 存在するときだけ設定する(無い場合は呼び出した時点でエラーになる)。
    if hasattr(_core.lib, "GetPurchaseSummary"):
        _core.lib.GetPurchaseSummary.restype = c_uint
        _core.lib.GetPurchaseSummary.argtypes = [c_void_p]

    if hasattr(_core.lib, "GetReceiptNumbers"):
        _core.lib.GetReceiptNumbers.restype = c_uint
        _core.lib.GetReceiptNumbers.argtypes = [POINTER(c_uint), c_uint, POINTER(c_uint)]

    if hasattr(_core.lib, "GetLastResult"):
        _core.lib.GetLastResult.restype = c_uint
        _core.lib.GetLastResult.argtypes = [POINTER(ST_LAST_RESULT)]

    if maxsize > 2 ** 32:
        windll.kernel32.FreeLibrary.argtypes = [wintypes.HMODULE]

    return True


def _uninit():
    '''
        モジュールのファイナライズ（プログラム終了時に自動実行）

        DLL を解放する前にログコールバックを解除する。解除せずに解放すると、
        DLL 内から既に無効な Python のコールバックを呼ぶ可能性がある。
        SetLogCallback は DLL 側で排他ロックを取るため、戻った時点で
        実行中のコールバックは存在しない。

        なお logout() はここでは呼ばない。終了処理で通信を始めると
        プロセスの終了が長時間ブロックされ得るため、サーバ側のセッションを
        確実に閉じたい場合は利用者側で logout() を呼ぶこと。
    '''
    if _core.lib is None:
        return

    try:
        set_log_callback(None)
    except Exception:
        pass    # 解除に失敗しても解放は続ける

    libraryHandle = _core.lib._handle
    del _core.lib
    _core.lib = None

    windll.kernel32.FreeLibrary(libraryHandle)


# import時にDLLを自動ロード
_init()

# プログラム終了時にDLLを自動アンロード
atexit.register(_uninit)
