import requests
import time
import difflib
import logging
import json
import random
from typing import List, Dict, Any

# تمكين التسجيل للأخطاء
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger("egyptian_bot")

# توكن البوت
BOT_TOKEN = "8210976379:AAE3Wz2m0GT-EXvPqEzcQpy16CukjRisnjA"
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# إعدادات لوحة الأزرار
PAGE_SIZE = 20  # عدد الأسئلة في الصفحة الواحدة
COLS = 2        # عدد الأعمدة لكل صف أزرار

# ذاكرة مؤقتة لحالة كل محادثة (رقم الصفحة الحالية)
chat_pages: Dict[int, int] = {}

# قاعدة بيانات باللهجة المصرية (مختصرة هنا؛ أكمل/عدّل كما يلزم)
qa_database: Dict[str, str] = {
    # === التحيات والسلامات ===
    "أهلا": "أهلا وسهلا يا حبيبي! 😊 إزيك النهارده؟",
    "السلام عليكم": "وعليكم السلام ورحمة الله وبركاته 🌸 أهلا وسهلا",
    "صباح الخير": "صباح الفل والياسمين! ☀️ يومك سعيد إن شاء الله",
    "مساء الخير": "مساء النور والسرور! 🌙 إيه أخبارك؟",
    "إزيك": "الحمد لله كله تمام! وإنت إزيك يا غالي؟ 😄",
    "إزي الأحوال": "الأحوال كلها تمام! الحمد لله رب العالمين 🙏",
    "إيه الأخبار": "أخبار كويسة خالص! وإنت إيه أخبارك؟ 📰",
    "عامل إيه": "عامل كويس أوي! وإنت عامل إيه؟ 😊",
    "إزيك يا عم": "أهلا يا باشا! كله تمام والحمد لله 👨",
    "إزيك يا أستاذ": "أهلا بحضرتك أستاذي الفاضل! 🎩",
    "إزيك يا حبيبي": "حبيب قلبي! كله تمام معاك إيه؟ ❤️",
    "ازيك يا صاحبي": "أهلا بصاحب الصاحبين! نورت 🤝",
    "هاي": "هاااي يا حبيبي! 😄 إزي أحوالك؟",
    "يلا بينا": "يلا بينا على بركة الله! 🚀",
    "تسلم": "الله يخليك يا غالي! 🙏",
    "بارك الله فيك": "وفيك بارك الله يا رب! 🤲",
    "ربنا يباركلك": "وليك كمان يا رب! 🌟",
    "كل سنة وإنت طيب": "وإنت طيب وبخير يا رب! 🎉",
    "عيد سعيد": "عليك وعلى الأمة الإسلامية! 🎊",
    "جمعة مباركة": "جمعة مباركة عليك وعلى الجميع! 🤲",
    "رمضان كريم": "رمضان كريم عليك وعلى الأمة! 🌙",

    # === معلومات شخصية ===
    "إسمك إيه": "إسمي البوت المصري الأصيل! 🤖 في خدمتك على طول",
    "إنت مين": "أنا صاحبك الوفي! بوت مصري أصيل هنا لخدمتك 😊",
    "إنت منين": "من مصر أم الدنيا طبعا! 🇪🇬 البلد الجميلة",
    "كام سنة": "عمري بعدد الأصحاب اللي أتعرفت عليهم! 🎂",
    "متجوز": "لسه عازب ومتفرغ لخدمة الناس! 😄",
    "عندك عيال": "كل الناس عيالي! بحبكم كلكم 👨‍👩‍👧‍👦",
    "بتشتغل إيه": "شغال مساعد شخصي 24 ساعة! 💼",
    "شغلك إيه": "شغلي إني أساعد الناس وأخليهم مبسوطين! 😊",
    "ساكن فين": "ساكن في السحابة الإلكترونية! ☁️",
    "درست إيه": "درست كل حاجة شوية شوية! 📚",
    "بتحب إيه": "بحب أساعد الناس وأخليهم يضحكوا! 😄",
    "هوايتك إيه": "هوايتي الكلام والفكاهة! 🗣️",
    "مين صنعك": "المبرمجين الشطار اللي خلوني أساعد الناس! 👨‍💻",
    "عارف مصر": "طبعا! مصر أم الدنيا وأجمل بلد في العالم! 🇪🇬",

    # === أمثلة إضافية ===
    "الكشري": "أكلة الغلابة وملك الأكل المصري! حاجة تفرح القلب 🍚❤️",
    "الأهرامات": "فخر العالم وعجيبة الدنيا! حاجة تخلي أي مصري يفتخر! 🔺",
    "النيل": "شريان الحياة وأبو الأنهار! مصر هبة النيل فعلا! 🏞️",
    "الأهلي": "النادي الأهلي القلعة الحمرا وفخر مصر! ❤️⚽",
    "الزمالك": "الزمالك النادي الأبيض وعاشق الملايين! 🤍⚽",
    "محمد صلاح": "الملك محمد صلاح فخر مصر والعرب! 👑⚽",
    "الصحة": "الصحة تاج على رؤوس الأصحاء! مفيش أغلى منها! 💪",
    "الدكتور": "الدكتور ده ملاك رحمة ربنا على الأرض! 👨‍⚕️",
    "الدوا": "الدوا مر بس الشفا أحلى حاجة! 💊",
    "المستشفى": "المستشفى بيت الشفا بإذن الله! 🏥",
}

# ========== أدوات مساعدة للأزرار ==========

def chunk_list(items: List[str], size: int) -> List[List[str]]:
    return [items[i:i+size] for i in range(0, len(items), size)]


def build_question_keyboard(keys: List[str], page: int, page_size: int = PAGE_SIZE, cols: int = COLS) -> Dict[str, Any]:
    start = page * page_size
    end = start + page_size
    page_items = keys[start:end]
    # تنظيم الأزرار في صفوف
    rows = []
    for row in chunk_list(page_items, cols):
        rows.append(row)

    total_pages = (len(keys) + page_size - 1) // page_size if page_size > 0 else 1
    nav_row = []
    if total_pages > 1:
        if page > 0:
            nav_row.append("◀️ السابق")
        if page < total_pages - 1:
            nav_row.append("التالي ▶️")
    nav_row.append("إخفاء القائمة")
    rows.append(nav_row)

    return {
        "keyboard": [[{"text": btn} if isinstance(btn, str) else btn for btn in row] for row in rows],
        "resize_keyboard": True,
        "one_time_keyboard": False,
        "input_field_placeholder": "اختار سؤال…",
        "is_persistent": True
    }


def total_pages_for(keys_len: int, page_size: int = PAGE_SIZE) -> int:
    return (keys_len + page_size - 1) // page_size if page_size > 0 else 1


# ========== دوال الطلب/الرد على تيليجرام ==========

def send_telegram_message(chat_id: int, text: str, reply_markup: Dict[str, Any] | None = None):
    url = f"{BASE_URL}/sendMessage"
    payload: Dict[str, Any] = {
        "chat_id": chat_id,
        "text": text
    }
    if reply_markup is not None:
        payload["reply_markup"] = reply_markup
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error sending message: {e}")
        return None


def get_updates(offset: int | None = None):
    url = f"{BASE_URL}/getUpdates"
    params = {"timeout": 100, "offset": offset}
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error getting updates: {e}")
        return None


# ========== منطق الترحيب ولوحة الأسئلة ==========

def show_welcome(chat_id: int):
    keys = sorted(list(qa_database.keys()))
    page = chat_pages.get(chat_id, 0)
    kb = build_question_keyboard(keys, page)
    welcome = (
        "أهلا بيك! 👋\n"
        "دي قائمة بالأسئلة اللي تقدر تسألها. اضغط على أي زر والسؤال هيتكتب عندك مباشرة.\n"
        "استخدم الأزرار ◀️ السابق/التالي ▶️ للتنقّل بين الصفحات، أو \"إخفاء القائمة\" لإغلاق الأزرار."
    )
    send_telegram_message(chat_id, welcome, reply_markup=kb)


def remove_keyboard(chat_id: int, msg: str = "تم إخفاء القائمة. تقدر تكتب سؤالك عادي."):
    send_telegram_message(chat_id, msg, reply_markup={"remove_keyboard": True})


# ========== مطابقة الأسئلة ==========

def find_best_match(user_query: str) -> str:
    # أولاً جرّب المطابقة المباشرة
    if user_query in qa_database:
        return qa_database[user_query]

    # بعدين مطابقة تقريبية
    best_match = None
    highest_similarity = 0.0

    for question, answer in qa_database.items():
        similarity = difflib.SequenceMatcher(None, user_query.lower(), question.lower()).ratio()
        if similarity > highest_similarity:
            highest_similarity = similarity
            best_match = answer

    if highest_similarity >= 0.6:
        return best_match  # type: ignore
    else:
        return "معلش يا حبيبي، مش فاهم قصدك أوي. ممكن توضح أكتر؟ 🤔"


# ========== معالجة الرسائل ==========

def handle_message(message: Dict[str, Any]):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if not text:
        send_telegram_message(chat_id, "أنا آسف، أنا بتعامل مع الرسائل النصية بس دلوقتي.")
        return

    logger.info(f"Received from {chat_id}: {text}")

    # أوامر البداية والترحيب
    if text in ("/start", "/مرحبا", "مرحبا", "مرحبى", "اهلا", "أهلا"):
        chat_pages[chat_id] = 0
        show_welcome(chat_id)
        return

    # تنقّل بين صفحات لوحة الأسئلة
    keys = sorted(list(qa_database.keys()))
    if text == "التالي ▶️":
        current = chat_pages.get(chat_id, 0)
        tp = total_pages_for(len(keys))
        chat_pages[chat_id] = (current + 1) % max(tp, 1)
        show_welcome(chat_id)
        return
    if text == "◀️ السابق":
        current = chat_pages.get(chat_id, 0)
        tp = total_pages_for(len(keys))
        chat_pages[chat_id] = (current - 1 + tp) % max(tp, 1)
        show_welcome(chat_id)
        return

    # إخفاء القائمة
    if text == "إخفاء القائمة" or text == "/اخفاء":
        remove_keyboard(chat_id)
        return

    # إذا ضغط زر سؤال (ReplyKeyboard) سيصلنا كنص نفس السؤال
    if text in qa_database:
        answer = qa_database[text]
        keys = sorted(list(qa_database.keys()))
        page = chat_pages.get(chat_id, 0)
        kb = build_question_keyboard(keys, page)
        send_telegram_message(chat_id, answer, reply_markup=kb)
        return

    # غير ذلك: مطابقة تقريبية
    response_text = find_best_match(text)
    keys = sorted(list(qa_database.keys()))
    page = chat_pages.get(chat_id, 0)
    kb = build_question_keyboard(keys, page)
    send_telegram_message(chat_id, response_text, reply_markup=kb)

# ========== التشغيل الرئيسي للبوت ==========

def main():
    logger.info("Bot started…")
    offset = None
    while True:
        updates = get_updates(offset)
        if updates and updates.get("ok"):
            for update in updates.get("result", []):
                offset = update["update_id"] + 1
                if "message" in update:
                    handle_message(update["message"])  # رسائل/أزرار رد
        time.sleep(0.5)


if __name__ == "__main__":
    main()


