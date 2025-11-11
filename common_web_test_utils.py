import os
import re
import datetime
import requests
from typing import Optional, Tuple, List


ADMIN_LOGIN_URL = "https://biblioteca-cubo.com/Biblioteca-CUBO/public/login"
TARGET_URL = "https://biblioteca-cubo.com/Biblioteca-CUBO/public/admin/prestamos/recientes"


def _extract_csrf(html: str) -> Optional[str]:
    # soporte para inputs '_token' (Laravel) o 'csrf_token'
    for name in ("_token", "csrf_token"):
        m = re.search(rf"name=[\"']{name}[\"']\s+value=[\"']([^\"']+)[\"']", html, re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def _find_login_form(html: str) -> Tuple[Optional[str], List[str]]:
    # Devuelve (action_url, input_names)
    # Buscar el formulario cuyo action contiene 'login'
    fm = re.search(r"<form[^>]*action=\"([^\"]*login[^\"]*)\"[^>]*>(.*?)</form>", html, re.IGNORECASE | re.DOTALL)
    if not fm:
        # Cualquier form si no se encuentra el específico
        fm = re.search(r"<form[^>]*action=\"([^\"]+)\"[^>]*>(.*?)</form>", html, re.IGNORECASE | re.DOTALL)
    action = fm.group(1) if fm else None
    form_html = fm.group(2) if fm else html
    inputs = re.findall(r"<input[^>]*name=\"([^\"]+)\"", form_html, re.IGNORECASE)
    # Sanitizar action: remover backticks y espacios extra dentro de las comillas
    if action:
        action = action.strip().strip('`').strip()
    return action, inputs


def login_and_fetch(email: str, password: str) -> Tuple[requests.Session, str]:
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
        "Referer": ADMIN_LOGIN_URL,
    })

    lg = s.get(ADMIN_LOGIN_URL, timeout=30)
    token = _extract_csrf(lg.text)

    # Detectar action y nombres reales de campos del formulario
    action, inputs = _find_login_form(lg.text)
    post_url = action if action else ADMIN_LOGIN_URL
    # Normalizar URL relativa
    if post_url.startswith("/"):
        post_url = "https://biblioteca-cubo.com" + post_url

    payload = {
        # Campos comunes; se reasignan abajo si existen en el form
        "email": email,
        "password": password,
    }
    if token:
        payload["_token"] = token

    # Ajustar nombres de campos según los inputs del form
    # Candidatos para email/usuario y contraseña
    email_keys = ["email", "correo", "usuario", "username"]
    pass_keys = ["password", "contraseña", "contrasena"]
    # Mapear si el form usa otros nombres
    for k in email_keys:
        if k in inputs:
            payload[k] = email
            # Eliminar el genérico si el nombre es diferente
            if k != "email":
                payload.pop("email", None)
            break
    for k in pass_keys:
        if k in inputs:
            payload[k] = password
            if k != "password":
                payload.pop("password", None)
            break
    # Añadir remember solo si existe en el form
    if "remember" in inputs:
        payload["remember"] = "on"

    s.post(post_url, data=payload, timeout=30, allow_redirects=True)
    r = s.get(TARGET_URL, timeout=30)
    r.raise_for_status()

    html = r.text
    return s, html


def looks_like_login(html: str) -> bool:
    return bool(
        re.search(r"Iniciar sesi[óo]n|email\s*:\s*|contrase[ñn]a|password|login-wrapper", html, flags=re.IGNORECASE)
    )


def debug_login(session: requests.Session, html: str) -> str:
    # Proporciona información básica para diagnosticar por qué no hay sesión
    token = _extract_csrf(html)
    action, inputs = _find_login_form(html)
    cookies = ", ".join([f"{c.name}" for c in session.cookies])
    return (
        f"csrf={'present' if token else 'missing'}; "
        f"action={'none' if not action else action}; "
        f"inputs={inputs}; "
        f"cookies={cookies}"
    )


MONTHS_ES = {
    "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
    "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12,
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}
MONTHS_EN = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
}


def parse_date(text: str) -> Optional[datetime.date]:
    text = text.strip()
    hoy = datetime.date.today()

    # Relative: "Prestado hace X días"
    m = re.search(r"prestado\s+hace\s+(\d{1,3})\s+d[ií]as", text, re.IGNORECASE)
    if m:
        dias = int(m.group(1))
        return hoy - datetime.timedelta(days=dias)

    # dd Mon yyyy (ES/EN abbreviations) y "Vence: dd Mon yyyy"
    m = re.search(r"\b(\d{1,2})\s+([A-Za-zñÑ]{3,9})\s+(\d{4})\b", text)
    if m:
        d = int(m.group(1))
        mon = m.group(2).lower()
        y = int(m.group(3))
        mon_num = MONTHS_ES.get(mon) or MONTHS_EN.get(mon)
        if mon_num:
            try:
                return datetime.date(y, mon_num, d)
            except ValueError:
                pass

    # dd de mes yyyy (español largo)
    m = re.search(r"\b(\d{1,2})\s+de\s+([A-Za-zñÑ]{3,9})\s+(\d{4})\b", text, re.IGNORECASE)
    if m:
        d = int(m.group(1))
        mon = m.group(2).lower()
        y = int(m.group(3))
        mon_num = MONTHS_ES.get(mon)
        if mon_num:
            try:
                return datetime.date(y, mon_num, d)
            except ValueError:
                pass

    # dd/mm/yyyy
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", text)
    if m:
        d = int(m.group(1)); mon_num = int(m.group(2)); y = int(m.group(3))
        try:
            return datetime.date(y, mon_num, d)
        except ValueError:
            pass

    # yyyy-mm-dd
    m = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", text)
    if m:
        y = int(m.group(1)); mon_num = int(m.group(2)); d = int(m.group(3))
        try:
            return datetime.date(y, mon_num, d)
        except ValueError:
            pass

    return None


def extract_all_dates(html: str) -> List[datetime.date]:
    dates: List[datetime.date] = []
    # Buscar todas las frases plausibles de fecha, incluyendo "Vence: dd Mon yyyy"
    candidates = re.findall(
        r"(vence\s*:\s*\d{1,2}\s+[A-Za-zñÑ]{3,9}\s+\d{4}|prestado\s+hace\s+\d{1,3}\s+d[ií]as|\d{1,2}\s+[A-Za-zñÑ]{3,9}\s+\d{4}|\d{1,2}\s+de\s+[A-Za-zñÑ]{3,9}\s+\d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{1,2}-\d{1,2})",
        html,
        flags=re.IGNORECASE,
    )
    for c in candidates:
        d = parse_date(c)
        if d:
            dates.append(d)
    return dates


def extract_due_dates(html: str) -> List[datetime.date]:
    # Extraer específicamente fechas de vencimiento "Vence: dd Mon yyyy"
    dates: List[datetime.date] = []
    candidates = re.findall(r"vence\s*:\s*(\d{1,2}\s+[A-Za-zñÑ]{3,9}\s+\d{4})", html, flags=re.IGNORECASE)
    for c in candidates:
        d = parse_date(c)
        if d:
            dates.append(d)
    return dates


def extract_status_counts(html: str) -> Tuple[int, int, int]:
    # Contar ocurrencias de etiquetas de estado visibles en items
    activos = len(re.findall(r"\bactivo\b", html, flags=re.IGNORECASE))
    por_vencer = len(re.findall(r"\bpor\s*vencer\b", html, flags=re.IGNORECASE))
    vencidos = len(re.findall(r"\bvencid[oa]s?\b", html, flags=re.IGNORECASE))
    return activos, por_vencer, vencidos


def extract_metrics(html: str) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    # Buscar métricas en tarjetas tipo
    # "PRÉSTAMOS ACTIVOS" (número cerca), "POR VENCER", "VENCIDOS"
    def find_near(label_regex: str) -> Optional[int]:
        # número antes del label en la misma tarjeta
        m = re.search(rf"(\d{{1,4}})[^\d]{{0,40}}{label_regex}", html, flags=re.IGNORECASE)
        if m:
            return int(m.group(1))
        # número después del label
        m = re.search(rf"{label_regex}[^\d]{{0,40}}(\d{{1,4}})", html, flags=re.IGNORECASE)
        if m:
            return int(m.group(1))
        return None

    activos = find_near(r"pr[ée]stamos\s+activos")
    por_vencer = find_near(r"por\s+vencer")
    vencidos = find_near(r"vencid[oa]s")
    return activos, por_vencer, vencidos


def detect_recent_range(html: str) -> Optional[int]:
    m = re.search(r"([úu]ltimos|recientes)[^\d]{0,20}(\d{1,3})\s+d[ií]as", html, flags=re.IGNORECASE)
    if m:
        return int(m.group(2))
    return None
