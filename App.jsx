import React, { useMemo, useState } from "react";
import {
  Activity, ArrowRight, Check, Cigarette, ClipboardList, FlaskConical,
  Globe2, HeartPulse, Moon, RotateCcw, Sun, Sparkles, Stethoscope,
  Users, X
} from "lucide-react";

const DEMO = {
  age: "42", fasting_glucose: "112", bmi: "27.4", systolic_bp: "132",
  family_history: true, smoking: false, physical_activity: "yes"
};

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

const copy = {
  en: {
    eyebrow:"HEALTH INDICATORS • EDUCATIONAL EXPERIENCE",
    title:"A clearer picture\nstarts with the details.",
    subtitle:"Explore selected health indicators through a simple, guided assessment.",
    patient:"Patient information", optional:"Complete the fields to explore the educational assessment.",
    demo:"Load demo data", demoHint:"Uses a fictional example. No real patient information.",
    clear:"Clear all", age:"Age", glucose:"Fasting blood glucose", bmi:"BMI",
    bp:"Systolic blood pressure", family:"Family history of diabetes",
    smoking:"Does the patient currently smoke?", activity:"Does the patient exercise regularly?",
    yes:"Yes", no:"No", years:"years", analyze:"Analyze indicators",
    analyzing:"Reviewing indicators…", results:"Your overview", score:"Illustrative score",
    lower:"Lower indicator range", middle:"Intermediate indicator range", higher:"Higher indicator range",
    factors:"Factors included", none:"No contributing factors were triggered by these example rules.",
    back:"Edit information", disclaimer:"Educational demonstration only. This is not a diagnosis, medical risk probability, or substitute for a qualified healthcare professional.",
    language:"العربية", ready:"Ready when you are", empty:"Your form is ready",
    emptyText:"No patient information is pre-filled. Enter values yourself or choose demo data.",
    apiError:"The analysis service could not be reached. Check the API URL and try again.",
    glucoseFactor:"Fasting glucose", bmiFactor:"BMI", blood_pressureFactor:"Systolic blood pressure",
    family_historyFactor:"Family history", smokingFactor:"Smoking", physical_activityFactor:"Physical activity",
    ageFactor:"Age", note:"This score comes from a simple illustrative ruleset. It is not clinically validated."
  },
  ar: {
    eyebrow:"مؤشرات صحية • تجربة تعليمية",
    title:"فهم أوضح يبدأ\nمن التفاصيل.",
    subtitle:"استكشف مجموعة من المؤشرات الصحية من خلال تقييم بسيط ومنظم.",
    patient:"بيانات المريض", optional:"أكمل الحقول لاستكشاف التقييم التعليمي.",
    demo:"تحميل بيانات تجريبية", demoHint:"بيانات افتراضية بالكامل وليست لشخص حقيقي.",
    clear:"مسح الكل", age:"العمر", glucose:"سكر الدم الصائم", bmi:"مؤشر كتلة الجسم",
    bp:"ضغط الدم الانقباضي", family:"هل يوجد تاريخ عائلي للسكري؟",
    smoking:"هل المريض مدخن حاليًا؟", activity:"هل يمارس المريض الرياضة بانتظام؟",
    yes:"نعم", no:"لا", years:"سنة", analyze:"تحليل المؤشرات",
    analyzing:"جارٍ مراجعة المؤشرات…", results:"ملخص التقييم", score:"درجة توضيحية",
    lower:"نطاق مؤشرات أقل", middle:"نطاق مؤشرات متوسط", higher:"نطاق مؤشرات أعلى",
    factors:"العوامل المُدرجة", none:"لم تُفعّل قواعد المثال أي عوامل إضافية.",
    back:"تعديل البيانات", disclaimer:"تجربة تعليمية فقط. ليست تشخيصًا أو احتمالًا طبيًا للإصابة ولا بديلًا عن استشارة مختص مؤهل.",
    language:"English", ready:"جاهز عندما تكون مستعدًا", empty:"النموذج جاهز",
    emptyText:"لا توجد بيانات مريض مُدخلة مسبقًا. أدخل البيانات بنفسك أو اختر بيانات تجريبية.",
    apiError:"تعذر الاتصال بخدمة التحليل. راجع رابط API وحاول مرة أخرى.",
    glucoseFactor:"سكر الدم الصائم", bmiFactor:"مؤشر كتلة الجسم", blood_pressureFactor:"ضغط الدم الانقباضي",
    family_historyFactor:"التاريخ العائلي", smokingFactor:"التدخين", physical_activityFactor:"النشاط البدني",
    ageFactor:"العمر", note:"هذه الدرجة ناتجة عن قواعد توضيحية مبسطة وغير معتمدة سريريًا."
  }
};

function Choice({ value, onChange, t }) {
  return <div className="choice-group" role="group">
    {[["yes", true], ["no", false]].map(([label, v]) =>
      <button type="button" key={label} className={`choice ${value === v ? "selected" : ""}`}
        aria-pressed={value === v} onClick={() => onChange(v)}>
        <span className="choice-dot">{value === v && <Check size={14} />}</span>{t[label]}
      </button>
    )}
  </div>;
}

function Field({ label, children, icon: Icon }) {
  return <label className="field"><span className="field-label">{Icon && <Icon size={15} />} {label}</span>{children}</label>;
}

const EMPTY_FORM = {
  age: "", fasting_glucose: "", bmi: "", systolic_bp: "",
  family_history: null, smoking: null, physical_activity: null
};

export default function App() {
  const [lang, setLang] = useState("en");
  const [dark, setDark] = useState(true);
  const [form, setForm] = useState({ ...EMPTY_FORM });
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const t = copy[lang];
  const rtl = lang === "ar";
  const update = (key, value) => setForm(old => ({ ...old, [key]: value }));
  const clear = () => { setForm({ ...EMPTY_FORM }); setResult(null); setError(""); };
  const loadDemo = () => { setForm({ ...DEMO }); setResult(null); setError(""); };
  const complete = useMemo(() => Object.values(form).every(v => v !== "" && v !== null), [form]);

  async function analyze(e) {
    e.preventDefault();
    if (!complete || busy) return;
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`${API_BASE_URL}/api/assess`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...form,
          age: Number(form.age),
          fasting_glucose: Number(form.fasting_glucose),
          bmi: Number(form.bmi),
          systolic_bp: Number(form.systolic_bp)
        })
      });
      if (!response.ok) throw new Error(`API request failed (${response.status})`);
      setResult(await response.json());
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch {
      setError(t.apiError);
    } finally {
      setBusy(false);
    }
  }

  const factorNames = result?.factors?.map(f => t[`${f}Factor`] || f) || [];

  return <div className={`app ${dark ? "dark" : "light"}`} dir={rtl ? "rtl" : "ltr"}>
    <header className="topbar">
      <a className="brand" href="#" onClick={e => { e.preventDefault(); clear(); }}>
        <span className="brand-mark"><HeartPulse size={19} /></span>
        <span>Glyco<span className="brand-accent">Sense</span><small>HEALTH INTELLIGENCE</small></span>
      </a>
      <div className="top-actions">
        <button className="icon-button" type="button" onClick={() => setDark(v => !v)} aria-label="Toggle theme">{dark ? <Sun size={18} /> : <Moon size={18} />}</button>
        <button className="language-button" type="button" onClick={() => setLang(v => v === "en" ? "ar" : "en")}><Globe2 size={16} />{t.language}</button>
      </div>
    </header>

    <main className="main-shell">
      <section className="intro">
        <div className="eyebrow"><span className="pulse-dot" />{t.eyebrow}</div>
        <h1>{t.title.split("\n").map((line, i) => <React.Fragment key={i}>{i > 0 && <br />}{line}</React.Fragment>)}</h1>
        <p>{t.subtitle}</p>
        <div className="trust-line"><span><Sparkles size={14} />{t.ready}</span><span className="separator" /><span>PRIVATE SESSION</span></div>
      </section>

      <section className="workspace">
        <div className="form-panel">
          <div className="panel-heading">
            <div><div className="section-kicker">01 / INPUT</div><h2>{t.patient}</h2><p>{t.optional}</p></div>
            <div className="heading-icon"><ClipboardList size={21} /></div>
          </div>

          <div className="demo-strip">
            <div className="demo-icon"><FlaskConical size={18} /></div>
            <div className="demo-copy"><strong>{t.demo}</strong><span>{t.demoHint}</span></div>
            <button className="demo-button" type="button" onClick={loadDemo}><Sparkles size={15} /><span>{rtl ? "تجربة" : "Try"}</span></button>
          </div>

          <form onSubmit={analyze}>
            <div className="form-section-title"><span>01</span><b>{rtl ? "البيانات الأساسية" : "Core measurements"}</b><i /></div>
            <div className="field-grid">
              <Field label={t.age} icon={Users}><div className="input-wrap"><input type="number" min="18" max="110" placeholder="—" value={form.age} onChange={e => update("age", e.target.value)} required /><span>{t.years}</span></div></Field>
              <Field label={t.glucose} icon={Activity}><div className="input-wrap"><input type="number" min="40" max="500" step="0.1" placeholder="—" value={form.fasting_glucose} onChange={e => update("fasting_glucose", e.target.value)} required /><span>mg/dL</span></div></Field>
              <Field label={t.bmi} icon={HeartPulse}><div className="input-wrap"><input type="number" min="10" max="80" step="0.1" placeholder="—" value={form.bmi} onChange={e => update("bmi", e.target.value)} required /><span>kg/m²</span></div></Field>
              <Field label={t.bp} icon={Activity}><div className="input-wrap"><input type="number" min="60" max="260" placeholder="—" value={form.systolic_bp} onChange={e => update("systolic_bp", e.target.value)} required /><span>mmHg</span></div></Field>
            </div>

            <div className="form-section-title second"><span>02</span><b>{rtl ? "العادات والتاريخ الصحي" : "Lifestyle & history"}</b><i /></div>
            <div className="question-list">
              <div className="question-row"><div className="question-icon"><Users size={18} /></div><div className="question-text"><strong>{t.family}</strong><small>{rtl ? "معلومات سياقية فقط" : "Contextual information"}</small></div><Choice value={form.family_history} onChange={v => update("family_history", v)} t={t} /></div>
              <div className="question-row"><div className="question-icon"><Cigarette size={18} /></div><div className="question-text"><strong>{t.smoking}</strong><small>{rtl ? "اختر إجابة واحدة" : "Choose one answer"}</small></div><Choice value={form.smoking} onChange={v => update("smoking", v)} t={t} /></div>
              <div className="question-row"><div className="question-icon"><Activity size={18} /></div><div className="question-text"><strong>{t.activity}</strong><small>{rtl ? "اختر إجابة واحدة" : "Choose one answer"}</small></div><Choice value={form.physical_activity === "yes" ? true : form.physical_activity === "no" ? false : null} onChange={v => update("physical_activity", v ? "yes" : "no")} t={t} /></div>
            </div>

            {error && <div className="error-message"><X size={16} />{error}</div>}
            <div className="form-actions">
              <button className="primary-button" type="submit" disabled={!complete || busy}>
                {busy ? <><span className="spinner" />{t.analyzing}</> : <>{t.analyze}<ArrowRight size={17} /></>}
              </button>
              <button className="clear-button" type="button" onClick={clear}><RotateCcw size={15} />{t.clear}</button>
            </div>
          </form>
        </div>

        <aside className="insight-panel">
          {result ? <div className="result-content animate-in">
            <div className="section-kicker">02 / OVERVIEW</div><h2>{t.results}</h2>
            <div className="score-card">
              <span className="score-label">{t.score}</span>
              <div className="score-number">{result.score}<small>/100</small></div>
              <div className={`band-pill ${result.band}`}>{t[result.band]}</div>
              <p>{t.note}</p>
            </div>
            <h3>{t.factors}</h3>
            {factorNames.length ? <div className="factor-list">{factorNames.map((f, i) => <div className="factor-item" key={i}><span className="factor-check"><Check size={13} /></span>{f}</div>)}</div> : <p className="empty-factors">{t.none}</p>}
            <button className="secondary-button" type="button" onClick={() => setResult(null)}>{t.back}<ArrowRight size={16} /></button>
          </div> : <div className="empty-state">
            <div className="empty-illustration"><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="empty-core"><Stethoscope size={31} /></div><span className="float-dot dot-a" /><span className="float-dot dot-b" /><span className="float-dot dot-c" /></div>
            <div className="section-kicker">GLYCOSENSE / READY</div><h2>{t.empty}</h2><p>{t.emptyText}</p>
            <div className="empty-meta"><span className="live-dot" />{rtl ? "في انتظار إدخال البيانات" : "Awaiting your input"}</div>
          </div>}
          <div className="disclaimer"><span>i</span><p>{t.disclaimer}</p></div>
        </aside>
      </section>
      <footer><span>© 2026 GlycoSense</span><span>EDUCATIONAL DEMONSTRATION · NOT A MEDICAL DEVICE</span></footer>
    </main>
  </div>;
}
