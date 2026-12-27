import json
import os
import re
import urllib.request
import streamlit as st

st.set_page_config(
    page_title="kharitah-imla-ikhtibari-5 — علامات الترقيم",
    page_icon="📝",
    layout="wide",
)

# ---------------- Styling (Pastel Mint) ----------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #F3FBF8 0%, #FFFFFF 45%);
    }
    .mint-card {
        background: #E6F4F1;
        border: 1px solid #A5D6C7;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    .rtl-box textarea, .rtl-box input {
        direction: rtl !important;
        text-align: right !important;
        font-size: 1.15rem !important;
        line-height: 1.9 !important;
    }
    .ar-title {
        direction: rtl;
        text-align: right;
        font-weight: 700;
        color: #0F766E;
    }
    .ar-text {
        direction: rtl;
        text-align: right;
        font-size: 1.05rem;
        line-height: 1.9;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Data Bab 5 (Imla Ikhtibari) ----------------
LEVEL1_ITEMS = [
    {
        "id": "l1_q1",
        "prompt": "هَلْ أَنْتَ مُسْتَعِدٌّ لِلِامْتِحَانِ ___",
        "expected": "؟",
        "marks": ["؟"],
        "hint": "سؤال حقيقي",
    },
    {
        "id": "l1_q2",
        "prompt": "مَا أَجْمَلَ الْخَطَّ الْعَرَبِيَّ ___",
        "expected": "!",
        "marks": ["!"],
        "hint": "أسلوب تعجب",
    },
    {
        "id": "l1_q3",
        "prompt": "قَالَ الْمُعَلِّمُ ___ «الْإِمْلَاءُ الصَّحِيحُ يَحْفَظُ الْمَعْنَى» ___",
        "expected": "قال المعلم: «الإملاء الصحيح يحفظ المعنى».",
        "marks": [":", "«", "»", "."],
        "hint": "نقطتان قبل القول وعلامتا تنصيص ونقطة في النهاية",
    },
    {
        "id": "l1_q4",
        "prompt": "قَالَ تَعَالَى ___ إِنَّا أَعْطَيْنَاكَ الْكَوْثَرَ ___",
        "expected": "قال تعالى: ﴿إنا أعطيناك الكوثر﴾.",
        "marks": [":", "﴿", "﴾"],
        "hint": "نقطتان وقوسان قرآنيان",
    },
    {
        "id": "l1_q5",
        "prompt": "أَحْمَدُ مُجْتَهِدٌ ___ وَخَالِدٌ مُبْدِعٌ ___ وَيَا أَخِي ___ اقْرَأِ النَّصَّ.",
        "expected": "أحمد مجتهد، وخالد مبدع، ويا أخي، اقرأ النص.",
        "marks": ["،", "."],
        "hint": "الفواصل بين الجمل المتعاطفة وبعد المنادى",
    },
]

LEVEL2_ITEMS = [
    {
        "id": "l2_q1",
        "prompt": "اِجْتَهَدْتُ فِي دِرَاسَتِي فَحَصَلْتُ عَلَى نَتِيجَةٍ جَيِّدَةٍ",
        "expected": "اجتهدت في دراستي؛ فحصلت على نتيجة جيدة.",
        "marks": ["؛", "."],
    },
    {
        "id": "l2_q2",
        "prompt": "أَوَّلًا تَعْرِيفُ التَّرْقِيمِ ثَانِيًا أَهَمِّيَّتُهُ",
        "expected": "أولًا – تعريف الترقيم. ثانيًا – أهميته.",
        "marks": ["–", "."],
    },
    {
        "id": "l2_q3",
        "prompt": "ذَهَبْتُ إِلَى الْمَكْتَبَةِ فِي الصَّبَاحِ وَحَضَرَ الطُّلَّابُ جَمِيعُهُمْ",
        "expected": "ذهبت إلى المكتبة (في الصباح)، وحضر الطلاب (جميعهم).",
        "marks": ["(", ")", "،", "."],
    },
    {
        "id": "l2_q4",
        "prompt": "أَشْيَاءُ أُحِبُّهَا الْكُتُبُ وَالْهُدُوءُ وَالطَّبِيعَةُ",
        "expected": "أشياء أحبها: الكتب، والهدوء، والطبيعة.",
        "marks": [":", "،", "."],
    },
    {
        "id": "l2_q5",
        "prompt": "قَرَأْتُ الْكِتَابَ ثُمَّ لَخَّصْتُهُ",
        "expected": "قرأت الكتاب… ثم لخصته.",
        "marks": ["…", "."],
    },
    {
        "id": "l2_q6",
        "prompt": "نَجَحْتَ يَا بَطَلُ ذَاكِرْ دُرُوسَكَ فَالِاجْتِهَادُ طَرِيقُ النَّجَاحِ",
        "expected": "نجحت يا بطل! ذاكر دروسك؛ فالاجتهاد طريق النجاح.",
        "marks": ["!", "؛", "."],
    },
    {
        "id": "l2_q7",
        "prompt": "لَمْ أَكُنْ أَتَوَقَّعُ ذَلِكَ لَكِنَّهُ حَدَثَ فِعْلًا",
        "expected": "لم أكن أتوقع ذلك؛ لكنه حدث فعلًا.",
        "marks": ["؛", "."],
    },
]

LEVEL3_RAW = (
    "افتتح المحقق ندوته قائلا هل تدركون قيمة الترقيم في حفظ النصوص "
    "قال تعالى إنا أعطيناك الكوثر انظر إلى دقة الرسم أولا ضوابط الوقف "
    "ثانيا مواضع الأقواس وقد ذكر المؤلف في نسخته القديمة كلاما طويلا "
    "ثم سقط في النسخة هنا سقط في الأصل وختم قائلا الترقيم كإشارات المرور للنص فاحرص عليه"
)
LEVEL3_EXPECTED = (
    "افتتح المحقق ندوته قائلًا: «هل تدركون قيمة الترقيم في حفظ النصوص؟ "
    "قال تعالى: ﴿إنا أعطيناك الكوثر﴾. انظر إلى دقة الرسم: أولًا – ضوابط الوقف؛ "
    "ثانيًا – مواضع الأقواس. وقد ذكر المؤلف في نسخته القديمة كلامًا طويلًا، "
    "ثم… [هنا سقط في الأصل]. وختم قائلًا: الترقيم كإشارات المرور للنص؛ فاحرص عليه»."
)
LEVEL3_MARKS = [":", "«", "»", "؟", "﴿", "﴾", ".", "–", "؛", "،", "…", "[", "]"]

PUNCT_RE = re.compile(r"[،؛:؟!«»()﴿﴾\[\]–….,\"'“”]")


def normalize_ar(text: str) -> str:
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text or "")
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def score_text_and_marks(user_text: str, expected: str, marks: list[str]) -> dict:
    # Jika input hanya 1 tanda baca pendek pada level 1
    if len(expected) <= 2:
        mark_acc = 100.0 if all(m in (user_text or "") for m in marks) else 0.0
        missing = [m for m in marks if m not in (user_text or "")]
        return {
            "score": mark_acc,
            "word_acc": mark_acc,
            "mark_acc": mark_acc,
            "missing_marks": missing,
        }

    u_norm = normalize_ar(PUNCT_RE.sub(" ", user_text or ""))
    e_norm = normalize_ar(PUNCT_RE.sub(" ", expected))
    u_words = set(u_norm.split())
    e_words = set(e_norm.split())
    word_acc = (len(u_words & e_words) / max(1, len(e_words))) * 100

    found_marks = [m for m in marks if m in (user_text or "")]
    mark_acc = (len(found_marks) / max(1, len(marks))) * 100

    total = round(0.55 * word_acc + 0.45 * mark_acc, 1)
    missing_marks = [m for m in marks if m not in (user_text or "")]
    return {
        "score": total,
        "word_acc": round(word_acc, 1),
        "mark_acc": round(mark_acc, 1),
        "missing_marks": missing_marks,
    }


def post_to_gsheet(payload: dict) -> tuple[bool, str]:
    webhook_url = st.secrets.get("GSHEET_WEBHOOK_URL", os.getenv("GSHEET_WEBHOOK_URL", ""))
    token = st.secrets.get("GSHEET_TOKEN", os.getenv("GSHEET_TOKEN", ""))
    if not webhook_url:
        return False, "Mode latihan anonim lokal (GSHEET_WEBHOOK_URL belum diatur)."

    body = json.dumps({**payload, "token": token}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return True, f"Terkirim anonim (HTTP {resp.status})"
    except Exception as e:
        return False, f"Gagal kirim ke Sheets: {e}"


# ---------------- Header ----------------
st.markdown(
    """
    <div class="mint-card">
        <div class="ar-title" style="font-size:1.6rem;">إملاء اختباري — الباب الخامس: علامات الترقيم (مجهول الهوية)</div>
        <div class="ar-title" style="font-size:1rem;color:#334155;font-weight:500;">
            اختر المستوى المناسب، ثم اضبط علامات الترقيم (، ؛ : ؟ ! «» () ﴿﴾ [] – …) بدقة دون إدخال أي بيانات شخصية.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_l1, tab_l2, tab_l3, tab_admin = st.tabs(
    ["المستوى ١ (التأسيس)", "المستوى ٢ (المتوسط)", "المستوى ٣ (المتقدم)", "🔐 Admin"]
)

# ---------------- المستوى 1 ----------------
with tab_l1:
    st.info("اكتب العلامة المناسبة أو أعد كتابة الجملة بعلاماتها الصحيحة. يُفضَّل إيقاف التصحيح التلقائي للوحة المفاتيح.")
    l1_ans = {}
    for idx, item in enumerate(LEVEL1_ITEMS, start=1):
        st.markdown(f"<div class='ar-text'><b>{idx}. {item['prompt']}</b></div>", unsafe_allow_html=True)
        st.caption(f"تلميح: {item['hint']}")
        st.markdown('<div class="rtl-box">', unsafe_allow_html=True)
        l1_ans[item["id"]] = st.text_input(
            f"l1_{idx}", key=f"in_{item['id']}", label_visibility="collapsed", placeholder="اكتب الإجابة هنا..."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("تقييم المستوى ١", type="primary", key="btn_l1"):
        scores = []
        for idx, item in enumerate(LEVEL1_ITEMS, start=1):
            r = score_text_and_marks(l1_ans[item["id"]], item["expected"], item["marks"])
            scores.append(r["score"])
            with st.expander(f"البند {idx}: {r['score']}%", expanded=True):
                st.write("**العلامات الناقصة:**", "، ".join(r["missing_marks"]) if r["missing_marks"] else "لا يوجد (ممتاز)")
                st.markdown(f"<div class='ar-title'>الإجابة النموذجية: {item['expected']}</div>", unsafe_allow_html=True)
        avg = round(sum(scores) / len(scores), 1)
        st.success(f"النتيجة الإجمالية للمستوى ١: **{avg}%**")
        _, msg = post_to_gsheet(
            {
                "app": "kharitah-imla-ikhtibari-5",
                "level": "Mustawa 1",
                "mode": "anonymous",
                "avg_score": avg,
                "answers": l1_ans,
            }
        )
        st.caption(f"Status Sheets: {msg}")

# ---------------- المستوى 2 ----------------
with tab_l2:
    st.info("أعد كتابة كل جملة مع وضع علامات الترقيم الصحيحة في مواضعها.")
    l2_ans = {}
    for idx, item in enumerate(LEVEL2_ITEMS, start=1):
        st.markdown(f"<div class='ar-text'><b>{idx}. {item['prompt']}</b></div>", unsafe_allow_html=True)
        st.markdown('<div class="rtl-box">', unsafe_allow_html=True)
        l2_ans[item["id"]] = st.text_area(
            f"l2_{idx}", key=f"in_{item['id']}", height=76, label_visibility="collapsed", placeholder="أعد الكتابة مع علامات الترقيم..."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("تقييم المستوى ٢", type="primary", key="btn_l2"):
        scores = []
        for idx, item in enumerate(LEVEL2_ITEMS, start=1):
            r = score_text_and_marks(l2_ans[item["id"]], item["expected"], item["marks"])
            scores.append(r["score"])
            with st.expander(
                f"البند {idx}: {r['score']}% (النص: {r['word_acc']}% | الترقيم: {r['mark_acc']}%)", expanded=False
            ):
                st.write("**العلامات الناقصة:**", "، ".join(r["missing_marks"]) if r["missing_marks"] else "لا يوجد (ممتاز)")
                st.markdown(f"<div class='ar-title'>الإجابة النموذجية: {item['expected']}</div>", unsafe_allow_html=True)
        avg = round(sum(scores) / len(scores), 1)
        st.success(f"النتيجة الإجمالية للمستوى ٢: **{avg}%**")
        _, msg = post_to_gsheet(
            {
                "app": "kharitah-imla-ikhtibari-5",
                "level": "Mustawa 2",
                "mode": "anonymous",
                "avg_score": avg,
                "answers": l2_ans,
            }
        )
        st.caption(f"Status Sheets: {msg}")

# ---------------- المستوى 3 ----------------
with tab_l3:
    st.markdown("<div class='mint-card'><div class='ar-text'><b>النص غير المرقّم:</b><br>" + LEVEL3_RAW + "</div></div>", unsafe_allow_html=True)
    st.markdown('<div class="rtl-box">', unsafe_allow_html=True)
    l3_text = st.text_area(
        "أعد تحرير الفقرة مع علامات الترقيم كاملة:",
        key="in_l3_text",
        height=170,
        placeholder="اكتب الفقرة كاملة بعد ضبط علامات الترقيم...",
    )
    l3_q1 = st.text_area(
        "سؤال ١: ما الفرق الوظيفي بين الهلالين ( ) والمعقوفتين [ ] في النص؟",
        key="in_l3_q1",
        height=85,
    )
    l3_q2 = st.text_area(
        "سؤال ٢: متى تُستبدل علامة الاستفهام ؟ بعلامة التأثر !؟",
        key="in_l3_q2",
        height=85,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("تقييم المستوى ٣", type="primary", key="btn_l3"):
        r = score_text_and_marks(l3_text, LEVEL3_EXPECTED, LEVEL3_MARKS)
        st.success(f"نتيجة تحرير الفقرة: **{r['score']}%** (النص: {r['word_acc']}% | الترقيم: {r['mark_acc']}%)")
        st.write("**العلامات الناقصة:**", "، ".join(r["missing_marks"]) if r["missing_marks"] else "لا يوجد (ممتاز)")
        with st.expander("عرض النص النموذجي ومفتاح السؤالين", expanded=True):
            st.markdown(f"<div class='ar-title'>النص المحرّر:</div><div class='ar-text'>{LEVEL3_EXPECTED}</div>", unsafe_allow_html=True)
            st.markdown(
                "<div class='ar-text'><b>سؤال ١:</b> الهلالان ( ) للجمل المعترضة أو التفسير والاحتراس، أما المعقوفان [ ] فللزيادة أو التنبيه التحقيقي الذي ليس من أصل النص.</div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                "<div class='ar-text'><b>سؤال ٢:</b> عندما يخرج الاستفهام عن غرضه الأصلي إلى غرض بلاغي أو انفعال كالتعجب والاستنكار والتهديد.</div>",
                unsafe_allow_html=True,
            )
        _, msg = post_to_gsheet(
            {
                "app": "kharitah-imla-ikhtibari-5",
                "level": "Mustawa 3",
                "mode": "anonymous",
                "avg_score": r["score"],
                "answers": {"text": l3_text, "q1": l3_q1, "q2": l3_q2},
            }
        )
        st.caption(f"Status Sheets: {msg}")

# ---------------- Admin ----------------
with tab_admin:
    admin_pass = st.secrets.get("ADMIN_PASSWORD", os.getenv("ADMIN_PASSWORD", ""))
    pwd = st.text_input("Admin Password", type="password")
    if admin_pass and pwd == admin_pass:
        st.subheader("مفاتيح الإجابة — إملاء اختباري (الباب الخامس)")
        st.markdown("**المستوى ١**")
        for i, it in enumerate(LEVEL1_ITEMS, 1):
            st.write(f"{i}. {it['expected']}")
        st.markdown("**المستوى ٢**")
        for i, it in enumerate(LEVEL2_ITEMS, 1):
            st.write(f"{i}. {it['expected']}")
        st.markdown("**المستوى ٣**")
        st.write(LEVEL3_EXPECTED)
    elif not admin_pass:
        st.info("Set `ADMIN_PASSWORD` di Streamlit Secrets untuk mengaktifkan panel admin.")
    elif pwd:
        st.error("Password salah.")
