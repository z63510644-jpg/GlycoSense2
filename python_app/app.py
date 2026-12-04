from __future__ import annotations

import streamlit as st
from engine import assess

st.set_page_config(
    page_title="GlycoSense",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TEXT = {
    "en": {
        "brand": "GlycoSense", "tag": "YOUR HEALTH, CLEARER",
        "subtitle": "A simple educational snapshot of selected health indicators.",
        "language": "Language", "theme": "Appearance", "light": "Light", "dark": "Dark",
        "input_title": "Health assessment", "input_sub": "Enter your measurements to create an educational summary.",
        "age": "Age (18–120)", "glucose": "Fasting blood glucose (mg/dL)",
        "bmi": "BMI", "bp": "Systolic blood pressure (mmHg)", "diastolic": "Diastolic blood pressure (mmHg)",
        "family": "Family history of diabetes", "smoking": "Currently smoking",
        "activity": "Regular physical activity", "yes": "Yes", "no": "No",
        "analyze": "Analyze my indicators", "demo": "Load demo example",
        "required": "Please complete all five numeric fields.",
        "invalid": "Please enter valid numbers in all fields.",
        "range": "Check the ranges: age 18–120, glucose 40–600, BMI 10–80, systolic pressure 70–250, and diastolic pressure 40–150 mmHg.",
        "diastolic_order": "Diastolic pressure must be lower than systolic pressure.",
        "results": "Your results", "results_sub": "An educational summary based only on the information entered.",
        "score": "Illustrative score", "out_of": "out of 100", "back": "← Edit my information",
        "factors": "Indicators that affected this score", "none": "No additional points were added by the listed factors.",
        "plan": "Practical next steps", "example": "Example", "professional": "When to speak with a professional",
        "disclaimer": "Important: this score is not a diagnosis, a probability of developing diabetes, or a clinically validated risk calculator.",
        "emergency": "For a medical emergency in Egypt, call ambulance 123.",
        "lower_title": "Lower indicator range", "lower_desc": "The entered values generated a lower score in this educational model.",
        "moderate_title": "Moderate indicator range", "moderate_desc": "Some entered values added points. Consider reviewing them with a healthcare professional.",
        "high_title": "High indicator range", "high_desc": "Several entered values added points. Arrange a timely review with a qualified healthcare professional.",
        "very_title": "Very high indicator range", "very_desc": "The educational score is at the upper end. Please arrange prompt professional review; do not rely on this app for a medical decision.",
        "glucose_tip": "Discuss the glucose reading with a clinician; they can advise whether a repeat or confirmatory test is appropriate.",
        "bmi_tip": "Ask a healthcare professional to interpret BMI in context rather than treating it as a diagnosis.",
        "bp_tip": "Measure blood pressure correctly on more than one occasion and discuss repeated high readings with a clinician.",
        "family_tip": "Tell your clinician about diabetes in close family members; family history is one part of a broader assessment.",
        "activity_tip": "If it is safe for you, build a consistent activity routine gradually, based on advice suited to your health.",
        "smoking_tip": "If you smoke, ask a healthcare professional about supportive ways to quit.",
        "age_tip": "Age is only one factor; discuss your overall health history and appropriate screening with a clinician.",
        "general_tip": "Keep routine checkups and discuss any concerns or symptoms with a qualified professional.",
        "hero_eyebrow": "GLYCOSENSE · HEALTH INDICATORS",
        "footer": "GlycoSense · Educational demo · No patient data is saved",
        "factor_names": {"glucose":"Fasting glucose", "bmi":"BMI", "blood_pressure":"Systolic blood pressure", "family_history":"Family history", "physical_activity":"Physical activity", "smoking":"Smoking", "age":"Age"},
    },
    "ar": {
        "brand": "GlycoSense", "tag": "صحتك… بصورة أوضح",
        "subtitle": "ملخص تعليمي مبسط لبعض المؤشرات الصحية.",
        "language": "اللغة", "theme": "المظهر", "light": "فاتح", "dark": "داكن",
        "input_title": "تقييم المؤشرات الصحية", "input_sub": "أدخل القياسات للحصول على ملخص تعليمي.",
        "age": "العمر (18–120 سنة)", "glucose": "سكر الدم الصائم (mg/dL)",
        "bmi": "مؤشر كتلة الجسم", "bp": "ضغط الدم الانقباضي (mmHg)", "diastolic": "ضغط الدم الانبساطي (mmHg)",
        "family": "وجود تاريخ عائلي للسكري", "smoking": "التدخين حاليًا",
        "activity": "ممارسة نشاط بدني بانتظام", "yes": "نعم", "no": "لا",
        "analyze": "حلّل المؤشرات", "demo": "تحميل مثال تجريبي",
        "required": "من فضلك أكمل الحقول الرقمية الخمسة.",
        "invalid": "تأكد من إدخال أرقام صحيحة في كل الحقول.",
        "range": "راجع الحدود: العمر 18–120، السكر 40–600، ومؤشر كتلة الجسم 10–80، والضغط الانقباضي 70–250 والانبساطي 40–150 ملم زئبق.",
        "diastolic_order": "يجب أن تكون قراءة الضغط الانبساطي أقل من قراءة الضغط الانقباضي.",
        "results": "نتيجتك", "results_sub": "ملخص تعليمي مبني على البيانات التي أدخلتها فقط.",
        "score": "النتيجة التوضيحية", "out_of": "من 100", "back": "→ تعديل البيانات",
        "factors": "المؤشرات التي أثرت في النتيجة", "none": "لم تضف العوامل المعروضة نقاطًا إضافية.",
        "plan": "خطوات عملية مقترحة", "example": "مثال", "professional": "متى تتواصل مع مختص؟",
        "disclaimer": "مهم: هذه النتيجة ليست تشخيصًا أو احتمالًا للإصابة بالسكري، وليست أداة تقييم سريرية معتمدة.",
        "emergency": "في الطوارئ الطبية داخل مصر اتصل بالإسعاف 123.",
        "lower_title": "نطاق المؤشرات الأقل", "lower_desc": "القيم المدخلة أعطت نتيجة أقل وفق النموذج التعليمي.",
        "moderate_title": "نطاق المؤشرات المتوسط", "moderate_desc": "بعض القيم المدخلة أضافت نقاطًا. يمكنك مراجعتها مع مختص صحي.",
        "high_title": "نطاق المؤشرات المرتفع", "high_desc": "عدة قيم مدخلة أضافت نقاطًا. يُفضّل ترتيب مراجعة قريبة مع مختص صحي مؤهل.",
        "very_title": "نطاق المؤشرات المرتفع جدًا", "very_desc": "النتيجة التعليمية في النطاق الأعلى. رتّب مراجعة طبية في أقرب وقت، ولا تعتمد على التطبيق لاتخاذ قرار طبي.",
        "glucose_tip": "ناقش قراءة السكر مع الطبيب؛ فهو من يحدد إذا كنت تحتاج إلى إعادة القياس أو اختبار تأكيدي.",
        "bmi_tip": "اطلب من المختص تفسير مؤشر كتلة الجسم ضمن حالتك الصحية، فهو ليس تشخيصًا بمفرده.",
        "bp_tip": "قِس ضغط الدم بطريقة صحيحة في أكثر من مناسبة، وناقش القراءات المرتفعة المتكررة مع الطبيب.",
        "family_tip": "أخبر الطبيب بوجود تاريخ عائلي للسكري؛ فهو عامل واحد ضمن تقييم صحي أشمل.",
        "activity_tip": "إذا كان ذلك مناسبًا لحالتك، ابدأ نشاطًا بدنيًا منتظمًا بالتدريج وبما يتفق مع نصيحة المختص.",
        "smoking_tip": "إذا كنت مدخنًا، اسأل مختصًا صحيًا عن وسائل الدعم المناسبة للإقلاع.",
        "age_tip": "العمر عامل واحد فقط؛ ناقش تاريخك الصحي والفحوصات المناسبة مع المختص.",
        "general_tip": "حافظ على المتابعة الدورية، وناقش أي أعراض أو مخاوف مع مختص مؤهل.",
        "hero_eyebrow": "جليكوسينس · المؤشرات الصحية",
        "footer": "جليكوسينس · نموذج تعليمي · لا يتم حفظ بيانات المرضى",
        "factor_names": {"glucose":"سكر الدم الصائم", "bmi":"مؤشر كتلة الجسم", "blood_pressure":"ضغط الدم الانقباضي", "family_history":"التاريخ العائلي", "physical_activity":"النشاط البدني", "smoking":"التدخين", "age":"العمر"},
    },
}

if "lang" not in st.session_state:
    st.session_state.lang = "ar"
if "theme" not in st.session_state:
    st.session_state.theme = "dark"
if "page" not in st.session_state:
    st.session_state.page = "form"
if "assessment" not in st.session_state:
    st.session_state.assessment = None

# Keep widget values independent of translated labels and reruns.
for _key, _default in {
    "age": "", "glucose": "", "bmi": "", "bp": "", "diastolic_bp": "",
    "family": False, "smoking": False, "activity": "yes",
    "language_select": st.session_state.lang, "theme_select": st.session_state.theme,
}.items():
    if _key not in st.session_state:
        st.session_state[_key] = _default

lang = st.session_state.lang
t = TEXT[lang]
rtl = lang == "ar"
dark = st.session_state.theme == "dark"

bg = "#0b1220" if dark else "#f4f7fb"
panel = "#111c2e" if dark else "#ffffff"
text = "#edf3ff" if dark else "#172033"
muted = "#9eacc2" if dark else "#65738a"
border = "#26354c" if dark else "#e3e9f2"
accent = "#66d5c2"
st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}
.stApp {{ background: {bg}; color: {text}; }}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ max-width: 1050px; padding-top: 1.5rem; padding-bottom: 3rem; }}
html, body, [class*="css"] {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .block-container {{ direction: {'rtl' if rtl else 'ltr'}; }}
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"], [data-testid="stCaptionContainer"], [data-testid="stAlert"] {{ direction: {'rtl' if rtl else 'ltr'}; text-align: {'right' if rtl else 'left'}; }}
[data-testid="stWidgetLabel"] {{ width: 100%; }}
[data-testid="stSelectbox"], [data-testid="stTextInput"], [data-testid="stCheckbox"] {{ direction: {'rtl' if rtl else 'ltr'}; }}
.hero {{ background: linear-gradient(135deg, {panel}, {'#183449' if dark else '#eaf7f5'}); border: 1px solid {border}; border-radius: 24px; padding: 28px 30px; margin: 8px 0 22px; }}
.eyebrow {{ color: {accent}; letter-spacing: 2px; font-size: 11px; font-weight: 800; }}
.hero h1 {{ color: {text}; font-size: clamp(30px, 5vw, 46px); margin: 8px 0; }}
.hero p {{ color: {muted}; font-size: 15px; margin: 0; }}
.panel {{ background: {panel}; border: 1px solid {border}; border-radius: 20px; padding: 22px; margin: 12px 0; }}
.notice {{ background: {'#30291b' if dark else '#fff8e8'}; border: 1px solid {'#65512b' if dark else '#f0dfb7'}; color: {text}; border-radius: 14px; padding: 15px 17px; margin: 14px 0; }}
.result-score {{ font-size: 58px; font-weight: 800; color: {accent}; line-height: 1.1; }}
.small-muted {{ color: {muted}; font-size: 13px; }}
div.stButton > button, div.stFormSubmitButton > button {{ border-radius: 12px; min-height: 46px; font-weight: 700; }}
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {{ background: {accent}; color: #08201d; border: 0; }}
footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)

top1, top2, top3 = st.columns([5, 1.4, 1.5])
with top1:
    st.markdown(f"<div class='eyebrow'>{t['tag']}</div>", unsafe_allow_html=True)
with top2:
    chosen_lang = st.selectbox(t["language"], ["ar", "en"], index=0 if lang == "ar" else 1, format_func=lambda x: "العربية" if x == "ar" else "English", label_visibility="collapsed", key="language_select")
    if chosen_lang != lang:
        st.session_state.lang = chosen_lang
        st.rerun()
with top3:
    chosen_theme = st.selectbox(t["theme"], ["dark", "light"], index=0 if dark else 1, format_func=lambda x: t["dark"] if x == "dark" else t["light"], label_visibility="collapsed", key="theme_select")
    if chosen_theme != st.session_state.theme:
        st.session_state.theme = chosen_theme
        st.rerun()

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">{t['hero_eyebrow']}</div>
  <h1>{t['brand']}</h1>
  <p>{t['subtitle']}</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.page == "form":
    st.markdown(f"## {t['input_title']}")
    st.caption(t["input_sub"])

    demo_col, _ = st.columns([1, 4])
    with demo_col:
        if st.button(t["demo"], use_container_width=True):
            st.session_state.age = "34"
            st.session_state.glucose = "112"
            st.session_state.bmi = "27.4"
            st.session_state.bp = "132"
            st.session_state.diastolic_bp = "84"
            st.session_state.family = True
            st.session_state.smoking = False
            st.session_state.activity = "yes"
            st.rerun()

    # Keep controls outside a form so each keystroke is committed to session_state.
    # This prevents unsubmitted values from disappearing when the language selector reruns the app.
    c1, c2 = st.columns(2)
    with c1:
        age_raw = st.text_input(t["age"], key="age", placeholder="—")
        glucose_raw = st.text_input(t["glucose"], key="glucose", placeholder="—")
        bmi_raw = st.text_input(t["bmi"], key="bmi", placeholder="—")
    with c2:
        bp_raw = st.text_input(t["bp"], key="bp", placeholder="—")
        diastolic_raw = st.text_input(t["diastolic"], key="diastolic_bp", placeholder="—")
    st.markdown("---")
    c3, c4, c5 = st.columns(3)
    with c3:
        family = st.checkbox(t["family"], key="family")
    with c4:
        smoking = st.checkbox(t["smoking"], key="smoking")
    with c5:
        activity = st.selectbox(t["activity"], ["yes", "no"], format_func=lambda value: t[value], key="activity")
    submitted = st.button(t["analyze"], type="primary", use_container_width=True)

    if submitted:
        raw_values = [age_raw.strip(), glucose_raw.strip(), bmi_raw.strip(), bp_raw.strip(), diastolic_raw.strip()]
        if not all(raw_values):
            st.error(t["required"])
        else:
            try:
                data = {
                    "age": int(age_raw), "fasting_glucose": float(glucose_raw),
                    "bmi": float(bmi_raw), "systolic_bp": int(bp_raw),
                    "diastolic_bp": int(diastolic_raw),
                    "family_history": family, "smoking": smoking,
                    "physical_activity": activity,
                }
                if not (18 <= data["age"] <= 120 and 40 <= data["fasting_glucose"] <= 600
                        and 10 <= data["bmi"] <= 80 and 70 <= data["systolic_bp"] <= 250
                        and 40 <= data["diastolic_bp"] <= 150):
                    st.error(t["range"])
                elif data["diastolic_bp"] >= data["systolic_bp"]:
                    st.error(t["diastolic_order"])
                else:
                    st.session_state.assessment = {"data": data, "result": assess(data)}
                    st.session_state.page = "results"
                    st.rerun()
            except (ValueError, TypeError):
                st.error(t["invalid"])

else:
    record = st.session_state.assessment
    if record is None:
        st.session_state.page = "form"
        st.rerun()
    data = record["data"]
    result = record["result"]
    band_info = {
        "lower": (t["lower_title"], t["lower_desc"]),
        "moderate": (t["moderate_title"], t["moderate_desc"]),
        "high": (t["high_title"], t["high_desc"]),
        "very_high": (t["very_title"], t["very_desc"]),
    }
    title, desc = band_info[result.band]
    st.markdown(f"## {t['results']}")
    st.caption(t["results_sub"])

    st.markdown(f"""
    <div class="panel">
      <div class="eyebrow">{title}</div>
      <div class="result-score">{result.score}<span style="font-size:18px;color:{muted};font-weight:500"> / 100</span></div>
      <p style="color:{muted};margin-top:10px">{desc}</p>
    </div>
    """, unsafe_allow_html=True)
    st.progress(result.score / 100)

    st.markdown(f"### {t['factors']}")
    if result.factors:
        factor_names = t["factor_names"]
        chips = " · ".join(factor_names.get(item, item) for item in result.factors)
        st.markdown(f"<div class='panel'>{chips}</div>", unsafe_allow_html=True)
    else:
        st.info(t["none"])

    st.markdown(f"### {t['plan']}")
    advice = {
        "glucose": t["glucose_tip"], "bmi": t["bmi_tip"],
        "blood_pressure": t["bp_tip"], "family_history": t["family_tip"],
        "physical_activity": t["activity_tip"], "smoking": t["smoking_tip"],
        "age": t["age_tip"],
    }
    shown = [advice[key] for key in result.factors if key in advice]
    if not shown:
        shown = [t["general_tip"]]
    for item in shown:
        st.markdown(f"- {item}")
    st.markdown(f"### {t['professional']}")
    if result.band == "lower":
        st.info(t["general_tip"])
    elif result.band == "moderate":
        st.warning(t["moderate_desc"] + " " + t["general_tip"])
    else:
        st.warning(t["high_desc"] if result.band == "high" else t["very_desc"])

    st.markdown(f"<div class='notice'>{t['disclaimer']}<br><br>{t['emergency']}</div>", unsafe_allow_html=True)
    if st.button(t["back"], use_container_width=True):
        st.session_state.page = "form"
        st.rerun()

st.markdown(f"<p class='small-muted' style='text-align:center;margin-top:36px'>{t['footer']}</p>", unsafe_allow_html=True)
