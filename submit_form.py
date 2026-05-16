import requests
import json
import time
import sys
from datetime import datetime
from pathlib import Path

FORM_URL       = "https://docs.google.com/forms/d/e/1FAIpQLSfWY7MzhH3u6RPrJa7ibL_QAmC6DWhGPAlgqL03sTRyPg_-ng/formResponse"
FORM_CHECK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfWY7MzhH3u6RPrJa7ibL_QAmC6DWhGPAlgqL03sTRyPg_-ng/viewform"

ENTRY_IDS = {
    "email":            "entry.1143254035",
    "form_type":        "entry.126870188",
    "new_category":     "entry.1900444775",
    "series_name":      "entry.1123764613",
    "character_name":   "entry.1203660154",
    "resale_category":  "entry.908571140",
    "product_number":   "entry.180543514",
    "product_name":     "entry.1887079331",
    "comment":          "entry.1879863703",
}

CATEGORY_MAP = {
    "黏土人": "黏土人", "黏土娃": "黏土娃", "figma": "figma",
    "比例模型": "比例模型", "POP UP PARADE": "POP UP PARADE",
    "組裝模型": "組裝模型", "Mecha Smile": "Mecha Smile",
    "玩偶": "玩偶", "其他": "其他",
}

DEBUG = "--debug" in sys.argv


def load_emails():
    """從 emails.json 讀取帳號清單"""
    try:
        with open("emails.json", "r", encoding="utf-8") as f:
            emails = json.load(f)
        if not emails:
            print("❌ emails.json 是空的，請填入至少一個帳號")
            sys.exit(1)
        return emails
    except FileNotFoundError:
        print("❌ 找不到 emails.json")
        print("   請複製 emails.example.json 為 emails.json 並填入你的帳號")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ emails.json 格式錯誤：{e}")
        sys.exit(1)


def check_form_open():
    try:
        resp = requests.get(FORM_CHECK_URL, timeout=15)
        if "freebirdFormviewerViewDisabledMessage" in resp.text:
            return False
        if "mG61Hd" in resp.text:
            return True
        return None
    except requests.exceptions.RequestException as e:
        print(f"  ⚠️  無法確認表單狀態：{e}")
        return None


def submit_entry(entry, email, debug_dir=None):
    form_type = entry.get("type", "")
    category  = entry.get("category", "")
    comment   = entry.get("comment", "")

    payload = {
        ENTRY_IDS["email"]:     email,
        ENTRY_IDS["form_type"]: form_type,
    }

    if form_type == "新商品化期望":
        payload[ENTRY_IDS["new_category"]]   = CATEGORY_MAP.get(category, category)
        payload[ENTRY_IDS["series_name"]]    = entry.get("series_name", "")
        payload[ENTRY_IDS["character_name"]] = entry.get("character_name", "")
    elif form_type == "再販期望":
        payload[ENTRY_IDS["resale_category"]] = CATEGORY_MAP.get(category, category)
        payload[ENTRY_IDS["product_number"]]  = entry.get("product_number", "")
        payload[ENTRY_IDS["product_name"]]    = entry.get("product_name", "")
    else:
        print(f"  ⚠️  未知的 type「{form_type}」，跳過")
        return False

    payload[ENTRY_IDS["comment"]] = comment

    try:
        resp = requests.post(FORM_URL, data=payload, timeout=15, allow_redirects=True)

        if debug_dir:
            label = entry.get("product_name") or entry.get("character_name") or "entry"
            safe_label = label.replace("/", "_").replace(" ", "_")[:30]
            safe_email = email.split("@")[0]
            fname = debug_dir / f"{safe_email}_{safe_label}.html"
            fname.write_text(resp.text, encoding="utf-8")
            print(f"  📄 debug 回應已存至：{fname}")

        if resp.status_code in (200, 302):
            if "freebirdFormviewerViewDisabledMessage" in resp.text:
                print("  ⛔ 表單目前關閉，提交無效")
                return False
            return True
        else:
            print(f"  ❌ HTTP {resp.status_code}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"  ❌ 連線錯誤：{e}")
        return False


def main():
    config_file = "submissions.json"
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            config_file = arg

    print(f"📋 讀取設定檔：{config_file}")
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            entries = json.load(f)
    except FileNotFoundError:
        print(f"❌ 找不到 {config_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ JSON 格式錯誤：{e}")
        sys.exit(1)

    emails = load_emails()

    debug_dir = None
    if DEBUG:
        debug_dir = Path(f"debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        debug_dir.mkdir(exist_ok=True)
        print(f"🐛 Debug 模式開啟，回應將存至：{debug_dir}/")

    print("🔍 確認表單狀態...")
    status = check_form_open()
    if status is False:
        print("⛔ 表單目前暫時關閉，今日跳過提交。")
        sys.exit(0)
    elif status is None:
        print("⚠️  無法確認表單狀態，繼續嘗試提交...")
    else:
        print("✅ 表單開放中！")

    total_entries = len(entries) * len(emails)
    print(f"\n🚀 開始提交  [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
    print(f"   帳號數：{len(emails)}  ×  條目數：{len(entries)}  =  共 {total_entries} 筆")
    print("=" * 50)

    total_success = 0

    for email in emails:
        print(f"\n📧 帳號：{email}")
        print("-" * 50)
        acc_success = 0

        for i, entry in enumerate(entries, 1):
            label = entry.get("product_name") or entry.get("character_name") or f"第{i}筆"
            print(f"  [{i}/{len(entries)}] {entry.get('type')} > {entry.get('category')} > {label}")
            ok = submit_entry(entry, email, debug_dir)
            if ok:
                print("    ✅ 提交成功")
                acc_success += 1
            time.sleep(2)

        print(f"  → 此帳號成功 {acc_success}/{len(entries)} 筆")
        total_success += acc_success
        time.sleep(3)

    print("\n" + "=" * 50)
    print(f"🎉 全部完成！總計成功 {total_success}/{total_entries} 筆")
    print(f"   ({len(emails)} 個帳號 × {len(entries)} 條目)")


if __name__ == "__main__":
    main()
