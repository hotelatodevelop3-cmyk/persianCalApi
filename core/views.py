from django.views.decorators.csrf import csrf_exempt
@csrf_exempt
def day_info(request):
    if request.method != "POST":
        return _method_not_allowed()

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _json_response({"detail": "Invalid JSON body"}, status=400)

    calendar = payload.get("calendar", "georgian").lower()
    try:
        year = int(payload["year"])
        month = int(payload["month"])
        day = int(payload["day"])
    except (KeyError, TypeError, ValueError):
        return _json_response({"detail": "Body must include integer year, month, day"}, status=400)

    if calendar in ["georgian", "gregorian"]:
        # Input is Gregorian
        try:
            g_date = date(year, month, day)
        except Exception:
            return _json_response({"detail": "Invalid Gregorian date"}, status=400)
        sy, sm, sd = gregorian_to_shamsi(year, month, day)
        s_weekday = SHAMSI_WEEKDAY_NAMES[g_date.weekday()]
        g_weekday = g_date.strftime("%A")
    elif calendar in ["persian", "shamsi", "jalali"]:
        # Input is Persian
        try:
            gy, gm, gd = shamsi_to_gregorian(year, month, day)
            g_date = date(gy, gm, gd)
        except Exception:
            return _json_response({"detail": "Invalid Persian date"}, status=400)
        sy, sm, sd = year, month, day
        s_weekday = SHAMSI_WEEKDAY_NAMES[g_date.weekday()]
        g_weekday = g_date.strftime("%A")
    else:
        return _json_response({"detail": "calendar must be 'georgian' or 'persian'"}, status=400)

    # Holiday check (by Gregorian date)
    is_holiday = Holiday.objects.filter(date=g_date).exists()
    holiday_name = None
    if is_holiday:
        holiday = Holiday.objects.get(date=g_date)
        holiday_name = holiday.name

    return _json_response({
        "input": payload,
        "gregorian": {
            "year": g_date.year,
            "month": g_date.month,
            "day": g_date.day,
            "weekday_name": g_weekday,
        },
        "persian": {
            "year": sy,
            "month": sm,
            "day": sd,
            "month_name": SHAMSI_MONTH_NAMES[sm - 1],
            "weekday_name": s_weekday,
        },
        "is_holiday": is_holiday,
        "holiday_name": holiday_name,
    })
import json
from datetime import date

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Holiday
def holiday_list(request):
    if request.method != "GET":
        return _method_not_allowed()
    holidays = Holiday.objects.all().order_by("date")
    data = [
        {
            "id": h.id,
            "name": h.name,
            "date": h.date.isoformat(),
            "description": h.description,
        }
        for h in holidays
    ]
    return _json_response({"holidays": data})


SHAMSI_MONTH_NAMES = [
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
]

# Python weekday(): Monday=0 ... Sunday=6
SHAMSI_WEEKDAY_NAMES = [
    "دوشنبه",
    "سه‌شنبه",
    "چهارشنبه",
    "پنجشنبه",
    "جمعه",
    "شنبه",
    "یکشنبه",
]


def _json_response(payload, status=200):
    return JsonResponse(payload, status=status, json_dumps_params={"ensure_ascii": False})


def _method_not_allowed():
    return _json_response({"detail": "Method not allowed"}, status=405)


def _is_gregorian_leap(gy: int) -> bool:
    return gy % 4 == 0 and (gy % 100 != 0 or gy % 400 == 0)


def _is_shamsi_leap(jy: int) -> bool:
    a = jy - 474 if jy >= 0 else jy - 473
    b = (a % 2820) + 474
    return ((b + 38) * 682) % 2816 < 682


def _validate_gregorian(gy: int, gm: int, gd: int):
    if gy < 1 or gy > 3000 or gm < 1 or gm > 12 or gd < 1 or gd > 31:
        return "Gregorian fields must be in valid ranges"

    g_days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    max_day = g_days_in_month[gm - 1]
    if gm == 2 and _is_gregorian_leap(gy):
        max_day = 29
    if gd > max_day:
        return "Invalid Gregorian date"
    return None


def _validate_shamsi(jy: int, jm: int, jd: int):
    if jy < 1 or jy > 3000 or jm < 1 or jm > 12 or jd < 1 or jd > 31:
        return "Shamsi fields must be in valid ranges"

    if jm <= 6:
        max_day = 31
    elif jm <= 11:
        max_day = 30
    else:
        max_day = 30 if _is_shamsi_leap(jy) else 29

    if jd > max_day:
        return "Invalid Shamsi date"
    return None


def gregorian_to_shamsi(gy: int, gm: int, gd: int):
    error = _validate_gregorian(gy, gm, gd)
    if error:
        raise ValueError(error)

    g_days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    j_days_in_month = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]

    gy2 = gy - 1600
    gm2 = gm - 1
    gd2 = gd - 1

    g_day_no = 365 * gy2 + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400
    for i in range(gm2):
        g_day_no += g_days_in_month[i]
    if gm2 > 1 and _is_gregorian_leap(gy):
        g_day_no += 1
    g_day_no += gd2

    j_day_no = g_day_no - 79

    j_np = j_day_no // 12053
    j_day_no %= 12053

    jy = 979 + 33 * j_np + 4 * (j_day_no // 1461)
    j_day_no %= 1461

    if j_day_no >= 366:
        jy += (j_day_no - 1) // 365
        j_day_no = (j_day_no - 1) % 365

    i = 0
    while i < 11 and j_day_no >= j_days_in_month[i]:
        j_day_no -= j_days_in_month[i]
        i += 1

    jm = i + 1
    jd = j_day_no + 1
    return jy, jm, jd


def shamsi_to_gregorian(jy: int, jm: int, jd: int):
    error = _validate_shamsi(jy, jm, jd)
    if error:
        raise ValueError(error)

    g_days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    j_days_in_month = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, 30, 29]

    jy2 = jy - 979
    jm2 = jm - 1
    jd2 = jd - 1

    j_day_no = 365 * jy2 + (jy2 // 33) * 8 + ((jy2 % 33) + 3) // 4
    for i in range(jm2):
        j_day_no += j_days_in_month[i]
    j_day_no += jd2

    g_day_no = j_day_no + 79

    gy = 1600 + 400 * (g_day_no // 146097)
    g_day_no %= 146097

    leap = True
    if g_day_no >= 36525:
        g_day_no -= 1
        gy += 100 * (g_day_no // 36524)
        g_day_no %= 36524

        if g_day_no >= 365:
            g_day_no += 1
        else:
            leap = False

    gy += 4 * (g_day_no // 1461)
    g_day_no %= 1461

    if g_day_no >= 366:
        leap = False
        g_day_no -= 1
        gy += g_day_no // 365
        g_day_no %= 365

    i = 0
    while g_day_no >= g_days_in_month[i] + (1 if i == 1 and leap else 0):
        g_day_no -= g_days_in_month[i] + (1 if i == 1 and leap else 0)
        i += 1

    gm = i + 1
    gd = g_day_no + 1
    return gy, gm, gd


def _parse_date_payload(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, _json_response({"detail": "Invalid JSON body"}, status=400)

    required_keys = ("year", "month", "day")
    if any(key not in payload for key in required_keys):
        return None, _json_response({"detail": "Body must include year, month, day"}, status=400)

    try:
        year = int(payload["year"])
        month = int(payload["month"])
        day = int(payload["day"])
    except (TypeError, ValueError):
        return None, _json_response({"detail": "year, month, day must be integers"}, status=400)

    return {"year": year, "month": month, "day": day}, None


def root(request):
    if request.method != "GET":
        return _method_not_allowed()
    return _json_response({"message": "Shamsi Calendar API is running"})


def health(request):
    if request.method != "GET":
        return _method_not_allowed()
    return _json_response({"status": "ok"})


@csrf_exempt
def convert_gregorian_to_shamsi(request):
    if request.method != "POST":
        return _method_not_allowed()

    payload, error_response = _parse_date_payload(request)
    if error_response:
        return error_response

    try:
        sy, sm, sd = gregorian_to_shamsi(payload["year"], payload["month"], payload["day"])
    except ValueError as exc:
        return _json_response({"detail": str(exc)}, status=400)

    return _json_response(
        {
            "input": payload,
            "shamsi": {
                "year": sy,
                "month": sm,
                "day": sd,
                "month_name": SHAMSI_MONTH_NAMES[sm - 1],
            },
            "formatted": f"{sy:04d}-{sm:02d}-{sd:02d}",
        }
    )


@csrf_exempt
def convert_shamsi_to_gregorian(request):
    if request.method != "POST":
        return _method_not_allowed()

    payload, error_response = _parse_date_payload(request)
    if error_response:
        return error_response

    try:
        gy, gm, gd = shamsi_to_gregorian(payload["year"], payload["month"], payload["day"])
    except ValueError as exc:
        return _json_response({"detail": str(exc)}, status=400)

    return _json_response(
        {
            "input": payload,
            "gregorian": {"year": gy, "month": gm, "day": gd},
            "formatted": f"{gy:04d}-{gm:02d}-{gd:02d}",
        }
    )


@csrf_exempt
def convert_gregorian_to_jalali(request):
    return convert_gregorian_to_shamsi(request)


@csrf_exempt
def convert_jalali_to_gregorian(request):
    return convert_shamsi_to_gregorian(request)


def today(request):
    if request.method != "GET":
        return _method_not_allowed()

    t = date.today()
    sy, sm, sd = gregorian_to_shamsi(t.year, t.month, t.day)
    return _json_response(
        {
            "shamsi": {
                "year": sy,
                "month": sm,
                "day": sd,
                "month_name": SHAMSI_MONTH_NAMES[sm - 1],
                "weekday_name": SHAMSI_WEEKDAY_NAMES[t.weekday()],
            },
            "gregorian": {"year": t.year, "month": t.month, "day": t.day},
        }
    )
