import base64
import json
import locale
import os
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import flet as ft

CONFIG_PATH = Path.home() / ".ado_ticket_git_helper.json"

I18N = {
    "zh": {
        "app_title": "Azure Ticket -> Git 消息生成器",
        "headline": "Azure DevOps Ticket -> Git 信息助手",
        "subtitle": "支持粘贴 URL 自动提取 Ticket ID 与标题（标题读取建议填写 PAT）。",
        "url_label": "Azure DevOps Ticket URL",
        "url_hint": "粘贴工单 URL，例如 https://dev.azure.com/{org}/{project}/_workitems/edit/1234",
        "pat_label": "PAT（可选，用于自动读取标题）",
        "ca_label": "CA 证书路径（可选，企业 VPN 证书场景）",
        "ca_hint": "例如 /Users/you/certs/company-root.pem",
        "remember_login": "记住登录信息（保存 PAT）",
        "insecure_ssl": "关闭 SSL 校验（默认开启，不安全）",
        "debug_http": "终端输出 HTTP 调试日志",
        "language_label": "界面语言",
        "ticket_id": "Ticket ID",
        "ticket_title": "Ticket 标题",
        "branch_label": "Git Branch 名称",
        "commit_label": "Commit Message",
        "push_label": "Push 命令",
        "advanced_title": "高级选项（PAT / 证书 / 调试）",
        "manual_title": "手动输入（Ticket ID / 标题）",
        "pick_cert": "选择证书文件",
        "test_connection": "测试连接",
        "clear_saved": "清除已保存登录信息",
        "fetch_from_url": "从 URL 自动读取",
        "generated_result": "生成结果",
        "copy": "复制",
        "status_copied": "已复制：{label}",
        "status_empty_not_copied": "{label} 为空，未复制。",
        "status_enter_url": "请先输入 Ticket URL。",
        "status_id_not_found": "无法从 URL 中识别 Ticket ID，请手动填写。",
        "status_id_extracted": "已从 URL 提取 Ticket ID: {ticket_id}",
        "status_title_loaded": "已自动读取 Ticket 标题。",
        "status_title_empty": "读取成功，但标题为空，请手动填写。",
        "status_http_failed_with_detail": "读取标题失败（HTTP {code}）。请检查 PAT 权限/有效期。详情: {detail}",
        "status_http_failed": "读取标题失败（HTTP {code}）。请检查 PAT 权限/有效期。",
        "status_ssl_verify_failed": "SSL 证书校验失败：{error}。可填写 CA 证书路径或临时关闭 SSL 校验。",
        "status_network_failed": "网络请求失败：{reason}。请检查网络/代理/证书设置。",
        "status_fetch_failed": "读取标题失败：{error}",
        "status_save_failed_append": "{base}（本地保存失败：{error}）",
        "status_test_id_not_found": "测试失败：无法从 URL 中识别 Ticket ID。",
        "status_test_success": "连接测试成功：可访问 Azure DevOps API。",
        "status_test_http_failed": "连接测试失败：HTTP {code}（通常是 PAT 权限/有效期问题）。",
        "status_test_ssl_failed": "连接测试失败：SSL 证书校验失败：{error}",
        "status_test_network_failed": "连接测试失败：网络错误：{reason}",
        "status_test_failed": "连接测试失败：{error}",
        "status_saved_with_pat": "已保存 URL、PAT 和设置。",
        "status_saved_without_pat": "已保存 URL 和设置，并清除本地 PAT。",
        "status_save_failed": "保存设置失败：{error}",
        "status_cleared": "已清除已保存登录信息。",
        "status_clear_failed": "清除失败：{error}",
        "status_language_changed": "语言已切换。",
        "error_parse_org_or_id": "无法从 URL 解析组织或 Ticket ID。",
        "error_pat_required": "未填写 PAT，无法自动读取标题。",
        "error_ca_not_found": "CA 证书文件不存在：{path}",
        "label_branch_short": "Branch 名称",
        "label_commit_short": "Commit Message",
        "label_push_short": "Push 命令",
    },
    "en": {
        "app_title": "Azure Ticket -> Git Message Generator",
        "headline": "Azure DevOps Ticket -> Git Assistant",
        "subtitle": "Paste a URL to auto-extract ticket ID and title (PAT recommended for title fetch).",
        "url_label": "Azure DevOps Ticket URL",
        "url_hint": "Paste URL, e.g. https://dev.azure.com/{org}/{project}/_workitems/edit/1234",
        "pat_label": "PAT (optional, required for title fetch)",
        "ca_label": "CA certificate path (optional, corporate VPN)",
        "ca_hint": "e.g. /Users/you/certs/company-root.pem",
        "remember_login": "Remember login info (store PAT)",
        "insecure_ssl": "Disable SSL verification (default on, insecure)",
        "debug_http": "Print HTTP debug logs in terminal",
        "language_label": "Language",
        "ticket_id": "Ticket ID",
        "ticket_title": "Ticket Title",
        "branch_label": "Git Branch Name",
        "commit_label": "Commit Message",
        "push_label": "Push Command",
        "advanced_title": "Advanced (PAT / Cert / Debug)",
        "manual_title": "Manual Input (Ticket ID / Title)",
        "pick_cert": "Select certificate file",
        "test_connection": "Test connection",
        "clear_saved": "Clear saved login info",
        "fetch_from_url": "Read from URL",
        "generated_result": "Generated Output",
        "copy": "Copy",
        "status_copied": "Copied: {label}",
        "status_empty_not_copied": "{label} is empty, not copied.",
        "status_enter_url": "Please enter a Ticket URL first.",
        "status_id_not_found": "Ticket ID not found in URL. Please input it manually.",
        "status_id_extracted": "Extracted Ticket ID from URL: {ticket_id}",
        "status_title_loaded": "Ticket title fetched successfully.",
        "status_title_empty": "Request succeeded but title is empty. Please fill it manually.",
        "status_http_failed_with_detail": "Failed to fetch title (HTTP {code}). Check PAT scope/expiry. Details: {detail}",
        "status_http_failed": "Failed to fetch title (HTTP {code}). Check PAT scope/expiry.",
        "status_ssl_verify_failed": "SSL certificate verification failed: {error}. Provide CA path or disable SSL verification temporarily.",
        "status_network_failed": "Network request failed: {reason}. Check network/proxy/certificate settings.",
        "status_fetch_failed": "Failed to fetch title: {error}",
        "status_save_failed_append": "{base} (local save failed: {error})",
        "status_test_id_not_found": "Test failed: cannot parse Ticket ID from URL.",
        "status_test_success": "Connection test passed: Azure DevOps API reachable.",
        "status_test_http_failed": "Connection test failed: HTTP {code} (usually PAT scope/expiry issue).",
        "status_test_ssl_failed": "Connection test failed: SSL verification failed: {error}",
        "status_test_network_failed": "Connection test failed: network error: {reason}",
        "status_test_failed": "Connection test failed: {error}",
        "status_saved_with_pat": "Saved URL, PAT and settings.",
        "status_saved_without_pat": "Saved URL and settings, local PAT cleared.",
        "status_save_failed": "Failed to save settings: {error}",
        "status_cleared": "Saved login info cleared.",
        "status_clear_failed": "Failed to clear settings: {error}",
        "status_language_changed": "Language switched.",
        "error_parse_org_or_id": "Cannot parse organization or ticket ID from URL.",
        "error_pat_required": "PAT is required to fetch title automatically.",
        "error_ca_not_found": "CA certificate file does not exist: {path}",
        "label_branch_short": "Branch name",
        "label_commit_short": "Commit message",
        "label_push_short": "Push command",
    },
    "de": {
        "app_title": "Azure Ticket -> Git Nachrichten-Generator",
        "headline": "Azure DevOps Ticket -> Git Assistent",
        "subtitle": "URL einfügen, Ticket-ID und Titel automatisch lesen (PAT für Titel empfohlen).",
        "url_label": "Azure DevOps Ticket-URL",
        "url_hint": "URL einfügen, z. B. https://dev.azure.com/{org}/{project}/_workitems/edit/1234",
        "pat_label": "PAT (optional, für Titelabruf erforderlich)",
        "ca_label": "CA-Zertifikatspfad (optional, Firmen-VPN)",
        "ca_hint": "z. B. /Users/you/certs/company-root.pem",
        "remember_login": "Anmeldedaten merken (PAT speichern)",
        "insecure_ssl": "SSL-Prüfung deaktivieren (standardmäßig an, unsicher)",
        "debug_http": "HTTP-Debug-Ausgaben im Terminal",
        "language_label": "Sprache",
        "ticket_id": "Ticket-ID",
        "ticket_title": "Ticket-Titel",
        "branch_label": "Git-Branch-Name",
        "commit_label": "Commit-Nachricht",
        "push_label": "Push-Befehl",
        "advanced_title": "Erweitert (PAT / Zertifikat / Debug)",
        "manual_title": "Manuelle Eingabe (Ticket-ID / Titel)",
        "pick_cert": "Zertifikatsdatei wählen",
        "test_connection": "Verbindung testen",
        "clear_saved": "Gespeicherte Anmeldung löschen",
        "fetch_from_url": "Aus URL lesen",
        "generated_result": "Generierte Ausgabe",
        "copy": "Kopieren",
        "status_copied": "Kopiert: {label}",
        "status_empty_not_copied": "{label} ist leer, nicht kopiert.",
        "status_enter_url": "Bitte zuerst eine Ticket-URL eingeben.",
        "status_id_not_found": "Ticket-ID in URL nicht gefunden. Bitte manuell eingeben.",
        "status_id_extracted": "Ticket-ID aus URL erkannt: {ticket_id}",
        "status_title_loaded": "Ticket-Titel erfolgreich gelesen.",
        "status_title_empty": "Abruf erfolgreich, aber Titel ist leer. Bitte manuell ausfüllen.",
        "status_http_failed_with_detail": "Titelabruf fehlgeschlagen (HTTP {code}). PAT-Rechte/Ablauf prüfen. Details: {detail}",
        "status_http_failed": "Titelabruf fehlgeschlagen (HTTP {code}). PAT-Rechte/Ablauf prüfen.",
        "status_ssl_verify_failed": "SSL-Zertifikatsprüfung fehlgeschlagen: {error}. CA-Pfad angeben oder SSL-Prüfung vorübergehend deaktivieren.",
        "status_network_failed": "Netzwerkfehler: {reason}. Netzwerk/Proxy/Zertifikat prüfen.",
        "status_fetch_failed": "Titelabruf fehlgeschlagen: {error}",
        "status_save_failed_append": "{base} (lokales Speichern fehlgeschlagen: {error})",
        "status_test_id_not_found": "Test fehlgeschlagen: Ticket-ID konnte aus URL nicht gelesen werden.",
        "status_test_success": "Verbindungstest erfolgreich: Azure DevOps API erreichbar.",
        "status_test_http_failed": "Verbindungstest fehlgeschlagen: HTTP {code} (meist PAT-Rechte/Ablauf).",
        "status_test_ssl_failed": "Verbindungstest fehlgeschlagen: SSL-Prüfung fehlgeschlagen: {error}",
        "status_test_network_failed": "Verbindungstest fehlgeschlagen: Netzwerkfehler: {reason}",
        "status_test_failed": "Verbindungstest fehlgeschlagen: {error}",
        "status_saved_with_pat": "URL, PAT und Einstellungen gespeichert.",
        "status_saved_without_pat": "URL und Einstellungen gespeichert, lokales PAT gelöscht.",
        "status_save_failed": "Speichern fehlgeschlagen: {error}",
        "status_cleared": "Gespeicherte Anmeldedaten gelöscht.",
        "status_clear_failed": "Löschen fehlgeschlagen: {error}",
        "status_language_changed": "Sprache umgestellt.",
        "error_parse_org_or_id": "Organisation oder Ticket-ID konnte aus URL nicht gelesen werden.",
        "error_pat_required": "PAT ist erforderlich, um den Titel automatisch zu laden.",
        "error_ca_not_found": "CA-Zertifikatsdatei nicht gefunden: {path}",
        "label_branch_short": "Branch-Name",
        "label_commit_short": "Commit-Nachricht",
        "label_push_short": "Push-Befehl",
    },
}


def detect_system_language() -> str:
    candidates = [
        os.environ.get("LC_ALL"),
        os.environ.get("LC_MESSAGES"),
        os.environ.get("LANG"),
        locale.getlocale()[0],
    ]
    for value in candidates:
        if not value:
            continue
        lang = value.lower()
        if lang in ("c", "c.utf-8", "posix"):
            continue
        if lang.startswith("zh"):
            return "zh"
        if lang.startswith("de"):
            return "de"
        if lang.startswith("en"):
            return "en"
    return "en"


def normalize_language(value: str) -> str:
    if value in I18N:
        return value
    return detect_system_language()


def load_saved_config() -> dict[str, str]:
    if not CONFIG_PATH.exists():
        return {}
    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {
        "ticket_url": str(raw.get("ticket_url", "")),
        "pat": str(raw.get("pat", "")),
        "remember_login": str(raw.get("remember_login", "false")),
        "ca_bundle": str(raw.get("ca_bundle", "")),
        "insecure_ssl": str(raw.get("insecure_ssl", "true")),
        "debug_http": str(raw.get("debug_http", "false")),
        "language": str(raw.get("language", "")),
    }


def save_config(
    ticket_url: str,
    pat: str,
    remember_login: bool,
    ca_bundle: str,
    insecure_ssl: bool,
    debug_http: bool,
    language: str,
) -> None:
    payload = {
        "ticket_url": ticket_url,
        "pat": pat if remember_login else "",
        "remember_login": "true" if remember_login else "false",
        "ca_bundle": ca_bundle,
        "insecure_ssl": "true" if insecure_ssl else "false",
        "debug_http": "true" if debug_http else "false",
        "language": language,
    }
    CONFIG_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def clear_saved_config() -> None:
    if CONFIG_PATH.exists():
        CONFIG_PATH.unlink()


def extract_ticket_id(url: str) -> str:
    patterns = [
        r"/_workitems/edit/(\d+)",
        r"/workitems/(?:edit|details)/(\d+)",
        r"[?&]id=(\d+)",
        r"/(\d+)(?:[/?#]|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return ""


def extract_org(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    parts = [urllib.parse.unquote(p) for p in parsed.path.split("/") if p]
    if parsed.netloc.endswith("dev.azure.com") and parts:
        return parts[0]
    if parsed.netloc.endswith("visualstudio.com"):
        return parsed.netloc.split(".")[0]
    return ""


def build_ssl_context(ca_bundle: str, insecure_ssl: bool) -> ssl.SSLContext:
    if insecure_ssl:
        return ssl._create_unverified_context()

    context = ssl.create_default_context()
    if ca_bundle:
        ca_path = Path(ca_bundle).expanduser()
        if not ca_path.exists():
            raise ValueError(f"ERR_CA_NOT_FOUND::{ca_path}")
        context.load_verify_locations(cafile=str(ca_path))
    return context


def debug_http_log(enabled: bool, message: str) -> None:
    if enabled:
        print(f"[HTTP DEBUG] {message}")


def request_work_item(
    api_url: str, token: str, ssl_context: ssl.SSLContext, debug_http: bool
) -> dict:
    req = urllib.request.Request(api_url)
    req.add_header("Accept", "application/json")
    req.add_header("Authorization", f"Basic {token}")
    debug_http_log(debug_http, f"GET {api_url}")
    debug_http_log(debug_http, f"Authorization: Basic <masked, len={len(token)}>")

    try:
        with urllib.request.urlopen(req, timeout=15, context=ssl_context) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            debug_http_log(debug_http, f"Response status: {resp.status}")
            debug_http_log(debug_http, f"Response body (first 400): {body[:400]}")
            return json.loads(body)
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        debug_http_log(debug_http, f"HTTPError {e.code}: {error_body[:400]}")
        raise
    except urllib.error.URLError as e:
        debug_http_log(debug_http, f"URLError: {e.reason}")
        raise
    except ssl.SSLError as e:
        debug_http_log(debug_http, f"SSLError: {e}")
        raise


def fetch_ticket_title(
    url: str,
    ticket_id: str,
    pat: str,
    ca_bundle: str,
    insecure_ssl: bool,
    debug_http: bool,
) -> str:
    org = extract_org(url)
    if not org or not ticket_id:
        raise ValueError("ERR_PARSE_ORG_OR_ID")
    if not pat:
        raise ValueError("ERR_PAT_REQUIRED")

    ssl_context = build_ssl_context(ca_bundle, insecure_ssl)
    token = base64.b64encode(f":{pat}".encode("utf-8")).decode("utf-8")
    api_candidates = [
        f"https://dev.azure.com/{org}/_apis/wit/workitems/{ticket_id}?api-version=7.1&$expand=fields",
        f"https://{org}.visualstudio.com/_apis/wit/workitems/{ticket_id}?api-version=7.1&$expand=fields",
    ]
    last_err: Exception | None = None

    for api_url in api_candidates:
        try:
            data = request_work_item(api_url, token, ssl_context, debug_http)
            return data.get("fields", {}).get("System.Title", "")
        except Exception as e:
            last_err = e
            continue

    if last_err:
        raise last_err
    return ""


def sanitize_title_for_branch(title: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff\s_-]", "", title).strip()
    cleaned = re.sub(r"\s+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned)
    return cleaned.strip("_")


def build_branch_name(ticket_id: str, title: str) -> str:
    base = f"fix_{ticket_id}" if ticket_id else "fix"
    safe_title = sanitize_title_for_branch(title)
    return f"{base}_{safe_title}" if safe_title else base


def build_commit_message(ticket_id: str, title: str) -> str:
    if ticket_id and title:
        return f"fix:{ticket_id} {title}"
    if ticket_id:
        return f"fix:{ticket_id}"
    return "fix:"


def build_push_command(branch_name: str) -> str:
    if not branch_name:
        return "git push --set-upstream origin <branch_name>"
    return f"git push --set-upstream origin {branch_name}"


def main(page: ft.Page) -> None:
    saved = load_saved_config()
    current_lang = normalize_language(saved.get("language", ""))

    def tr(key: str, **kwargs) -> str:
        text = I18N[current_lang].get(key, I18N["en"].get(key, key))
        if not kwargs:
            return text
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text

    page.window.width = 980
    page.window.height = 620
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    ticket_url = ft.TextField(expand=True)
    ticket_url.always_call_on_tap = True
    pat_input = ft.TextField(password=True, can_reveal_password=True, expand=True)
    ca_bundle_input = ft.TextField(expand=True)
    remember_login = ft.Checkbox(value=False)
    insecure_ssl = ft.Checkbox(value=True)
    debug_http = ft.Checkbox(value=False)
    ticket_id = ft.TextField(width=220)
    ticket_title = ft.TextField(expand=True)

    branch_name = ft.TextField(read_only=True, expand=True)
    commit_message = ft.TextField(read_only=True, expand=True)
    push_command = ft.TextField(read_only=True, expand=True)

    title_text = ft.Text(size=24, weight=ft.FontWeight.BOLD)
    subtitle_text = ft.Text()
    advanced_title_text = ft.Text(weight=ft.FontWeight.W_600)
    manual_title_text = ft.Text(weight=ft.FontWeight.W_600)
    result_title_text = ft.Text(weight=ft.FontWeight.W_600, color=ft.Colors.GREEN_900)
    language_label_text = ft.Text(size=13, color=ft.Colors.BLUE_GREY_700)
    language_dropdown = ft.Dropdown(
        value=current_lang,
        width=140,
        options=[
            ft.dropdown.Option("zh", "中文"),
            ft.dropdown.Option("en", "English"),
            ft.dropdown.Option("de", "Deutsch"),
        ],
    )
    status = ft.Text(value="", color=ft.Colors.BLUE_GREY)

    fetch_btn = ft.Button(tr("fetch_from_url"), on_click=lambda e: fetch_from_url(e))
    test_btn = ft.OutlinedButton(tr("test_connection"), on_click=lambda e: test_connection(e))
    clear_btn = ft.TextButton(tr("clear_saved"), on_click=lambda e: clear_login(e))
    copy_branch_btn = ft.OutlinedButton(
        tr("copy"),
        on_click=lambda _: copy_value(branch_name.value, tr("label_branch_short")),
    )
    copy_commit_btn = ft.OutlinedButton(
        tr("copy"),
        on_click=lambda _: copy_value(commit_message.value, tr("label_commit_short")),
    )
    copy_push_btn = ft.OutlinedButton(
        tr("copy"),
        on_click=lambda _: copy_value(push_command.value, tr("label_push_short")),
    )
    pick_cert_btn = ft.IconButton(icon=ft.Icons.MORE_HORIZ)
    saved_lang = normalize_language(saved.get("language", ""))
    ticket_url.value = saved.get("ticket_url", "")
    pat_input.value = saved.get("pat", "")
    ca_bundle_input.value = saved.get("ca_bundle", "")
    remember_login.value = saved.get("remember_login", "false") == "true"
    insecure_ssl.value = saved.get("insecure_ssl", "true") == "true"
    debug_http.value = saved.get("debug_http", "false") == "true"
    file_picker = ft.FilePicker()
    clipboard = ft.Clipboard()
    page.services.append(file_picker)
    page.services.append(clipboard)
    last_url_click_ts = 0.0

    def apply_language() -> None:
        page.title = tr("app_title")
        title_text.value = tr("headline")
        subtitle_text.value = tr("subtitle")

        ticket_url.label = tr("url_label")
        ticket_url.hint_text = tr("url_hint")
        pat_input.label = tr("pat_label")
        ca_bundle_input.label = tr("ca_label")
        ca_bundle_input.hint_text = tr("ca_hint")
        remember_login.label = tr("remember_login")
        insecure_ssl.label = tr("insecure_ssl")
        debug_http.label = tr("debug_http")
        language_label_text.value = tr("language_label")
        language_dropdown.value = current_lang

        ticket_id.label = tr("ticket_id")
        ticket_title.label = tr("ticket_title")
        branch_name.label = tr("branch_label")
        commit_message.label = tr("commit_label")
        push_command.label = tr("push_label")

        advanced_title_text.value = tr("advanced_title")
        manual_title_text.value = tr("manual_title")
        result_title_text.value = tr("generated_result")

        pick_cert_btn.tooltip = tr("pick_cert")
        fetch_btn.content = tr("fetch_from_url")
        test_btn.content = tr("test_connection")
        clear_btn.content = tr("clear_saved")
        copy_branch_btn.content = tr("copy")
        copy_commit_btn.content = tr("copy")
        copy_push_btn.content = tr("copy")

    async def copy_to_clipboard(value: str, label: str) -> None:
        await clipboard.set(value)
        status.value = tr("status_copied", label=label)
        page.update()

    def copy_value(value: str, label: str) -> None:
        if not value:
            status.value = tr("status_empty_not_copied", label=label)
            page.update()
            return
        page.run_task(copy_to_clipboard, value, label)

    def refresh_generated(_: ft.ControlEvent | None = None) -> None:
        branch = build_branch_name(ticket_id.value.strip(), ticket_title.value.strip())
        message = build_commit_message(ticket_id.value.strip(), ticket_title.value.strip())
        push = build_push_command(branch)

        branch_name.value = branch
        commit_message.value = message
        push_command.value = push
        page.update()

    def map_value_error(error_message: str) -> str:
        if error_message == "ERR_PARSE_ORG_OR_ID":
            return tr("error_parse_org_or_id")
        if error_message == "ERR_PAT_REQUIRED":
            return tr("error_pat_required")
        if error_message.startswith("ERR_CA_NOT_FOUND::"):
            return tr("error_ca_not_found", path=error_message.split("::", 1)[1])
        return error_message

    def fetch_from_url(_: ft.ControlEvent) -> None:
        url = ticket_url.value.strip()
        if not url:
            status.value = tr("status_enter_url")
            page.update()
            return

        detected_id = extract_ticket_id(url)
        if not detected_id:
            status.value = tr("status_id_not_found")
            page.update()
            return

        ticket_id.value = detected_id
        status.value = tr("status_id_extracted", ticket_id=detected_id)

        try:
            title = fetch_ticket_title(
                url,
                detected_id,
                pat_input.value.strip(),
                ca_bundle_input.value.strip(),
                bool(insecure_ssl.value),
                bool(debug_http.value),
            )
            if title:
                ticket_title.value = title
                status.value = tr("status_title_loaded")
            else:
                status.value = tr("status_title_empty")
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", errors="ignore").strip()
                detail = re.sub(r"\s+", " ", detail)[:180]
            except Exception:
                detail = ""
            if detail:
                status.value = tr("status_http_failed_with_detail", code=e.code, detail=detail)
            else:
                status.value = tr("status_http_failed", code=e.code)
        except ssl.SSLCertVerificationError as e:
            status.value = tr("status_ssl_verify_failed", error=e)
        except urllib.error.URLError as e:
            status.value = tr("status_network_failed", reason=e.reason)
        except ValueError as e:
            status.value = map_value_error(str(e))
        except Exception as e:
            status.value = tr("status_fetch_failed", error=e)

        try:
            save_config(
                url,
                pat_input.value.strip(),
                bool(remember_login.value),
                ca_bundle_input.value.strip(),
                bool(insecure_ssl.value),
                bool(debug_http.value),
                current_lang,
            )
        except OSError as e:
            status.value = tr("status_save_failed_append", base=status.value, error=e)

        refresh_generated()

    def test_connection(_: ft.ControlEvent) -> None:
        url = ticket_url.value.strip()
        if not url:
            status.value = tr("status_enter_url")
            page.update()
            return

        detected_id = extract_ticket_id(url)
        if not detected_id:
            status.value = tr("status_test_id_not_found")
            page.update()
            return

        try:
            _ = fetch_ticket_title(
                url,
                detected_id,
                pat_input.value.strip(),
                ca_bundle_input.value.strip(),
                bool(insecure_ssl.value),
                bool(debug_http.value),
            )
            status.value = tr("status_test_success")
        except urllib.error.HTTPError as e:
            status.value = tr("status_test_http_failed", code=e.code)
        except ssl.SSLCertVerificationError as e:
            status.value = tr("status_test_ssl_failed", error=e)
        except urllib.error.URLError as e:
            status.value = tr("status_test_network_failed", reason=e.reason)
        except ValueError as e:
            status.value = tr("status_test_failed", error=map_value_error(str(e)))
        except Exception as e:
            status.value = tr("status_test_failed", error=e)
        page.update()

    def persist_settings(_: ft.ControlEvent | None = None) -> None:
        try:
            save_config(
                ticket_url.value.strip(),
                pat_input.value.strip(),
                bool(remember_login.value),
                ca_bundle_input.value.strip(),
                bool(insecure_ssl.value),
                bool(debug_http.value),
                current_lang,
            )
            if remember_login.value:
                status.value = tr("status_saved_with_pat")
            else:
                status.value = tr("status_saved_without_pat")
        except OSError as e:
            status.value = tr("status_save_failed", error=e)
        page.update()

    def clear_login(_: ft.ControlEvent) -> None:
        nonlocal current_lang
        try:
            clear_saved_config()
            pat_input.value = ""
            remember_login.value = False
            ca_bundle_input.value = ""
            insecure_ssl.value = True
            debug_http.value = False
            status.value = tr("status_cleared")
        except OSError as e:
            status.value = tr("status_clear_failed", error=e)
        page.update()

    async def pick_ca_file(_: ft.ControlEvent) -> None:
        selected_files = await file_picker.pick_files(
            dialog_title=tr("pick_cert"),
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["pem", "crt", "cer"],
            allow_multiple=False,
        )
        if selected_files and selected_files[0].path:
            ca_bundle_input.value = selected_files[0].path
            persist_settings()
            page.update()

    def on_language_change(e: ft.ControlEvent) -> None:
        nonlocal current_lang
        current_lang = normalize_language(str(e.control.value or ""))
        apply_language()
        status.value = tr("status_language_changed")
        persist_settings()

    def on_ticket_url_click(_: ft.ControlEvent) -> None:
        nonlocal last_url_click_ts
        now = time.monotonic()
        if now - last_url_click_ts <= 0.35:
            value = ticket_url.value or ""
            ticket_url.selection = ft.TextSelection(0, len(value))
            page.update()
        last_url_click_ts = now

    pick_cert_btn.on_click = pick_ca_file
    fetch_btn.on_click = fetch_from_url
    test_btn.on_click = test_connection
    clear_btn.on_click = clear_login
    ticket_url.on_blur = persist_settings
    ticket_url.on_click = on_ticket_url_click
    pat_input.on_blur = persist_settings
    ca_bundle_input.on_blur = persist_settings
    remember_login.on_change = persist_settings
    insecure_ssl.on_change = persist_settings
    debug_http.on_change = persist_settings
    language_dropdown.on_select = on_language_change
    ticket_id.on_change = refresh_generated
    ticket_title.on_change = refresh_generated

    advanced_tile = ft.ExpansionTile(
        title=ft.Row(
            [
                ft.Icon(ft.Icons.TUNE, color=ft.Colors.BLUE_GREY_700),
                advanced_title_text,
            ]
        ),
        controls=[
            ft.Container(
                padding=ft.Padding.only(left=12, right=12, top=8, bottom=12),
                content=ft.Column(
                    spacing=12,
                    controls=[
                        pat_input,
                        ft.Row([ca_bundle_input, pick_cert_btn]),
                        ft.Row([remember_login, insecure_ssl, debug_http], wrap=True),
                        ft.Row(
                            [
                                test_btn,
                                clear_btn,
                                ft.Container(expand=True),
                                ft.Container(width=24),
                                language_label_text,
                                language_dropdown,
                            ],
                            alignment=ft.MainAxisAlignment.START,
                        ),
                    ],
                ),
            )
        ],
    )

    manual_tile = ft.ExpansionTile(
        title=ft.Row(
            [
                ft.Icon(ft.Icons.EDIT_NOTE, color=ft.Colors.BROWN_500),
                manual_title_text,
            ]
        ),
        controls=[
            ft.Container(
                padding=ft.Padding.only(left=12, right=12, top=8, bottom=12),
                content=ft.Row([ticket_id, ticket_title], spacing=12),
            )
        ],
    )

    page.add(
        title_text,
        subtitle_text,
        ft.Container(
            bgcolor=ft.Colors.BLUE_GREY_50,
            border=ft.Border.all(1, ft.Colors.BLUE_GREY_100),
            border_radius=12,
            padding=ft.Padding.only(left=8, right=8, top=4, bottom=4),
            content=advanced_tile,
        ),
        ft.Container(
            bgcolor=ft.Colors.AMBER_50,
            border=ft.Border.all(1, ft.Colors.AMBER_100),
            border_radius=12,
            padding=ft.Padding.only(left=8, right=8, top=4, bottom=4),
            content=manual_tile,
        ),
        ft.Container(
            bgcolor=ft.Colors.WHITE,
            border=ft.Border.all(1, ft.Colors.BLUE_GREY_100),
            border_radius=12,
            padding=12,
            content=ft.Row([ticket_url, fetch_btn], alignment=ft.MainAxisAlignment.START),
        ),
        ft.Container(
            bgcolor=ft.Colors.GREEN_50,
            border=ft.Border.all(1, ft.Colors.GREEN_100),
            border_radius=12,
            padding=12,
            content=ft.Column(
                spacing=12,
                controls=[
                    result_title_text,
                    ft.Row([branch_name, copy_branch_btn]),
                    ft.Row([commit_message, copy_commit_btn]),
                    ft.Row([push_command, copy_push_btn]),
                ],
            ),
        ),
        status,
    )

    apply_language()
    refresh_generated()


if __name__ == "__main__":
    ft.run(main)
