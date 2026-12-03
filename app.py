import hashlib
import hmac
import os
import secrets
import sqlite3
from io import BytesIO
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv
from flask import (
    Flask, abort, flash, g, redirect, render_template, request,
    send_file, send_from_directory, session, url_for,
)
from werkzeug.utils import secure_filename

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # Local SQLite tests do not require the Postgres driver.
    psycopg = None
    dict_row = None

try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError:  # Local tests can use the filesystem without boto3 installed.
    boto3 = None
    ClientError = Exception

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.getenv("DATABASE_PATH", BASE_DIR / "store.db"))
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
PRIVATE_DOWNLOADS_DIR = Path(
    os.getenv("PRIVATE_DOWNLOADS_DIR", BASE_DIR / "private_downloads")
).resolve()
DATABASE.parent.mkdir(parents=True, exist_ok=True)
PRIVATE_DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
R2_BUCKET = os.getenv("R2_BUCKET", "").strip()
R2_ENDPOINT_URL = os.getenv("R2_ENDPOINT_URL", "").strip()
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID", "").strip()
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY", "").strip()
R2_OBJECT_PREFIX = os.getenv("R2_OBJECT_PREFIX", "private").strip("/") or "private"
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "").strip().lower()
if not STORAGE_BACKEND:
    STORAGE_BACKEND = (
        "r2"
        if all((R2_BUCKET, R2_ENDPOINT_URL, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY))
        else "local"
    )

SHOPIER_LULU_BOOK_PAYMENT_URL = os.getenv(
    "SHOPIER_LULU_BOOK_PAYMENT_URL",
    "",
)
KNOWN_PAYMENT_URLS = {
    "ألوان وحروف مع لولو": SHOPIER_LULU_BOOK_PAYMENT_URL or "https://shopier.com/53598886",
    "مغامرات لولو — كتاب التلوين": "https://shopier.com/53599752",
    "حزمة أوراق العمل الأولى مع لولو": "https://shopier.com/53600162",
}
BUNDLE_PRODUCT = {
    "title": "Complete Kids Series Mega Bundle | باقة لولو التعليمية الكاملة",
    "short_description": "باقة رقمية واحدة تضم خمسة كتب وأنشطة قابلة للطباعة للأطفال من 1 إلى 8 سنوات.",
    "description": "باقة تعليمية رقمية كاملة تضم خمسة كتب PDF قابلة للطباعة: الكلمات الأولى، كتاب تلوين حيوانات الغابة، حزمة التتبع والكتابة، بطاقات مفردات بثلاث لغات، وقصة Barnaby's Bouncing Socks. ملف ZIP واحد للتسليم بعد الدفع.",
    "price": "249.90",
    "image_url": "/static/images/complete-kids-series-bundle.jpg",
    "payment_url": "https://shopier.com/53670996",
    "download_url": "Complete_Kids_Series_Mega_Bundle.zip",
    "game_type": "",
}
ROUTINE_REWARD_BUNDLE_PRODUCT = {
    "title": "سلسلة لولو للروتين والمكافآت | الباقة العربية الكاملة",
    "short_description": "أربع ملفات PDF عربية متكاملة لمساعدة الأطفال على بناء الروتين والعادات الإيجابية بطريقة ممتعة.",
    "description": "باقة رقمية عربية كاملة تضم أربعة ملفات PDF قابلة للطباعة: جدول الروتين الصباحي ووقت النوم، متابعة العادات الحسنة والصلاة، نظام النجوم والمكافآت، والمخطط الأسبوعي للأطفال. ملف ZIP واحد للتسليم بعد الدفع.",
    "price": "399.90",
    "image_url": "/static/images/routine-reward-series-bundle.jpg",
    "payment_url": "https://shopier.com/53671780",
    "download_url": "Kids_Routine_Reward_Mega_Bundle.zip",
    "game_type": "",
}
SMART_SKILLS_BUNDLE_PRODUCT = {
    "title": "سلسلة لولو الذكية | باقة المهارات والألعاب العربية",
    "short_description": "باقة رقمية عربية للأطفال من 3 إلى 6 سنوات: 4 كتب PDF قابلة للطباعة + ألعاب تعليمية داخل المتجر.",
    "description": "سلسلة لولو الذكية هي باقة عربية منقحة للأطفال من 3 إلى 6 سنوات تضم أربعة كتب PDF قابلة للطباعة: أكتشف الأرقام، حروف وكلمات، مشاعري الجميلة، وأصدقاء الطبيعة. تساعد الأنشطة على تنمية العد والربط بين الحروف والصور والتعبير عن المشاعر والتعرف إلى الحيوانات والطبيعة. يحصل الطفل على لعبة تعليمية مرتبطة بكل موضوع داخل صفحة المتجر مباشرة دون تحميل اللعبة. منتج رقمي للاستخدام الشخصي، ولا يوجد شحن ورقي.",
    "price": "69.90",
    "image_url": "/static/images/lulu-smart-series-shopier-cover.png",
    "payment_url": "",
    "download_url": "Lulu_Smart_Skills_Mega_Bundle.zip",
    "game_type": "",
}
GAME_TYPE_OPTIONS = [
    ("letters_colors", "مطابقة الحروف والألوان"),
    ("coloring", "التلوين التفاعلي"),
    ("worksheets", "الأنماط وأوراق العمل"),
    ("flashcards", "بطاقات المفردات ثلاثية اللغة"),
    ("brave_bear", "قصة الدب الصغير الشجاع"),
    ("numbers", "العدّ والأرقام"),
    ("colors_shapes", "الألوان والأشكال"),
    ("animals", "الحيوانات والكلمات"),
]
GAME_TYPE_KEYS = {game_type for game_type, _label in GAME_TYPE_OPTIONS}
SERIES_NAME = "سلسلة لولو المنقّحة 2026"
SERIES_NOTE = "سلسلة منقّحة من ستة عشر كتابًا، مع ألعاب تعليمية تعمل داخل صفحات المتجر"
GAME_TYPE_BY_TITLE = {
    "ألوان وحروف مع لولو": "letters_colors",
    "مغامرات لولو — كتاب التلوين": "coloring",
    "حزمة أوراق العمل الأولى مع لولو": "worksheets",
    "بطاقات لولو المصورة: عربي–تركي–إنجليزي": "flashcards",
    "الدب الصغير الشجاع": "brave_bear",
    "مغامرات لولو: الأرقام | Lulu'nun Maceraları: Sayılar": "numbers",
    "مغامرات لولو: الألوان والأشكال | Lulu'nun Maceraları: Renkler ve Şekiller": "colors_shapes",
    "مغامرات لولو: الحيوانات والكلمات | Lulu'nun Maceraları: Hayvanlar ve Kelimeler": "animals",
    "لولو ومشاعرنا": "brave_bear",
    "حديقة لولو الصغيرة": "animals",
    "تجارب علمية صغيرة مع لولو": "colors_shapes",
    "أصدقاء الطبيعة مع لولو": "coloring",
    "سلسلة لولو الذكية: أكتشف الأرقام": "numbers",
    "سلسلة لولو الذكية: حروف وكلمات": "letters_colors",
    "سلسلة لولو الذكية: مشاعري الجميلة": "brave_bear",
    "سلسلة لولو الذكية: أصدقاء الطبيعة": "animals",
}
SEED_PRODUCTS = [
    {
        "title": "ألوان وحروف مع لولو",
        "game_type": "letters_colors",
        "short_description": "السلسلة المنقّحة 2026 · 11 صفحة عربي–تركي للحروف والألوان والأرقام والأشكال والحيوانات.",
        "description": "من السلسلة المنقّحة 2026: كتاب PDF عربي–تركي من 11 صفحة يساعد الطفل على التعرف إلى الحروف العربية والتركية، بما فيها İ و I و Ş و Ğ و Ü و Ö و Ç، مع أنشطة للألوان والعدّ والأشكال والحيوانات والتتبع والرسم وشهادة إتمام. مناسب للمنزل أو الروضة للأطفال من 3 إلى 6 سنوات.",
        "price": "24.90",
        "image_url": "",
        "payment_url": SHOPIER_LULU_BOOK_PAYMENT_URL,
        "download_url": "lulu-colors-letters-ar-tr.pdf",
    },
    {
        "title": "مغامرات لولو — كتاب التلوين",
        "game_type": "coloring",
        "short_description": "السلسلة المنقّحة 2026 · 28 صفحة تلوين هادئة مع دليل استخدام وصفحة رسم إضافية.",
        "description": "من السلسلة المنقّحة 2026: كتاب تلوين من 28 صفحة يضم غلافًا ودليلًا موجزًا و25 صفحة تلوين أصلية وصفحة يرسم فيها الطفل مغامرته الجديدة. يشجع الخيال والتركيز واللعب الهادئ في المنزل أو الروضة.",
        "price": "17.90",
        "image_url": "/static/images/lulu-adventures.jpg",
        "payment_url": "",
        "download_url": "lulu-adventures-coloring-pages.pdf",
    },
    {
        "title": "حزمة أوراق العمل الأولى مع لولو",
        "game_type": "worksheets",
        "short_description": "السلسلة المنقّحة 2026 · 12 صفحة للتتبع والعدّ والأنماط والمقارنة والمهارات المبكرة.",
        "description": "من السلسلة المنقّحة 2026: حزمة تعليمية من 12 صفحة تركز على مهارات ما قبل الكتابة والعدّ والأنماط والمقارنة والانتباه، من خلال أنشطة عملية قصيرة للأطفال في المنزل أو الروضة.",
        "price": "15.90",
        "image_url": "/static/images/lulu-worksheets.jpg",
        "payment_url": "",
        "download_url": "lulu-preschool-worksheets.pdf",
    },
    {
        "title": "بطاقات لولو المصورة: عربي–تركي–إنجليزي",
        "game_type": "flashcards",
        "short_description": "السلسلة المنقّحة 2026 · 12 صفحة تضم 20 بطاقة مفردات مصورة بثلاث لغات.",
        "description": "من السلسلة المنقّحة 2026: 20 بطاقة مفردات مصورة بالعربية والتركية والإنجليزية ضمن 12 صفحة. صممت للمراجعة الشفوية والمطابقة واللعب مع أحد أفراد العائلة، وليست كتاب تلوين أو قصة.",
        "price": "12.90",
        "image_url": "/static/images/lulu-flashcards.jpg",
        "payment_url": "",
        "download_url": "lulu-trilingual-flashcards.pdf",
    },
    {
        "title": "الدب الصغير الشجاع",
        "game_type": "brave_bear",
        "short_description": "السلسلة المنقّحة 2026 · قصة من 13 صفحة بثلاث لغات عن الشجاعة وطلب المساعدة.",
        "description": "من السلسلة المنقّحة 2026: قصة قصيرة من 13 صفحة للقراءة المشتركة بالعربية والتركية والإنجليزية، مع صفحة ختامية للنقاش والرسم. يتعلم الدب أن الشجاعة تعني التفكير بهدوء وطلب المساندة بأمان.",
        "price": "14.90",
        "image_url": "/static/images/lulu-brave-bear.jpg",
        "payment_url": "",
        "download_url": "lulu-brave-little-bear.pdf",
    },
    {
        "title": "مغامرات لولو: الأرقام | Lulu'nun Maceraları: Sayılar",
        "game_type": "numbers",
        "short_description": "السلسلة المنقّحة 2026 · كتاب عربي–تركي للعدّ والأرقام والأنماط والمسائل البسيطة.",
        "description": "من السلسلة المنقّحة 2026: كتاب أنشطة عربي–تركي يعرّف الطفل بالأرقام وأسمائها التركية، ويقدم تدريبات العد والأنماط والجمع والرسم بأسلوب مرح للأطفال من 3 إلى 6 سنوات.",
        "price": "299.90",
        "image_url": "",
        "payment_url": os.getenv("SHOPIER_LULU_NUMBERS_PAYMENT_URL", ""),
        "download_url": "lulu-numbers-ar-tr.pdf",
    },
    {
        "title": "مغامرات لولو: الألوان والأشكال | Lulu'nun Maceraları: Renkler ve Şekiller",
        "game_type": "colors_shapes",
        "short_description": "السلسلة المنقّحة 2026 · أنشطة عربي–تركي لاكتشاف الألوان والأشكال بالبحث والرسم.",
        "description": "من السلسلة المنقّحة 2026: كتاب أنشطة عربي–تركي يساعد الأطفال من 3 إلى 6 سنوات على تعلم الألوان والأشكال عبر التوصيل والبحث والرسم والتلوين، مع كلمات تركية أساسية ونطق مبسط عند الحاجة.",
        "price": "289.90",
        "image_url": "",
        "payment_url": os.getenv("SHOPIER_LULU_COLORS_PAYMENT_URL", ""),
        "download_url": "lulu-colors-shapes-ar-tr.pdf",
    },
    {
        "title": "مغامرات لولو: الحيوانات والكلمات | Lulu'nun Maceraları: Hayvanlar ve Kelimeler",
        "game_type": "animals",
        "short_description": "السلسلة المنقّحة 2026 · كتاب عربي–تركي عن الحيوانات وكلماتها وبيئاتها.",
        "description": "من السلسلة المنقّحة 2026: كتاب أنشطة عربي–تركي يعرّف الأطفال من 3 إلى 6 سنوات بالحيوانات وأسمائها وبيئاتها، مع أنشطة مطابقة وصفحة رسم وقصة قصيرة لتنمية اللغة والخيال.",
        "price": "299.90",
        "image_url": "",
        "payment_url": os.getenv("SHOPIER_LULU_ANIMALS_PAYMENT_URL", ""),
        "download_url": "lulu-animals-ar-tr.pdf",
    },
    {
        "title": "لولو ومشاعرنا",
        "game_type": "brave_bear",
        "short_description": "منتج جديد قيد التجهيز · قصة وأنشطة لطيفة للتعرف إلى المشاعر وطلب المساندة.",
        "description": "كتاب أنشطة عربي–تركي للأطفال من 3 إلى 6 سنوات يساعدهم على تسمية مشاعرهم والتعبير عنها من خلال الوجوه والألوان ومواقف يومية بسيطة. ملف PDF الخاص سيُرفع لاحقًا، واللعبة التفاعلية متاحة الآن.",
        "price": "19.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-feelings-ar-tr.pdf",
    },
    {
        "title": "حديقة لولو الصغيرة",
        "game_type": "animals",
        "short_description": "منتج جديد قيد التجهيز · حيوانات ونباتات ومفردات من الحديقة بالعربية والتركية.",
        "description": "كتاب أنشطة عربي–تركي للأطفال من 3 إلى 6 سنوات عن الزهور والأشجار والحشرات والطيور، مع مطابقة ورسم ومفردات قصيرة تساعد الطفل على ملاحظة الطبيعة بأمان. ملف PDF الخاص سيُرفع لاحقًا.",
        "price": "21.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-little-garden-ar-tr.pdf",
    },
    {
        "title": "تجارب علمية صغيرة مع لولو",
        "game_type": "colors_shapes",
        "short_description": "منتج جديد قيد التجهيز · أسئلة وتجارب منزلية بسيطة عن الماء والضوء والمواد.",
        "description": "كتاب تجارب مبسطة للأطفال من 4 إلى 7 سنوات، يطرح أسئلة عن الطفو والذوبان والظل والألوان باستخدام أدوات منزلية آمنة وتحت إشراف شخص بالغ. لا تُنفذ أي تجربة خطرة أو قرب الحرارة.",
        "price": "22.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-small-science-ar-tr.pdf",
    },
    {
        "title": "أصدقاء الطبيعة مع لولو",
        "game_type": "coloring",
        "short_description": "منتج جديد قيد التجهيز · صفحات تلوين ورسم عن العناية بالطبيعة والحيوانات.",
        "description": "كتاب تلوين عربي–تركي للأطفال من 3 إلى 6 سنوات يشجع على احترام الماء والنبات والحيوانات، مع صفحات رسم ومساحات لاقتراح فعل لطيف يمكن للعائلة القيام به في الخارج.",
        "price": "18.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-nature-friends-ar-tr.pdf",
    },
    {
        "title": "سلسلة لولو الذكية: أكتشف الأرقام",
        "game_type": "numbers",
        "short_description": "السلسلة المنقّحة 2026 · سلسلة لولو الذكية · كتاب عربي للعد والأنماط واكتشاف الأرقام للأطفال.",
        "description": "كتاب PDF عربي منقح من خمس صفحات للأطفال من 3 إلى 6 سنوات، يتضمن أنشطة العد وتسلسل الأرقام وإكمال الأنماط ونجوم التدريب. تظهر لعبة العد التفاعلية داخل صفحة المنتج.",
        "price": "19.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-smart-numbers-ar.pdf",
    },
    {
        "title": "سلسلة لولو الذكية: حروف وكلمات",
        "game_type": "letters_colors",
        "short_description": "السلسلة المنقّحة 2026 · سلسلة لولو الذكية · كتاب عربي للحروف والكلمات الأولى مع لعبة مطابقة.",
        "description": "كتاب PDF عربي منقح من خمس صفحات يساعد الطفل على ربط الحرف بالصورة وإكمال الكلمات ورسم كلمة يحبها. تظهر لعبة الحروف والألوان التفاعلية داخل صفحة المنتج.",
        "price": "19.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-smart-letters-words-ar.pdf",
    },
    {
        "title": "سلسلة لولو الذكية: مشاعري الجميلة",
        "game_type": "brave_bear",
        "short_description": "السلسلة المنقّحة 2026 · سلسلة لولو الذكية · كتاب عربي لتسمية المشاعر وطلب المساعدة بأمان.",
        "description": "كتاب PDF عربي منقح من خمس صفحات يساعد الطفل على تسمية مشاعره والتعبير عنها بلطف واختيار طريقة آمنة لطلب المساندة. تظهر لعبة المشاعر التفاعلية داخل صفحة المنتج.",
        "price": "19.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-smart-feelings-ar.pdf",
    },
    {
        "title": "سلسلة لولو الذكية: أصدقاء الطبيعة",
        "game_type": "animals",
        "short_description": "السلسلة المنقّحة 2026 · سلسلة لولو الذكية · كتاب عربي عن الحيوانات والطبيعة والعناية بالبيئة.",
        "description": "كتاب PDF عربي منقح من خمس صفحات يعرّف الطفل بالحيوانات وبيئاتها وسلوكيات العناية بالطبيعة، مع أنشطة مطابقة ورسم. تظهر لعبة الحيوانات التفاعلية داخل صفحة المنتج.",
        "price": "19.90",
        "image_url": "",
        "payment_url": "",
        "download_url": "lulu-smart-nature-ar.pdf",
    },
]

app = Flask(__name__)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    DATABASE=str(DATABASE),
    DATABASE_URL=DATABASE_URL,
    MAX_CONTENT_LENGTH=MAX_UPLOAD_BYTES,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv(
        "SESSION_COOKIE_SECURE", "true" if os.getenv("RENDER") else "false"
    ).lower() == "true",
)


class PostgresConnection:
    """Small compatibility layer for the existing parameterized SQL calls."""

    is_postgres = True

    def __init__(self, connection):
        self.connection = connection

    def execute(self, query, params=()):
        return self.connection.execute(query.replace("?", "%s"), params)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


def is_postgres_db(db):
    return getattr(db, "is_postgres", False)


def get_db():
    if "db" not in g:
        database_url = app.config.get("DATABASE_URL", "").strip()
        if database_url:
            if psycopg is None:
                raise RuntimeError(
                    "DATABASE_URL is configured but psycopg is not installed."
                )
            normalized_url = database_url
            if normalized_url.startswith("postgres://"):
                normalized_url = "postgresql://" + normalized_url[len("postgres://"):]
            g.db = PostgresConnection(
                psycopg.connect(normalized_url, row_factory=dict_row)
            )
        else:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def normalize_private_filename(value):
    """Accept only a PDF or ZIP basename; never treat a stored value as a public URL."""
    if not value:
        return ""
    raw_name = Path(urlsplit(str(value).strip()).path).name
    safe_name = secure_filename(raw_name)
    if not safe_name or Path(safe_name).suffix.lower() not in {".pdf", ".zip"}:
        return ""
    return safe_name


def r2_client():
    if boto3 is None:
        raise RuntimeError("R2 storage requires the boto3 package.")
    missing = [
        name for name, value in {
            "R2_BUCKET": R2_BUCKET,
            "R2_ENDPOINT_URL": R2_ENDPOINT_URL,
            "R2_ACCESS_KEY_ID": R2_ACCESS_KEY_ID,
            "R2_SECRET_ACCESS_KEY": R2_SECRET_ACCESS_KEY,
        }.items() if not value
    ]
    if missing:
        raise RuntimeError("Missing R2 environment variables: " + ", ".join(missing))
    return boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT_URL,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        region_name="auto",
    )


def storage_object_key(filename):
    safe_name = normalize_private_filename(filename)
    return f"{R2_OBJECT_PREFIX}/{safe_name}" if safe_name else ""


def private_file_exists(filename):
    safe_name = normalize_private_filename(filename)
    if not safe_name:
        return False
    if STORAGE_BACKEND == "r2":
        try:
            r2_client().head_object(Bucket=R2_BUCKET, Key=storage_object_key(safe_name))
            return True
        except ClientError:
            return False
        except Exception:
            app.logger.exception("Could not check R2 object %s", safe_name)
            return False
    candidate = (PRIVATE_DOWNLOADS_DIR / safe_name).resolve()
    return candidate.parent == PRIVATE_DOWNLOADS_DIR and candidate.is_file()


def remove_private_file_if_unreferenced(db, filename, excluding_product_id=None):
    """Delete an old private PDF only when no product still references it."""
    safe_name = normalize_private_filename(filename)
    if not safe_name:
        return
    query = "SELECT COUNT(*) AS total FROM products WHERE download_url = ?"
    params = [safe_name]
    if excluding_product_id is not None:
        query += " AND id != ?"
        params.append(excluding_product_id)
    if db.execute(query, params).fetchone()["total"]:
        return
    if STORAGE_BACKEND == "r2":
        try:
            r2_client().delete_object(
                Bucket=R2_BUCKET, Key=storage_object_key(safe_name)
            )
        except Exception:
            app.logger.exception("Could not remove unused R2 object %s", safe_name)
        return
    candidate = (PRIVATE_DOWNLOADS_DIR / safe_name).resolve()
    if candidate.parent == PRIVATE_DOWNLOADS_DIR:
        try:
            candidate.unlink(missing_ok=True)
        except OSError:
            app.logger.warning("Could not remove unused private PDF %s", candidate)


def safe_admin_next(value):
    """Allow only same-site absolute paths after administrator login."""
    if not value:
        return url_for("admin")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/"):
        return url_for("admin")
    if parsed.path.startswith("//"):
        return url_for("admin")
    return value


def table_columns(db, table_name):
    if is_postgres_db(db):
        rows = db.execute(
            """SELECT column_name FROM information_schema.columns
               WHERE table_schema = 'public' AND table_name = ?""",
            (table_name,),
        ).fetchall()
        return {row["column_name"] for row in rows}
    return {row[1] for row in db.execute(f"PRAGMA table_info({table_name})").fetchall()}


def init_db():
    db = get_db()
    if is_postgres_db(db):
        db.execute(
            """CREATE TABLE IF NOT EXISTS products (
                id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                title TEXT NOT NULL,
                short_description TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                price TEXT NOT NULL DEFAULT '0',
                image_url TEXT NOT NULL DEFAULT '',
                game_type TEXT NOT NULL DEFAULT '',
                payment_url TEXT NOT NULL DEFAULT '',
                download_url TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS orders (
                id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                download_token_hash TEXT NOT NULL DEFAULT ''
            )"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS visit_logs (
                id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                visited_at TEXT NOT NULL,
                path TEXT NOT NULL,
                referrer TEXT NOT NULL DEFAULT '',
                visitor_hash TEXT NOT NULL DEFAULT '',
                user_agent TEXT NOT NULL DEFAULT ''
            )"""
        )
        db.execute("CREATE INDEX IF NOT EXISTS idx_visit_logs_visited_at ON visit_logs(visited_at)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_visit_logs_path ON visit_logs(path)")
    else:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                short_description TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                price TEXT NOT NULL DEFAULT '0',
                image_url TEXT NOT NULL DEFAULT '',
                game_type TEXT NOT NULL DEFAULT '',
                payment_url TEXT NOT NULL DEFAULT '',
                download_url TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                download_token_hash TEXT NOT NULL DEFAULT '',
                FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS visit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                visited_at TEXT NOT NULL,
                path TEXT NOT NULL,
                referrer TEXT NOT NULL DEFAULT '',
                visitor_hash TEXT NOT NULL DEFAULT '',
                user_agent TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_visit_logs_visited_at ON visit_logs(visited_at);
            CREATE INDEX IF NOT EXISTS idx_visit_logs_path ON visit_logs(path);
            """
        )

    product_columns = table_columns(db, "products")
    if "game_type" not in product_columns:
        db.execute(
            "ALTER TABLE products ADD COLUMN game_type TEXT NOT NULL DEFAULT ''"
        )
        for title, game_type in GAME_TYPE_BY_TITLE.items():
            db.execute(
                "UPDATE products SET game_type = ? WHERE title = ?",
                (game_type, title),
            )

    # Safe, in-place migration for existing Render SQLite databases.
    order_columns = table_columns(db, "orders")
    if "download_token_hash" not in order_columns:
        db.execute(
            "ALTER TABLE orders ADD COLUMN download_token_hash TEXT NOT NULL DEFAULT ''"
        )

    # Convert legacy public URLs to private basenames. External URLs are discarded.
    for row in db.execute("SELECT id, download_url FROM products").fetchall():
        old_value = row["download_url"] or ""
        if old_value.startswith("/static/downloads/"):
            new_value = normalize_private_filename(old_value)
        elif old_value.startswith("http://") or old_value.startswith("https://"):
            new_value = ""
        else:
            new_value = normalize_private_filename(old_value)
        if new_value != old_value:
            db.execute(
                "UPDATE products SET download_url = ? WHERE id = ?",
                (new_value, row["id"]),
            )

    now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
    for product in SEED_PRODUCTS:
        exists = db.execute(
            "SELECT id, game_type, download_url, payment_url FROM products WHERE title = ? LIMIT 1",
            (product["title"],),
        ).fetchone()
        if exists is None:
            payment_url = KNOWN_PAYMENT_URLS.get(product["title"], product["payment_url"])
            db.execute(
                """INSERT INTO products
                   (title, short_description, description, price, image_url, game_type,
                    payment_url, download_url, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    product["title"], product["short_description"],
                    product["description"], product["price"],
                    product["image_url"], product["game_type"], payment_url,
                    product["download_url"], now, now,
                ),
            )
        else:
            # Complete only missing stock metadata. Never replace a custom
            # administrator-selected game or private uploaded filename.
            missing_fields = {}
            if not exists["game_type"] and product["game_type"]:
                missing_fields["game_type"] = product["game_type"]
            if not exists["download_url"] and product["download_url"]:
                missing_fields["download_url"] = product["download_url"]
            known_payment_url = KNOWN_PAYMENT_URLS.get(product["title"], "")
            if not exists["payment_url"] and known_payment_url:
                missing_fields["payment_url"] = known_payment_url
            if missing_fields:
                assignments = ", ".join(f"{field} = ?" for field in missing_fields)
                db.execute(
                    f"UPDATE products SET {assignments}, updated_at = ? WHERE id = ?",
                    (*missing_fields.values(), now, exists["id"]),
                )
        # Existing rows are intentionally left unchanged here so administrator
        # edits and uploaded private-file names survive restarts and deployments;
        # only truly blank stock metadata is completed above.

    # Update only the known previous stock descriptions; customized admin copy
    # is preserved field-by-field, and payment/file settings are never touched.
    legacy_copy = {
        "ألوان وحروف مع لولو": {
            "short_description": "كتاب PDF ثنائي اللغة عربي–تركي للأطفال من 3 إلى 6 سنوات، يجمع الحروف والأرقام والأشكال والحيوانات في أنشطة تلوين ممتعة.",
            "description": "كتاب PDF ثنائي اللغة من 9 صفحات من عالم لولو للصغار، يساعد الطفل على التعرف إلى الحروف العربية والتركية، بما فيها İ و I و Ş و Ğ و Ü و Ö و Ç، مع نطق عربي مبسّط للكلمات التركية عند الحاجة. يتضمن أنشطة للعدّ والتلوين واكتشاف الأشكال والتعرف إلى الحيوانات وتمارين التتبع والرسم، إضافة إلى شهادة إتمام تشجّع الطفل على مواصلة التعلم. مناسب للمنزل أو الروضة، ومصمم للأطفال من 3 إلى 6 سنوات.",
        },
        "مغامرات لولو — كتاب التلوين": {
            "short_description": "كتاب تلوين من 25 صفحة برسومات لطيفة تشجع الطفل على الخيال والتركيز واللعب الهادئ.",
            "description": "رحلة تلوين من 25 صفحة مع لولو، مناسبة للأطفال في المنزل أو الروضة. كل صفحة تمنح الطفل مساحة للتلوين والتخيل دون تكرار فكرة المنتجات الأخرى.",
        },
        "حزمة أوراق العمل الأولى مع لولو": {
            "short_description": "نسخة مركزة من 10 صفحات للتتبع والعدّ والمطابقة والمهارات المبكرة، للاستخدام السريع في البيت أو الروضة.",
            "description": "حزمة تعليمية قصيرة من 10 صفحات، تختلف عن كتب التلوين والقصص: تركز على مهارات ما قبل الكتابة، العدّ، المطابقة والانتباه من خلال أنشطة عملية بسيطة.",
        },
        "بطاقات لولو المصورة: عربي–تركي–إنجليزي": {
            "short_description": "8 صفحات من المفردات المصورة بثلاث لغات لمساعدة الطفل على ربط الصورة بالكلمة بطريقة مرحة.",
            "description": "بطاقات مفردات متعددة اللغات من 8 صفحات، تجمع العربية والتركية والإنجليزية في نشاط واحد. صممت للمراجعة الشفوية واللعب مع أحد أفراد العائلة، وليست كتاب تلوين أو قصة.",
        },
        "الدب الصغير الشجاع": {
            "short_description": "قصة مصورة من 10 صفحات عن الشجاعة الهادئة وطلب المساعدة ومشاركة المشاعر.",
            "description": "قصة قصيرة من 10 صفحات مناسبة للقراءة المشتركة. يتعلم الدب الصغير أن الشجاعة لا تعني غياب الخوف، بل التقدم خطوة وطلب المساندة عند الحاجة.",
        },
    }
    seed_by_title = {product["title"]: product for product in SEED_PRODUCTS}
    for title, previous_copy in legacy_copy.items():
        row = db.execute(
            "SELECT id, short_description, description FROM products WHERE title = ?",
            (title,),
        ).fetchone()
        if row is None:
            continue
        changed = {
            field: seed_by_title[title][field]
            for field, old_value in previous_copy.items()
            if row[field] == old_value
        }
        if changed:
            assignments = ", ".join(f"{field} = ?" for field in changed)
            db.execute(
                f"UPDATE products SET {assignments}, updated_at = ? WHERE id = ?",
                (*changed.values(), now, row["id"]),
            )

    # Migrate the immediately previous 2026 stock copy to the revised series copy.
    # Customized administrator text remains untouched because only exact stock text matches.
    previous_edition_copy = {
        "ألوان وحروف مع لولو": (
            "طبعة 2026 ثنائية اللغة عربي–تركي من 11 صفحة، تجمع الحروف والألوان والأرقام والأشكال والحيوانات في أنشطة ممتعة.",
            "طبعة 2026 من كتاب PDF ثنائي اللغة من 11 صفحة من عالم لولو للصغار، تساعد الطفل على التعرف إلى الحروف العربية والتركية، بما فيها İ و I و Ş و Ğ و Ü و Ö و Ç، مع نطق عربي مبسّط للكلمات التركية عند الحاجة. تتضمن أنشطة للألوان والعدّ والأشكال والحيوانات وتمارين تتبع ورسم، إضافة إلى شهادة إتمام. مناسبة للمنزل أو الروضة، ومصممة للأطفال من 3 إلى 6 سنوات.",
        ),
        "مغامرات لولو — كتاب التلوين": (
            "طبعة 2026 من 28 صفحة: 25 صفحة تلوين أصلية، مع غلاف ودليل استخدام وصفحة رسم إضافية.",
            "طبعة 2026 من كتاب مغامرات لولو تضم 28 صفحة إجمالًا: غلافًا، ودليلًا موجزًا للاستخدام، و25 صفحة التلوين الأصلية، وصفحة أخيرة يرسم فيها الطفل مغامرته الجديدة. مناسبة للمنزل أو الروضة، وتشجع الخيال واللعب الهادئ.",
        ),
        "حزمة أوراق العمل الأولى مع لولو": (
            "طبعة 2026 من 12 صفحة للتتبع والعدّ والأنماط والمقارنة والمهارات المبكرة.",
            "حزمة تعليمية من 12 صفحة، تختلف عن كتب التلوين والقصص: تركز على مهارات ما قبل الكتابة، والعدّ، والأنماط، والمقارنة والانتباه من خلال أنشطة عملية بسيطة للأطفال في المنزل أو الروضة.",
        ),
        "بطاقات لولو المصورة: عربي–تركي–إنجليزي": (
            "طبعة 2026 من 12 صفحة تضم 20 بطاقة مفردات مصورة بالعربية والتركية والإنجليزية.",
            "بطاقات مفردات متعددة اللغات من 12 صفحة تضم 20 بطاقة مصورة، تجمع العربية والتركية والإنجليزية في نشاط واحد. صممت للمراجعة الشفوية واللعب مع أحد أفراد العائلة، وليست كتاب تلوين أو قصة.",
        ),
        "الدب الصغير الشجاع": (
            "طبعة 2026 من 13 صفحة بثلاث لغات عن الشجاعة الهادئة وطلب المساعدة ومشاركة المشاعر.",
            "قصة قصيرة من 13 صفحة مناسبة للقراءة المشتركة، تسرد الحكاية نفسها بالعربية والتركية والإنجليزية، مع صفحة ختامية للنقاش والرسم. يتعلم الدب الصغير أن الشجاعة لا تعني غياب الخوف، بل التفكير بهدوء وطلب المساندة بأمان عند الحاجة.",
        ),
        "مغامرات لولو: الأرقام | Lulu'nun Maceraları: Sayılar": (
            "كتاب PDF ثنائي اللغة عربي–تركي للأطفال من 3 إلى 6 سنوات لتعلّم الأرقام والعد والأنماط والمسائل البسيطة بطريقة مرحة.",
            "كتاب أنشطة ثنائي اللغة من 7 صفحات يعرّف الطفل بالأرقام العربية وأسمائها التركية مع نطق عربي مبسّط، ويقدّم تدريبات العد والتعرّف إلى الأنماط ومسائل الجمع والرسم. مناسب للمنزل والروضة، بصيغة PDF وأسلوب تلويني ممتع للأطفال من 3 إلى 6 سنوات.",
        ),
        "مغامرات لولو: الألوان والأشكال | Lulu'nun Maceraları: Renkler ve Şekiller": (
            "كتاب PDF ثنائي اللغة عربي–تركي لاكتشاف الألوان والأشكال من خلال التلوين والبحث والرسم.",
            "كتاب أنشطة ثنائي اللغة من 7 صفحات يساعد الأطفال من 3 إلى 6 سنوات على تعلّم الألوان والأشكال بالعربية والتركية، مع أنشطة توصيل ولعبة بحث وتمارين رسم وتلوين. يتضمن الكلمات التركية الأساسية بنطق عربي مبسّط عند الحاجة، وهو مناسب للمنزل أو الروضة.",
        ),
        "مغامرات لولو: الحيوانات والكلمات | Lulu'nun Maceraları: Hayvanlar ve Kelimeler": (
            "كتاب PDF ثنائي اللغة عربي–تركي يتعرّف فيه الطفل إلى الحيوانات وكلماتها وبيئاتها من خلال التلوين والرسم.",
            "كتاب أنشطة ثنائي اللغة من 7 صفحات يعرّف الأطفال من 3 إلى 6 سنوات بالحيوانات وأسمائها بالعربية والتركية، مع نطق عربي مبسّط للكلمات التركية. يتضمن أنشطة مطابقة الحيوان ببيئته وطعامه، وصفحة للرسم وقصة صغيرة لتنمية اللغة والخيال.",
        ),
    }
    for title, (old_short, old_description) in previous_edition_copy.items():
        row = db.execute(
            "SELECT id, short_description, description FROM products WHERE title = ?",
            (title,),
        ).fetchone()
        if row is None:
            continue
        changed = {}
        if row["short_description"] == old_short:
            changed["short_description"] = seed_by_title[title]["short_description"]
        if row["description"] == old_description:
            changed["description"] = seed_by_title[title]["description"]
        if changed:
            assignments = ", ".join(f"{field} = ?" for field in changed)
            db.execute(
                f"UPDATE products SET {assignments}, updated_at = ? WHERE id = ?",
                (*changed.values(), now, row["id"]),
            )
    for bundle_product in (
        BUNDLE_PRODUCT,
        ROUTINE_REWARD_BUNDLE_PRODUCT,
        SMART_SKILLS_BUNDLE_PRODUCT,
    ):
        bundle = db.execute(
            "SELECT id FROM products WHERE title = ? LIMIT 1",
            (bundle_product["title"],),
        ).fetchone()
        if bundle is None:
            db.execute(
                """INSERT INTO products
                   (title, short_description, description, price, image_url, game_type,
                    payment_url, download_url, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    bundle_product["title"], bundle_product["short_description"],
                    bundle_product["description"], bundle_product["price"],
                    bundle_product["image_url"], bundle_product["game_type"],
                    bundle_product["payment_url"], bundle_product["download_url"], now, now,
                ),
            )
    db.commit()


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not ADMIN_PASSWORD:
            return render_template("admin.html", setup_required=True), 503
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped_view


@app.context_processor
def inject_globals():
    return {
        "store_name": os.getenv("STORE_NAME", "متجري الرقمي"),
        "series_name": SERIES_NAME,
        "series_note": SERIES_NOTE,
        "game_type_options": GAME_TYPE_OPTIONS,
        "game_type_keys": GAME_TYPE_KEYS,
        "game_type_labels": dict(GAME_TYPE_OPTIONS),
    }


@app.after_request
def add_security_headers(response):
    if (
        request.method == "GET"
        and response.status_code < 400
        and request.endpoint not in {None, "static", "download_order", "success"}
        and not request.path.startswith("/admin")
        and not request.path.startswith("/checkout")
    ):
        try:
            visitor_ip = request.remote_addr or "unknown"
            visitor_hash = hmac.new(
                SECRET_KEY.encode("utf-8"),
                visitor_ip.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            db = get_db()
            db.execute(
                """INSERT INTO visit_logs
                   (visited_at, path, referrer, visitor_hash, user_agent)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),
                    request.path[:500],
                    request.referrer[:500] if request.referrer else "",
                    visitor_hash,
                    request.user_agent.string[:300],
                ),
            )
            db.commit()
        except Exception:  # pragma: no cover - analytics must never break a page
            app.logger.exception("Could not record visit")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if request.endpoint in {"success", "download_order"}:
        response.headers["Cache-Control"] = "private, no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


@app.route("/")
def index():
    products = get_db().execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()
    return render_template("index.html", products=products)


@app.route("/product/<int:product_id>")
def product(product_id):
    item = get_db().execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if item is None:
        abort(404)
    return render_template(
        "product.html", product=item,
        download_ready=private_file_exists(item["download_url"]),
    )


def append_query_params(url, params):
    parsed = urlsplit(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.update(params)
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query), parsed.fragment))


@app.route("/checkout/<int:product_id>", methods=["GET", "POST"])
def checkout(product_id):
    item = get_db().execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if item is None:
        abort(404)
    if not item["payment_url"]:
        flash("رابط الدفع لهذا المنتج غير متاح حالياً. يرجى المحاولة لاحقاً.", "error")
        return redirect(url_for("product", product_id=product_id))
    if not private_file_exists(item["download_url"]):
        flash("ملف المنتج غير جاهز للتسليم بعد؛ لم يتم بدء عملية الدفع.", "error")
        return redirect(url_for("product", product_id=product_id))

    token = secrets.token_urlsafe(32)
    db = get_db()
    order_values = (
        product_id,
        "pending",
        datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),
        hashlib.sha256(token.encode("utf-8")).hexdigest(),
    )
    if is_postgres_db(db):
        cursor = db.execute(
            """INSERT INTO orders
               (product_id, status, created_at, download_token_hash)
               VALUES (?, ?, ?, ?) RETURNING id""",
            order_values,
        )
        order_id = cursor.fetchone()["id"]
    else:
        cursor = db.execute(
            """INSERT INTO orders
               (product_id, status, created_at, download_token_hash)
               VALUES (?, ?, ?, ?)""",
            order_values,
        )
        order_id = cursor.lastrowid
    db.commit()
    success_url = url_for(
        "success", order_id=order_id, token=token, _external=True
    )
    payment_url = append_query_params(
        item["payment_url"],
        {"order_id": order_id, "success_url": success_url},
    )
    return redirect(payment_url)


@app.route("/success")
def success():
    order_id = request.args.get("order_id", type=int)
    token = request.args.get("token", "")
    if not order_id or not token:
        return render_template(
            "success.html", product=None, order_status="unverified",
            download_url=None,
        ), 400

    order = get_db().execute(
        """SELECT orders.id, orders.status, orders.download_token_hash,
                  products.id AS product_id, products.title, products.download_url
           FROM orders JOIN products ON products.id = orders.product_id
           WHERE orders.id = ?""",
        (order_id,),
    ).fetchone()
    if order is None or not order["download_token_hash"]:
        abort(404)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    if not secrets.compare_digest(order["download_token_hash"], token_hash):
        abort(404)

    download_url = None
    if order["status"] == "paid" and private_file_exists(order["download_url"]):
        download_url = url_for(
            "download_order", order_id=order_id, token=token
        )
    return render_template(
        "success.html", product=order, order_status=order["status"],
        download_url=download_url,
    )


@app.route("/download/<int:order_id>")
def download_order(order_id):
    token = request.args.get("token", "")
    order = get_db().execute(
        """SELECT orders.status, orders.download_token_hash,
                  products.title, products.download_url
           FROM orders JOIN products ON products.id = orders.product_id
           WHERE orders.id = ?""",
        (order_id,),
    ).fetchone()
    if order is None or order["status"] != "paid" or not order["download_token_hash"]:
        abort(404)

    supplied_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    if not secrets.compare_digest(order["download_token_hash"], supplied_hash):
        abort(404)

    filename = normalize_private_filename(order["download_url"])
    if not filename or not private_file_exists(filename):
        abort(404)
    download_name = secure_filename(order["title"]) or "digital-product"
    if STORAGE_BACKEND == "r2":
        try:
            object_response = r2_client().get_object(
                Bucket=R2_BUCKET, Key=storage_object_key(filename)
            )
            extension = Path(filename).suffix.lower()
            return send_file(
                BytesIO(object_response["Body"].read()),
                as_attachment=True,
                download_name=f"{download_name}{extension}",
                mimetype="application/zip" if extension == ".zip" else "application/pdf",
            )
        except ClientError:
            abort(404)
    extension = Path(filename).suffix.lower()
    return send_from_directory(
        str(PRIVATE_DOWNLOADS_DIR), filename,
        as_attachment=True,
        download_name=f"{download_name}{extension}",
        mimetype="application/zip" if extension == ".zip" else "application/pdf",
        max_age=0,
        conditional=False,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if not ADMIN_PASSWORD:
        return render_template("admin.html", setup_required=True), 503
    if request.method == "POST":
        if secrets.compare_digest(request.form.get("password", ""), ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(safe_admin_next(request.args.get("next")))
        flash("كلمة المرور غير صحيحة.", "error")
    return render_template("admin.html", login=True)


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin():
    db = get_db()
    products = db.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    file_ready_by_id = {
        product["id"]: private_file_exists(product["download_url"])
        for product in products
    }
    orders = db.execute(
        """SELECT orders.*, products.title AS product_title
           FROM orders JOIN products ON products.id = orders.product_id
        ORDER BY orders.id DESC LIMIT 50"""
    ).fetchall()
    today = datetime.now(timezone.utc).replace(tzinfo=None).date().isoformat()
    visit_summary = db.execute(
        """SELECT COUNT(*) AS total_visits,
                  COUNT(DISTINCT visitor_hash) AS unique_visitors,
                  SUM(CASE WHEN substr(visited_at, 1, 10) = ? THEN 1 ELSE 0 END) AS today_visits
           FROM visit_logs""",
        (today,),
    ).fetchone()
    popular_paths = db.execute(
        """SELECT path, COUNT(*) AS visits
           FROM visit_logs
           GROUP BY path
           ORDER BY visits DESC, path ASC
           LIMIT 10"""
    ).fetchall()
    recent_visits = db.execute(
        """SELECT visited_at, path, referrer
           FROM visit_logs
           ORDER BY id DESC LIMIT 30"""
    ).fetchall()
    return render_template(
        "admin.html", products=products, orders=orders,
        file_ready_by_id=file_ready_by_id, visit_summary=visit_summary,
        popular_paths=popular_paths, recent_visits=recent_visits,
    )


def product_form_values():
    selected_game_type = request.form.get("game_type", "").strip()
    return {
        "title": request.form.get("title", "").strip(),
        "short_description": request.form.get("short_description", "").strip(),
        "description": request.form.get("description", "").strip(),
        "price": request.form.get("price", "").strip(),
        "image_url": request.form.get("image_url", "").strip(),
        "payment_url": request.form.get("payment_url", "").strip(),
        "game_type": selected_game_type if selected_game_type in GAME_TYPE_KEYS else "",
    }


def store_uploaded_pdf():
    uploaded = request.files.get("download_file")
    if uploaded is None or not uploaded.filename:
        return ""
    original_name = secure_filename(uploaded.filename)
    if not original_name or Path(original_name).suffix.lower() != ".pdf":
        raise ValueError("ارفع ملفاً بصيغة PDF فقط.")
    if uploaded.mimetype not in {"application/pdf", "application/octet-stream"}:
        raise ValueError("نوع الملف غير صالح؛ المطلوب ملف PDF.")
    header = uploaded.stream.read(5)
    uploaded.stream.seek(0)
    if header != b"%PDF-":
        raise ValueError("الملف لا يبدو ملف PDF صالحاً.")
    stored_name = f"{secrets.token_hex(16)}.pdf"
    if STORAGE_BACKEND == "r2":
        try:
            r2_client().put_object(
                Bucket=R2_BUCKET,
                Key=storage_object_key(stored_name),
                Body=uploaded.stream,
                ContentType="application/pdf",
            )
        except Exception as error:
            app.logger.exception("Could not upload PDF to R2")
            raise ValueError("تعذر رفع ملف PDF إلى التخزين الدائم؛ تحقق من إعدادات R2.") from error
        return stored_name
    uploaded.save(PRIVATE_DOWNLOADS_DIR / stored_name)
    return stored_name


@app.route("/admin/products/new", methods=["GET", "POST"])
@admin_required
def add_product():
    if request.method == "POST":
        data = product_form_values()
        if not data["title"] or not data["price"]:
            flash("العنوان والسعر حقول مطلوبة.", "error")
            return render_template("admin.html", form_product=data, form_mode="new"), 400
        try:
            data["download_url"] = store_uploaded_pdf()
        except ValueError as error:
            flash(str(error), "error")
            return render_template("admin.html", form_product=data, form_mode="new"), 400
        now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
        db = get_db()
        db.execute(
            """INSERT INTO products
               (title, short_description, description, price, image_url,
                payment_url, game_type, download_url, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (*data.values(), now, now),
        )
        db.commit()
        flash("تمت إضافة المنتج. حُفظ ملف PDF في مساحة خاصة غير قابلة للوصول المباشر.", "success")
        return redirect(url_for("admin"))
    return render_template("admin.html", form_product=None, form_mode="new")


@app.route("/admin/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):
    db = get_db()
    item = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if item is None:
        abort(404)
    if request.method == "POST":
        data = product_form_values()
        if not data["title"] or not data["price"]:
            flash("العنوان والسعر حقول مطلوبة.", "error")
            return render_template(
                "admin.html", form_product=data, form_mode="edit",
                current_file_ready=private_file_exists(item["download_url"]),
            ), 400
        try:
            new_file = store_uploaded_pdf()
        except ValueError as error:
            flash(str(error), "error")
            return render_template(
                "admin.html", form_product=data, form_mode="edit",
                current_file_ready=private_file_exists(item["download_url"]),
            ), 400
        data["download_url"] = new_file or item["download_url"]
        db.execute(
            """UPDATE products SET title=?, short_description=?, description=?,
               price=?, image_url=?, payment_url=?, game_type=?, download_url=?, updated_at=?
               WHERE id=?""",
            (*data.values(), datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"), product_id),
        )
        db.commit()
        if new_file and new_file != item["download_url"]:
            remove_private_file_if_unreferenced(db, item["download_url"], product_id)
        flash("تم تحديث المنتج. رابط التسليم يظل محمياً ولا يظهر في صفحة المنتج.", "success")
        return redirect(url_for("admin"))
    return render_template(
        "admin.html", form_product=item, form_mode="edit",
        current_file_ready=private_file_exists(item["download_url"]),
    )


@app.post("/admin/products/<int:product_id>/delete")
@admin_required
def delete_product(product_id):
    db = get_db()
    item = db.execute(
        "SELECT download_url FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if item is None:
        abort(404)
    db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    remove_private_file_if_unreferenced(db, item["download_url"])
    flash("تم حذف المنتج.", "success")
    return redirect(url_for("admin"))


@app.post("/admin/orders/<int:order_id>/status")
@admin_required
def update_order_status(order_id):
    status = request.form.get("status", "pending")
    if status not in {"pending", "paid", "cancelled"}:
        abort(400)
    db = get_db()
    result = db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    if result.rowcount == 0:
        abort(404)
    db.commit()
    if status == "paid":
        flash("سُجل الطلب كمدفوع. لا تفعل ذلك إلا بعد التحقق من الدفع في لوحة Shopier.", "success")
    else:
        flash("تم تحديث حالة الطلب.", "success")
    return redirect(url_for("admin"))


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
