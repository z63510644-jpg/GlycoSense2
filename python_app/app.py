from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
from engine import assess

st.set_page_config(
    page_title="GlycoSense | Health Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

COPY = {
    "en": {
        "nav": "HEALTH INTELLIGENCE", "tagline": "Understand your numbers. Make informed next steps.",
        "intro": "A clearer view of selected health indicators", "desc": "An educational experience designed to make health information easier to understand.",
        "assessment": "Personal snapshot", "step": "01 / YOUR INFORMATION",
        "details": "A few details help build your educational summary.", "measurements": "Measurements",
        "context": "Health context", "age": "Age", "glucose": "Fasting glucose", "bmi": "Body mass index (BMI)",
        "bp": "Systolic blood pressure", "family": "Family history of diabetes", "smoking": "Currently smoking",
        "activity": "Regular physical activity", "yes": "Yes", "no": "No", "unit_age": "years",
        "unit_glucose": "mg/dL", "unit_bp": "mmHg", "analyze": "Generate my summary", "demo": "Explore with sample data",
        "required": "Complete all measurement fields to continue.", "invalid": "Please enter valid numeric values.",
        "range": "Check the entered ranges: age 18–110, glucose 40–500, BMI 10–80, systolic pressure 60–260.",
        "results": "Your health snapshot", "results_tag": "02 / EDUCATIONAL SUMMARY", "score": "Illustrative indicator score",
        "outof": "out of 100", "band": "Indicator range", "factors": "What influenced this score",
        "no_factors": "No listed factors added points in this educational model.",
        "guidance": "A few useful next steps", "professional": "When to talk with a professional",
        "back": "← Edit information", "disclaimer": "This educational score is not a diagnosis, a probability of developing diabetes, or a clinically validated risk calculator.",
        "emergency": "For a medical emergency in Egypt, call ambulance 123.",
        "lower": "Lower range", "moderate": "Moderate range", "high": "Higher range", "very_high": "Very high range",
        "lower_desc": "The entered values fall in the lower range of this illustrative model.",
        "moderate_desc": "Some entered values contributed points. Consider discussing them during a routine health review.",
        "high_desc": "Several entered values contributed points. Arrange a timely review with a qualified healthcare professional.",
        "very_desc": "The score is at the upper end of this educational model. Arrange prompt professional review; do not use this app for medical decisions.",
        "glucose_tip": "Discuss this glucose reading with a healthcare professional, who can advise whether repeat or confirmatory testing is appropriate.",
        "bmi_tip": "BMI is only one broad measure. Ask a professional to interpret it alongside your overall health and circumstances.",
        "bp_tip": "Blood pressure varies. Discuss repeated elevated readings with a healthcare professional and follow their measurement guidance.",
        "family_tip": "Mention close family history of diabetes during a health review; it is one part of a broader assessment.",
        "activity_tip": "If appropriate for your health, ask a professional about a safe, sustainable activity routine.",
        "smoking_tip": "If you smoke, a healthcare professional can discuss supportive, age-appropriate ways to stop.",
        "age_tip": "Age is only one factor. A professional can advise which routine checks are appropriate.",
        "general_tip": "Keep routine health appointments and discuss questions or symptoms with a qualified professional.",
        "footer": "GLYCOSENSE  /  EDUCATIONAL EXPERIENCE  /  NO DATA STORED",
        "language": "العربية", "chart": "Score overview",
    },
    "ar": {
        "nav": "ذكاء المؤشرات الصحية", "tagline": "افهم مؤشراتك. وخُذ خطواتك بوعي.",
        "intro": "رؤية أوضح لمجموعة من المؤشرات الصحية", "desc": "تجربة تعليمية تساعدك على فهم المعلومات الصحية بصورة أبسط وأكثر تنظيمًا.",
        "assessment": "ملخصك الصحي", "step": "01 / بياناتك", "details": "بعض البيانات تساعدنا في إعداد ملخص تعليمي واضح.",
        "measurements": "القياسات", "context": "معلومات صحية عامة", "age": "العمر", "glucose": "سكر الدم الصائم",
        "bmi": "مؤشر كتلة الجسم (BMI)", "bp": "ضغط الدم الانقباضي", "family": "هل يوجد تاريخ عائلي للسكري؟",
        "smoking": "هل يوجد تدخين حالي؟", "activity": "هل تمارس نشاطًا بدنيًا بانتظام؟",
        "yes": "نعم", "no": "لا", "unit_age": "سنة", "unit_glucose": "mg/dL", "unit_bp": "mmHg",
        "analyze": "إنشاء الملخص الصحي", "demo": "استكشاف مثال تجريبي",
        "required": "أكمل حقول القياسات للمتابعة.", "invalid": "تأكد من إدخال قيم رقمية صحيحة.",
        "range": "راجع النطاقات: العمر 18–110، السكر 40–500، BMI من 10–80، والضغط 60–260.",
        "results": "ملخص المؤشرات الصحية", "results_tag": "02 / الملخص التعليمي",
        "score": "النتيجة التوضيحية للمؤشرات", "outof": "من 100", "band": "نطاق المؤشرات",
        "factors": "العوامل التي أثرت في النتيجة", "no_factors": "لم تضف العوامل المعروضة نقاطًا في هذا النموذج التعليمي.",
        "guidance": "خطوات مفيدة يمكنك مناقشتها", "professional": "متى تتواصل مع مختص؟",
        "back": "→ تعديل البيانات", "disclaimer": "هذه النتيجة تعليمية فقط؛ وليست تشخيصًا أو احتمالًا للإصابة بالسكري أو أداة تقييم سريرية معتمدة.",
        "emergency": "في الطوارئ الطبية داخل مصر اتصل بالإسعاف 123.",
        "lower": "نطاق أقل", "moderate": "نطاق متوسط", "high": "نطاق مرتفع", "very_high": "نطاق مرتفع جدًا",
        "lower_desc": "القيم المدخلة تقع في النطاق الأقل وفق هذا النموذج التوضيحي.",
        "moderate_desc": "ساهمت بعض القيم في زيادة النقاط. يمكنك مناقشتها خلال مراجعة صحية دورية.",
        "high_desc": "ساهمت عدة قيم في زيادة النقاط. يُفضّل ترتيب مراجعة مع مختص صحي مؤهل.",
        "very_desc": "النتيجة في النطاق الأعلى لهذا النموذج التعليمي. رتّب مراجعة مختصة في أقرب وقت، ولا تستخدم التطبيق لاتخاذ قرارات طبية.",
        "glucose_tip": "ناقش قراءة السكر مع مختص صحي، وهو من يحدد إذا كنت تحتاج إلى إعادة القياس أو اختبار تأكيدي.",
        "bmi_tip": "مؤشر BMI مقياس عام واحد فقط؛ اطلب من المختص تفسيره ضمن حالتك الصحية وظروفك.",
        "bp_tip": "ضغط الدم قد يتغير. ناقش القراءات المرتفعة المتكررة مع مختص واتبع إرشاداته للقياس الصحيح.",
        "family_tip": "اذكر التاريخ العائلي للسكري عند مراجعة المختص؛ فهو جزء من تقييم صحي أشمل.",
        "activity_tip": "إذا كان مناسبًا لحالتك، اسأل المختص عن نشاط بدني آمن ومستمر.",
        "smoking_tip": "إذا كان هناك تدخين، يمكن للمختص مناقشة وسائل دعم مناسبة وآمنة للتوقف.",
        "age_tip": "العمر عامل واحد فقط؛ يستطيع المختص توضيح الفحوصات الدورية المناسبة.",
        "general_tip": "حافظ على المتابعة الصحية الدورية، وناقش أسئلتك أو أي أعراض مع مختص مؤهل.",
        "footer": "GLYCOSENSE  /  تجربة تعليمية  /  لا يتم حفظ البيانات",
        "language": "English", "chart": "نظرة على النتيجة",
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

lang = st.session_state.lang
t = COPY[lang]
rtl = lang == "ar"
dark = st.session_state.theme == "dark"

COLORS = {
    "bg": "#08131F" if dark else "#F3F7F8",
    "surface": "#101F2D" if dark else "#FFFFFF",
    "surface2": "#142838" if dark else "#EAF1F2",
    "text": "#F0F6F7" if dark else "#142B35",
    "muted": "#91A7B1" if dark else "#637982",
    "line": "#263C49" if dark else "#DCE7E9",
    "accent": "#65D6C0",
    "accent2": "#A7E8D9",
}
c = COLORS
direction = "rtl" if rtl else "ltr"
align = "right" if rtl else "left"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
:root {{ color-scheme: {'dark' if dark else 'light'}; }}
.stApp {{ background: {c['bg']}; color: {c['text']}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stToolbar"] {{ right: 1rem; }}
.block-container {{ max-width: 1180px; padding: 1.2rem 2rem 3.5rem; }}
html, body, [class*="css"] {{ font-family: {'"IBM Plex Sans Arabic", sans-serif' if rtl else '"DM Sans", sans-serif'}; }}
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] {{ direction:{direction}; text-align:{align}; }}
.brandbar {{ display:flex; align-items:center; justify-content:space-between; gap:16px; padding:10px 0 24px; border-bottom:1px solid {c['line']}; margin-bottom:28px; }}
.brandlock {{ display:flex; align-items:center; gap:12px; }}
.brandmark {{ width:42px; height:42px; display:grid; place-items:center; border-radius:14px; background:{c['accent']}; color:#09221F; font-size:25px; font-weight:800; }}
.brandname {{ font-size:19px; font-weight:800; letter-spacing:-.5px; color:{c['text']}; }}
.brandmeta {{ color:{c['muted']}; font-size:10px; letter-spacing:2px; font-weight:700; }}
.hero {{ position:relative; overflow:hidden; background:linear-gradient(115deg,{c['surface']} 0%,{c['surface2']} 100%); border:1px solid {c['line']}; border-radius:28px; padding:clamp(26px,5vw,54px); margin:28px 0 34px; }}
.hero:after {{ content:""; position:absolute; width:290px; height:290px; border:1px solid {c['accent']}; opacity:.16; border-radius:50%; right:-85px; top:-135px; box-shadow:0 0 0 28px {c['surface2']},0 0 0 58px {c['surface2']}; }}
.eyebrow {{ color:{c['accent']}; font-size:11px; font-weight:800; letter-spacing:2.2px; }}
.hero h1 {{ color:{c['text']}; font-size:clamp(34px,5vw,58px); line-height:1.12; letter-spacing:-1.8px; margin:15px 0 12px; font-weight:800; }}
.hero p {{ color:{c['muted']}; font-size:16px; max-width:650px; line-height:1.8; margin:0; }}
.section-head {{ display:flex; align-items:flex-end; justify-content:space-between; gap:20px; margin:26px 0 20px; }}
.section-head h2 {{ color:{c['text']}; font-size:27px; font-weight:800; margin:5px 0; }}
.section-head p {{ color:{c['muted']}; margin:0; font-size:14px; }}
.panel {{ background:{c['surface']}; border:1px solid {c['line']}; border-radius:22px; padding:24px; margin:12px 0; }}
.panel-label {{ color:{c['muted']}; font-size:11px; font-weight:800; letter-spacing:1.6px; }}
.score {{ color:{c['accent']}; font-size:clamp(54px,8vw,78px); line-height:1; font-weight:800; letter-spacing:-3px; }}
.score-unit {{ color:{c['muted']}; font-size:14px; }}
.pill {{ display:inline-block; border:1px solid {c['line']}; border-radius:100px; padding:7px 12px; color:{c['accent']}; font-size:12px; font-weight:700; }}
.notice {{ background:{c['surface2']}; border:1px solid {c['line']}; border-left:4px solid {c['accent']}; border-radius:14px; padding:18px; margin:20px 0; color:{c['text']}; line-height:1.8; }}
.tip {{ background:{c['surface']}; border:1px solid {c['line']}; border-radius:16px; padding:17px 18px; margin:9px 0; color:{c['text']}; line-height:1.75; }}
.tip:before {{ content:"↗"; color:{c['accent']}; font-weight:800; margin-inline-end:10px; }}
div[data-testid="stTextInput"] input {{ background:{c['surface2']}; border:1px solid {c['line']}; border-radius:12px; min-height:48px; }}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{ background:{c['surface2']}; border-color:{c['line']}; border-radius:12px; min-height:46px; }}
div.stButton > button, div.stFormSubmitButton > button {{ min-height:49px; border-radius:13px; font-weight:800; border:1px solid {c['line']}; }}
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {{ background:{c['accent']}; color:#09221F; border:0; }}
div.stButton > button[kind="secondary"] {{ background:{c['surface']}; color:{c['text']}; }}
[data-testid="stCheckbox"] label {{ direction:{direction}; }}
[data-testid="stProgressBar"] > div > div {{ background:{c['accent']}; }}
hr {{ border-color:{c['line']}; }}
footer {{ visibility:hidden; }}
@media(max-width:700px) {{
 .block-container {{ padding: .7rem 1rem 2.5rem; }}
 .hero {{ border-radius:20px; }}
 .brandmeta {{ display:none; }}
 .panel {{ padding:18px; }}
}}
</style>
""", unsafe_allow_html=True)

top_a, top_b, top_c = st.columns([5, 1.3, 1.3])
with top_a:
    st.markdown(f"""
    <div class="brandbar"><div class="brandlock"><div class="brandmark">◈</div>
    <div><div class="brandname">GlycoSense</div><div class="brandmeta">{t['nav']}</div></div></div></div>
    """, unsafe_allow_html=True)
with top_b:
    selected = st.selectbox("Language", ["ar", "en"], index=0 if rtl else 1,
                            format_func=lambda x: "العربية" if x == "ar" else "English",
                            label_visibility="collapsed", key="language_choice")
    if selected != lang:
        st.session_state.lang = selected
        st.rerun()
with top_c:
    selected_theme = st.selectbox("Appearance", ["dark", "light"], index=0 if dark else 1,
                                  format_func=lambda x: "داكن" if x == "dark" else "فاتح",
                                  label_visibility="collapsed", key="theme_choice")
    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()

st.markdown(f"""
<div class="hero">
  <div class="eyebrow">GLYCOSENSE  /  {t['nav']}</div>
  <h1>{t['tagline']}</h1>
  <p>{t['intro']}<br>{t['desc']}</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.page == "form":
    st.markdown(f"""
    <div class="section-head"><div><div class="eyebrow">{t['step']}</div>
    <h2>{t['assessment']}</h2><p>{t['details']}</p></div></div>
    """, unsafe_allow_html=True)

    if st.button(t["demo"], type="secondary"):
        st.session_state.age = "34"
        st.session_state.glucose = "112"
        st.session_state.bmi = "27.4"
        st.session_state.bp = "132"
        st.session_state.family = True
        st.session_state.smoking = False
        st.session_state.activity = t["yes"]
        st.rerun()

    with st.form("assessment_form"):
        st.markdown(f"#### {t['measurements']}")
        left, right = st.columns(2, gap="large")
        with left:
            age_raw = st.text_input(f"{t['age']} · {t['unit_age']}", key="age", placeholder="—")
            glucose_raw = st.text_input(f"{t['glucose']} · {t['unit_glucose']}", key="glucose", placeholder="—")
        with right:
            bmi_raw = st.text_input(t["bmi"], key="bmi", placeholder="—")
            bp_raw = st.text_input(f"{t['bp']} · {t['unit_bp']}", key="bp", placeholder="—")
        st.markdown("---")
        st.markdown(f"#### {t['context']}")
        x, y, z = st.columns(3, gap="large")
        with x:
            family = st.checkbox(t["family"], key="family")
        with y:
            smoking = st.checkbox(t["smoking"], key="smoking")
        with z:
            activity = st.selectbox(t["activity"], [t["yes"], t["no"]], key="activity")
        submitted = st.form_submit_button(t["analyze"], type="primary", use_container_width=True)

    if submitted:
        raw = [age_raw.strip(), glucose_raw.strip(), bmi_raw.strip(), bp_raw.strip()]
        if not all(raw):
            st.error(t["required"])
        else:
            try:
                data = {
                    "age": int(age_raw), "fasting_glucose": float(glucose_raw),
                    "bmi": float(bmi_raw), "systolic_bp": int(bp_raw),
                    "family_history": family, "smoking": smoking,
                    "physical_activity": "yes" if activity == t["yes"] else "no",
                }
                if not (18 <= data["age"] <= 110 and 40 <= data["fasting_glucose"] <= 500
                        and 10 <= data["bmi"] <= 80 and 60 <= data["systolic_bp"] <= 260):
                    st.error(t["range"])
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
    result = record["result"]
    names = {"lower": t["lower"], "moderate": t["moderate"], "high": t["high"], "very_high": t["very_high"]}
    descriptions = {"lower": t["lower_desc"], "moderate": t["moderate_desc"],
                    "high": t["high_desc"], "very_high": t["very_desc"]}
    st.markdown(f"""
    <div class="section-head"><div><div class="eyebrow">{t['results_tag']}</div>
    <h2>{t['results']}</h2></div><span class="pill">{names[result.band]}</span></div>
    """, unsafe_allow_html=True)

    score_col, chart_col = st.columns([1, 1.15], gap="large")
    with score_col:
        st.markdown(f"""
        <div class="panel" style="min-height:290px;display:flex;flex-direction:column;justify-content:center">
          <div class="panel-label">{t['score']}</div>
          <div style="height:20px"></div>
          <div class="score">{result.score}<span class="score-unit"> / 100</span></div>
          <div style="height:18px"></div><span class="pill">{names[result.band]}</span>
          <p style="color:{c['muted']};line-height:1.8;margin-top:18px">{descriptions[result.band]}</p>
        </div>
        """, unsafe_allow_html=True)
    with chart_col:
        fig = go.Figure(go.Pie(
            values=[result.score, 100-result.score], hole=.78, sort=False,
            marker=dict(colors=[c["accent"], c["line"]]), textinfo="none",
            hoverinfo="skip", direction="clockwise", rotation=270,
        ))
        fig.update_layout(
            height=290, margin=dict(l=5,r=5,t=10,b=10), showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            annotations=[dict(text=f"<b>{result.score}</b><br><span style='font-size:12px'>{t['outof']}</span>",
                              x=.5,y=.5,showarrow=False,font=dict(size=27,color=c["text"]))],
        )
        st.markdown(f'<div class="panel-label">{t["chart"]}</div>', unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(f"### {t['factors']}")
    factor_names = {
        "glucose": t["glucose"], "bmi": t["bmi"], "blood_pressure": t["bp"],
        "family_history": t["family"], "physical_activity": t["activity"],
        "smoking": t["smoking"], "age": t["age"],
    }
    if result.factors:
        factor_cols = st.columns(2)
        for i, factor in enumerate(result.factors):
            with factor_cols[i % 2]:
                st.markdown(f'<div class="tip">{factor_names.get(factor, factor)}</div>', unsafe_allow_html=True)
    else:
        st.info(t["no_factors"])

    st.markdown(f"### {t['guidance']}")
    advice = {
        "glucose": t["glucose_tip"], "bmi": t["bmi_tip"], "blood_pressure": t["bp_tip"],
        "family_history": t["family_tip"], "physical_activity": t["activity_tip"],
        "smoking": t["smoking_tip"], "age": t["age_tip"],
    }
    shown = [advice[k] for k in result.factors if k in advice] or [t["general_tip"]]
    for item in shown:
        st.markdown(f'<div class="tip">{item}</div>', unsafe_allow_html=True)

    st.markdown(f"### {t['professional']}")
    if result.band == "lower":
        st.info(t["general_tip"])
    elif result.band == "moderate":
        st.warning(t["moderate_desc"] + " " + t["general_tip"])
    else:
        st.warning(t["high_desc"] if result.band == "high" else t["very_desc"])

    st.markdown(f'<div class="notice"><b>ⓘ</b> &nbsp;{t["disclaimer"]}<br><br>{t["emergency"]}</div>', unsafe_allow_html=True)
    if st.button(t["back"], use_container_width=True):
        st.session_state.page = "form"
        st.rerun()

st.markdown(f'<div style="text-align:center;color:{c["muted"]};font-size:10px;letter-spacing:1.5px;margin-top:56px;padding-top:20px;border-top:1px solid {c["line"]}">{t["footer"]}</div>', unsafe_allow_html=True)
