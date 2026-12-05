"""
Resume Parser and NLP Analysis Utilities
Extracts text from PDF, DOCX, and TXT files, and analyzes keyword matches
including negation detection and competency mapping.
"""

import io
import re
from typing import BinaryIO, Union
from main import (
    detect_negations,
    extract_competencies,
    normalize_text,
    stem_phrase,
    stemmer,
    match_competency_in_resume,
    TECH_ALIASES
)


def extract_text_from_file(file_source: Union[str, BinaryIO], filename: str) -> str:
    """Extract text from PDF, DOCX, or plain text file."""
    filename_lower = filename.lower()

    if filename_lower.endswith(".pdf"):
        try:
            try:
                import pypdf
                reader = pypdf.PdfReader(file_source)
            except ImportError:
                import PyPDF2 as pypdf
                reader = pypdf.PdfReader(file_source)

            text_pages = []
            for page in reader.pages:
                try:
                    extracted = page.extract_text()
                    if extracted:
                        text_pages.append(extracted)
                except Exception:
                    continue
            return "\n".join(text_pages).strip()
        except ImportError:
            raise RuntimeError("PDF parsing requires the 'pypdf' package. Please run: pip install pypdf")
        except Exception as e:
            raise RuntimeError(f"Error extracting text from PDF '{filename}': {e}")

    elif filename_lower.endswith(".docx"):
        import docx

        doc = docx.Document(file_source)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs).strip()

    else:
        # Plain text / Markdown / unknown
        if isinstance(file_source, str):
            with open(file_source, "rb") as f:
                content = f.read()
        else:
            content = file_source.read()

        for encoding in ["utf-8", "utf-16", "cp1252", "latin-1"]:
            try:
                return content.decode(encoding).strip()
            except UnicodeDecodeError:
                continue
        return content.decode("utf-8", errors="ignore").strip()


def analyze_keyword_matches(job_desc: str, resume_text: str, top_n: int = 15) -> dict:
    """
    Find matched, missing, and explicitly negated competencies between job description
    and candidate resume using morphological stemming and technology thesaurus.
    """
    job_competencies = extract_competencies(job_desc)
    resume_norm = normalize_text(resume_text)
    resume_stemmed_norm = stem_phrase(resume_text)

    cand_tokens = set(re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]{1,25}\b", resume_norm))
    cand_stemmed_tokens = {stemmer.stem(t) for t in cand_tokens}
    negated_set = detect_negations(resume_text)

    matched = []
    missing = []
    negated = []

    for comp in job_competencies:
        comp_stemmed = stem_phrase(comp)
        is_negated = (
            comp in negated_set or
            comp_stemmed in negated_set or
            any(neg in comp for neg in negated_set if len(neg) > 2)
        )

        if is_negated:
            negated.append(comp)
        elif match_competency_in_resume(comp, resume_norm, resume_stemmed_norm, cand_tokens, cand_stemmed_tokens):
            matched.append(comp)
        else:
            missing.append(comp)

    total = max(1, len(job_competencies))
    skill_coverage = len(matched) / total

    return {
        "matched": matched[:top_n],
        "missing": missing[:top_n],
        "negated": negated[:top_n],
        "total_job_competencies": len(job_competencies),
        "matched_count": len(matched),
        "negated_count": len(negated),
        "skill_score_percent": f"{skill_coverage * 100:.1f}%",
        "skills_ratio": f"{len(matched)} of {len(job_competencies)} skills found"
    }


# ============================================================================
# Genuine CV / Resume Validation Engine
# ============================================================================

CV_EXPERIENCE_KEYWORDS = [
    r"\bexperience\b", r"\bemployment\b", r"\bwork history\b", r"\bprofessional background\b",
    r"\bcareer\b", r"\bjob history\b", r"\broles?\b", r"\bresponsibilit(y|ies)\b",
    r"خبر[ةه]", r"الخبرات", r"سجل العمل", r"العمل السابق", r"الوظائف", r"المسؤوليات"
]

CV_EDUCATION_KEYWORDS = [
    r"\beducation\b", r"\buniversity\b", r"\bcollege\b", r"\bdegree\b", r"\bbachelor\b",
    r"\bmaster\b", r"\bphd\b", r"\bdiploma\b", r"\bgraduat(e|ed|ion)\b", r"\bfaculty\b",
    r"تعليم", r"المؤهل", r"المؤهلات", r"جامع[ةه]", r"كلي[ةه]", r"بكالوريوس", r"ماجستير",
    r"دكتوراه", r"شهادة", r"دبلوم", r"دراسة"
]

CV_SKILLS_KEYWORDS = [
    r"\bskills?\b", r"\bcompetenc(y|ies)\b", r"\bproficienc(y|ies)\b", r"\btechnolog(y|ies)\b",
    r"\btools?\b", r"\bframeworks?\b", r"\bprogramming\b", r"\bstack\b",
    r"مهار[ةات]", r"المهارات", r"كفاء[ةات]", r"الأدوات", r"تقنيات", r"لغات البرمجة"
]

CV_PROJECT_KEYWORDS = [
    r"\bprojects?\b", r"\bsummary\b", r"\bprofile\b", r"\bobjective\b", r"\bportfolio\b",
    r"\bcertificat(e|ion|ions)\b", r"\bachievements?\b",
    r"مشاريع", r"مشروع", r"نبذ[ةه]", r"ملخص", r"إنجازات", r"شهادات", r"الهدف المهني"
]

INVOICE_BILL_PATTERNS = [
    r"\binvoice\b", r"\bbill to\b", r"\bamount due\b", r"\bsubtotal\b", r"\bunit price\b",
    r"\bvat number\b", r"\bpurchase order\b", r"\btax invoice\b",
    r"فاتور[ةه]", r"إيصال", r"المبلغ المستحق", r"سند قبض"
]


def is_valid_resume(text: str) -> tuple[bool, str, dict]:
    """
    Validate whether the given document text represents a genuine candidate Resume / CV.
    Returns:
        (is_valid: bool, reason: str, details: dict)
    """
    if not text or not text.strip():
        return (
            False,
            "الملف فارغ أو لا يحتوي على نصوص قابلة للقراءة (File contains no readable text).",
            {"score": 0, "reason": "empty"}
        )

    clean_text = text.strip()
    words = clean_text.split()
    word_count = len(words)

    if word_count < 12:
        return (
            False,
            f"محتوى الملف قصير جداً ({word_count} كلمة فقط) ولا يستوفي هيكل السيرة الذاتية (Content is too short to be a valid CV).",
            {"score": 0, "word_count": word_count, "reason": "too_short"}
        )

    text_lower = clean_text.lower()

    # Reject obvious non-resume documents like invoices / receipts
    invoice_matches = [p for p in INVOICE_BILL_PATTERNS if re.search(p, text_lower)]
    if len(invoice_matches) >= 2 and not any(re.search(p, text_lower) for p in CV_EXPERIENCE_KEYWORDS):
        return (
            False,
            "الملف يبدو كفاتورة أو مستند تجاري/مالي وليس سيرة ذاتية (Detected Invoice or Financial Receipt document).",
            {"score": 0, "detected_type": "invoice", "reason": "invoice_detected"}
        )

    # Detect presence of core CV sections
    has_experience = any(re.search(p, text_lower) for p in CV_EXPERIENCE_KEYWORDS)
    has_education = any(re.search(p, text_lower) for p in CV_EDUCATION_KEYWORDS)
    has_skills = any(re.search(p, text_lower) for p in CV_SKILLS_KEYWORDS)
    has_projects = any(re.search(p, text_lower) for p in CV_PROJECT_KEYWORDS)

    # Detect contact details
    has_email = bool(re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", clean_text))
    has_phone = bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,5}", clean_text))
    has_links = bool(re.search(r"(linkedin\.com|github\.com|portfolio|gitlab\.com)", text_lower))
    has_contact = has_email or has_phone or has_links

    # Scoring indicators
    sections_found = []
    score = 0
    if has_experience:
        score += 2
        sections_found.append("Experience/الخبرات")
    if has_education:
        score += 2
        sections_found.append("Education/التعليم")
    if has_skills:
        score += 2
        sections_found.append("Skills/المهارات")
    if has_projects:
        score += 1
        sections_found.append("Projects/المشاريع")
    if has_contact:
        score += 1

    # Check for cross-major professional job title / skill keywords
    tech_keywords = [
        "python", "sql", "react", "docker", "spark", "kafka", "aws", "cloud",
        "developer", "engineer", "designer", "architect", "analyst", "manager",
        "backend", "frontend", "fullstack", "machine learning", "data", "software",
        "accountant", "finance", "financial", "audit", "marketing", "sales", "seo",
        "nurse", "clinical", "patient", "doctor", "medical", "pharmacist", "healthcare",
        "civil", "mechanical", "electrical", "autocad", "revit", "lawyer", "legal",
        "compliance", "teacher", "instructor", "curriculum", "hr", "recruitment"
    ]
    tech_hits = sum(1 for k in tech_keywords if k in text_lower)
    if tech_hits >= 2:
        score += 1

    details = {
        "word_count": word_count,
        "score": score,
        "has_experience": has_experience,
        "has_education": has_education,
        "has_skills": has_skills,
        "has_projects": has_projects,
        "has_contact": has_contact,
        "sections_found": sections_found
    }

    # Validation condition:
    # Must meet reasonable CV density
    is_valid = (
        score >= 3 or
        (len([s for s in [has_experience, has_education, has_skills] if s]) >= 2) or
        (has_contact and (has_experience or has_skills) and word_count >= 20) or
        (has_experience and tech_hits >= 1 and word_count >= 20) or
        (has_skills and tech_hits >= 2 and word_count >= 20)
    )

    if not is_valid:
        missing_sections = []
        if not has_experience:
            missing_sections.append("الخبرات المهنية (Experience)")
        if not has_education:
            missing_sections.append("التعليم والمؤهلات (Education)")
        if not has_skills:
            missing_sections.append("المهارات التقنية (Skills)")

        missing_str = "، ".join(missing_sections[:2])
        return (
            False,
            f"الملف لا يستوفي هيكل السيرة الذاتية (يفتقر إلى: {missing_str}).",
            details
        )

    return (True, "تم التحقق من هيكل السيرة الذاتية بنجاح.", details)


# ============================================================================
# In-Depth CV Gap Analysis & Actionable Recommendations Engine
# ============================================================================

def audit_cv_and_identify_gaps(cv_text: str, job_desc: str = "") -> dict:
    """
    Perform comprehensive dual analysis on a candidate CV:
    1. Structural & ATS Quality Audit (Sections, Contact Info, Quantifiable Metrics).
    2. Target Job Alignment (Matched skills, Missing required competencies, Negated skills).
    3. Actionable Improvement Plan (Exact changes required to qualify).
    """
    clean_text = (cv_text or "").strip()
    text_lower = clean_text.lower()
    words = clean_text.split()
    word_count = len(words)

    # 1. Structural Elements Detection
    has_email = bool(re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", clean_text))
    has_phone = bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,5}", clean_text))
    has_linkedin_github = bool(re.search(r"(linkedin\.com|github\.com|portfolio|gitlab\.com)", text_lower))
    has_summary = any(re.search(p, text_lower) for p in [r"\bsummary\b", r"\bprofile\b", r"\bobjective\b", r"\babout me\b", r"ملخص", r"نبذ[ةه]", r"الهدف المهني"])
    has_experience = any(re.search(p, text_lower) for p in CV_EXPERIENCE_KEYWORDS)
    has_education = any(re.search(p, text_lower) for p in CV_EDUCATION_KEYWORDS)
    has_skills = any(re.search(p, text_lower) for p in CV_SKILLS_KEYWORDS)
    has_projects = any(re.search(p, text_lower) for p in [r"\bprojects?\b", r"مشاريع", r"مشروع", r"portfolio"])
    has_certifications = any(re.search(p, text_lower) for p in [r"\bcertificat(e|ion|ions)\b", r"\bcertified\b", r"شهادات", r"شهادة", r"دورات"])
    has_metrics = bool(re.search(r"(\b\d+%\b|\$\d+|\b\d+\s*(users|clients|projects|million|k|tb|gb|queries)\b|\b\d+\s*(سنة|سنوات|مستخدم|مشروع)\b)", text_lower))

    # Calculate structural completeness score (0-100%)
    structural_items = [
        ("بيانات التواصل (Email & Phone)", has_email and has_phone),
        ("روابط مهنية (LinkedIn / GitHub)", has_linkedin_github),
        ("الملخص المهني (Professional Summary)", has_summary),
        ("سجل الخبرات المهنية (Work Experience)", has_experience),
        ("المهارات التقنية (Skills & Tools)", has_skills),
        ("التعليم والمؤهلات (Education)", has_education),
        ("المشاريع العملية (Projects / Portfolio)", has_projects),
        ("إنجازات مقاسة بأرقام (Quantifiable Metrics/KPIs)", has_metrics),
    ]
    struct_found = [label for label, exists in structural_items if exists]
    struct_missing = [label for label, exists in structural_items if not exists]
    structural_score = int((len(struct_found) / len(structural_items)) * 100)

    # 2. Target Job Alignment
    job_alignment = None
    if job_desc and job_desc.strip():
        kw_analysis = analyze_keyword_matches(job_desc, clean_text, top_n=20)
        job_alignment = {
            "matched_skills": kw_analysis.get("matched", []),
            "missing_skills": kw_analysis.get("missing", []),
            "negated_skills": kw_analysis.get("negated", []),
            "total_job_competencies": kw_analysis.get("total_job_competencies", 0),
            "skill_score_percent": kw_analysis.get("skill_score_percent", "0%"),
            "skills_ratio": kw_analysis.get("skills_ratio", "")
        }

    # 3. Actionable Recommendations List
    actionable_steps = []
    if job_alignment and job_alignment["missing_skills"]:
        missing_top = ", ".join(job_alignment["missing_skills"][:5])
        actionable_steps.append(f"إضافة المهارات الأساسية المطلوبة للوظيفة: {missing_top}.")
    if job_alignment and job_alignment["negated_skills"]:
        neg_top = ", ".join(job_alignment["negated_skills"][:3])
        actionable_steps.append(f"تعديل العبارات السلبية أو المقيدة المتعلقة بـ ({neg_top}) لتجنب استبعادك في الفرز الآلي.")
    if not has_summary:
        actionable_steps.append("كتابة ملخص مهني احترافي (Professional Summary) في بداية الـ CV من 3-4 أسطر يبرز تخصصك وسنوات خبرتك.")
    if not has_projects:
        actionable_steps.append("إضافة قسم للمشاريع أو الإنجازات العملية (Projects / Portfolio) مع توضيح الأدوات والنتائج.")
    if not has_metrics:
        actionable_steps.append("تعزيز قسم الخبرات بنتائج وأرقام مقاسة (مثل: تحسين الأداء بنسبة 25%، معالجة 10 آلاف معاملة) لاجتياز فحص الـ ATS.")
    if not (has_email and has_phone):
        actionable_steps.append("التأكد من وضوح بيانات التواصل (البريد الإلكتروني المهني ورقم الهاتف والمدينة).")

    return {
        "word_count": word_count,
        "structural_score": structural_score,
        "struct_found": struct_found,
        "struct_missing": struct_missing,
        "job_alignment": job_alignment,
        "actionable_steps": actionable_steps,
        "has_experience": has_experience,
        "has_education": has_education,
        "has_skills": has_skills,
        "has_projects": has_projects,
        "has_summary": has_summary,
        "has_contact": (has_email and has_phone)
    }


def generate_gap_analysis_markdown(audit: dict, language: str = "ar") -> str:
    """Format the CV gap analysis into clear, human-readable markdown."""
    is_ar = language.startswith("ar")
    job = audit.get("job_alignment")
    struct_missing = audit.get("struct_missing", [])
    actionable = audit.get("actionable_steps", [])

    if is_ar:
        lines = ["### تحليل السيرة الذاتية وتحديد النواقص والمطلوب\n"]

        # Job requirements gap
        if job:
            matched = ", ".join(job["matched_skills"]) or "لا توجد مهارات مطابقة واضحة"
            missing = ", ".join(job["missing_skills"]) or "لا توجد نواقص في المهارات الأساسية"
            negated = ", ".join(job["negated_skills"]) if job.get("negated_skills") else None

            lines.append(f"**تطابق المهارات مع الوظيفة**: {job.get('skills_ratio', '')} ({job.get('skill_score_percent', '')})")
            lines.append(f"- **المهارات المتوفرة المطابقة**: {matched}")
            lines.append(f"- **المهارات والتقنيات الناقصة للوظيفة**: {missing}")
            if negated:
                lines.append(f"- **مهارات منفية أو مذكورة سلبياً**: {negated}")
            lines.append("")

        # Structural audit
        lines.append(f"**اكتمال هيكل السيرة الذاتية (ATS Audit)**: {audit.get('structural_score', 0)}%")
        if struct_missing:
            lines.append("- **عناصر مفقودة في السيرة الذاتية**:")
            for item in struct_missing:
                lines.append(f"  - {item}")
        else:
            lines.append("- **هيكل السيرة الذاتية مكتمل** ويشمل الأقسام الرئيسية (التواصل، الملخص، الخبرات، التعليم، المهارات، المشاريع).")
        lines.append("")

        # Actionable plan
        lines.append("**الخطوات المطلوبة لتحسين السيرة الذاتية والتأهل للوظيفة**")
        if actionable:
            for idx, step in enumerate(actionable, start=1):
                lines.append(f"{idx}. {step}")
        else:
            lines.append("1. السيرة الذاتية مكتملة وجاهزة للتقديم.")

        return "\n".join(lines)
    else:
        # English report
        lines = ["### Resume Gap Analysis and Action Plan\n"]

        if job:
            matched = ", ".join(job["matched_skills"]) or "None detected"
            missing = ", ".join(job["missing_skills"]) or "None"
            negated = ", ".join(job["negated_skills"]) if job.get("negated_skills") else None

            lines.append(f"**Job Skill Alignment**: {job.get('skills_ratio', '')} ({job.get('skill_score_percent', '')})")
            lines.append(f"- **Matched Competencies**: {matched}")
            lines.append(f"- **Missing Job Requirements**: {missing}")
            if negated:
                lines.append(f"- **Negated Competencies**: {negated}")
            lines.append("")

        lines.append(f"**CV Structural Completeness**: {audit.get('structural_score', 0)}%")
        if struct_missing:
            lines.append("- **Missing ATS Sections**:")
            for item in struct_missing:
                lines.append(f"  - {item}")
        else:
            lines.append("- **Structural completeness**: All standard ATS sections are present.")
        lines.append("")

        lines.append("**Required Steps for Full Qualification**")
        if actionable:
            for idx, step in enumerate(actionable, start=1):
                lines.append(f"{idx}. {step}")
        else:
            lines.append("1. Your resume meets all specified criteria and is ready for submission.")

        return "\n".join(lines)

