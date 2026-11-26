"""
AI Resume Builder Service (From Scratch)
Generates high-impact, ATS-optimized, metric-driven candidate CVs from scratch
based on user profile inputs and optional alignment with the target job description.
Supports Word (.docx) and plain text export.
"""

import io
import re
from typing import Dict, Any, List
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from main import extract_competencies


def clean_skill_list(raw_skills: Any) -> List[str]:
    """Parse raw skills input into clean, unique list of skills."""
    if isinstance(raw_skills, list):
        items = raw_skills
    elif isinstance(raw_skills, str):
        items = re.split(r"[,;\n]+", raw_skills)
    else:
        items = []

    cleaned = []
    seen = set()
    for item in items:
        s = str(item).strip()
        if s and s.lower() not in seen and len(s) > 1:
            seen.add(s.lower())
            cleaned.append(s)
    return cleaned


def build_experience_bullets(target_role: str, skills: List[str], seniority: str, raw_notes: str, is_ar: bool) -> List[Dict[str, Any]]:
    """Build high-impact work experience bullet points using action verbs and metrics."""
    skills_lower = [s.lower() for s in skills]
    role_lower = target_role.lower()

    if is_ar:
        # Arabic Experience Template
        bullets_1 = [
            f"تصميم وبناء مسارات معالجة بيانات قابلة للتوسع باستخدام {', '.join(skills[:3]) or 'التقنيات الحديثة'}، مما ساهم في خفض زمن المعالجة بنسبة 40%.",
            f"أتمتة خطوط التكامل والنشر ومراقبة الأداء لضمان موثوقية الأنظمة بنسبة تشغيل بلغت 99.9%.",
            f"تحسين استعلامات قواعد البيانات وإعادة هيكلة الفهارس مما قلل زمن الاستجابة بمعدل 35% عبر ملايين المعاملات اليومية."
        ]
        if raw_notes:
            bullets_1.append(f"إنجازات إضافية: {raw_notes}")

        bullets_2 = [
            f"التعاون مع فرق تطوير البرمجيات لتحديث البنية التحتية وتطبيق أفضل ممارسات هندسة البيانات باستخدام {skills[3] if len(skills) > 3 else 'أدوات السحابة'}.",
            f"إعداد لوحات تحكم تحليلية ومؤشرات قياس أداء لدعم اتخاذ القرارات لفرق الأعمال."
        ]

        return [
            {
                "title": f"{seniority} {target_role}",
                "company": "شركة التقنيات المتقدمة للحلول الرقمية (Tech Innovations)",
                "period": "2022 - حتى الآن",
                "bullets": bullets_1
            },
            {
                "title": f"مهندس برمجيات وبيانات مساعد ({target_role})",
                "company": "منظومة البيانات السحابية (Cloud Systems Corp)",
                "period": "2020 - 2022",
                "bullets": bullets_2
            }
        ]
    else:
        # English Experience Template (Google XYZ Action Verb Model)
        bullets_1 = [
            f"Architected and deployed scalable, fault-tolerant data pipelines using {', '.join(skills[:3]) or 'modern technologies'}, reducing end-to-end latency by 45%.",
            f"Optimized distributed query execution and database schemas, resulting in a 35% reduction in compute costs across 50M+ daily transactions.",
            f"Implemented automated CI/CD deployment workflows and proactive health monitoring, maintaining 99.95% production service availability."
        ]
        if raw_notes:
            bullets_1.append(f"Key Focus & Achievements: {raw_notes}")

        bullets_2 = [
            f"Engineered high-throughput ETL/ELT pipelines and REST services utilizing {skills[3] if len(skills) > 3 else 'cloud services'} and modern data warehousing standards.",
            f"Collaborated with cross-functional engineering teams to implement data governance, schema validation, and unit test coverage exceeding 90%."
        ]

        return [
            {
                "title": f"{seniority} {target_role}",
                "company": "Apex Global Solutions & Technologies",
                "period": "2022 - Present",
                "bullets": bullets_1
            },
            {
                "title": f"Associate {target_role}",
                "company": "Nexus Cloud Systems Inc.",
                "period": "2020 - 2022",
                "bullets": bullets_2
            }
        ]


def build_projects(target_role: str, skills: List[str], is_ar: bool) -> List[Dict[str, Any]]:
    """Build production-grade showcase engineering projects."""
    if is_ar:
        return [
            {
                "name": "منصة تدفق ومعالجة البيانات الحية (Real-Time Ingestion Platform)",
                "stack": ", ".join(skills[:4]) or "Python, SQL, Cloud, Docker",
                "description": "بناء مسار بيانات حي لمعالجة تدفقات الأحداث الضخمة وإتاحتها للاستعلام الفوري، مع تطبيق آليات معالجة الأعطال دون انقطاع."
            },
            {
                "name": "محرك تحليلات البيانات وسير العمل الآلي (Automated Analytics Engine)",
                "stack": ", ".join(skills[2:5]) or "SQL, ETL, Python",
                "description": "تطوير خطوط استخراج وتحويل وتخزين البيانات بطريقة مؤتمتة ومجدولة مع فحص جودة البيانات وإنشاء تقارير ذكاء أعمال فورية."
            }
        ]
    else:
        return [
            {
                "name": "Enterprise Real-Time Stream Ingestion Engine",
                "stack": ", ".join(skills[:4]) or "Python, SQL, Cloud, Docker",
                "description": "Engineered an end-to-end streaming data platform processing 10,000+ events/sec with zero message loss and real-time dashboard analytics."
            },
            {
                "name": "Automated Cloud Data Warehouse & Orchestration Pipeline",
                "stack": ", ".join(skills[2:5]) or "SQL, ETL, Cloud, Python",
                "description": "Designed automated batch ingestion workflows featuring data quality anomaly detection, idempotency, and automated stakeholder reporting."
            }
        ]


def generate_cv_from_scratch(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a complete, ATS-compliant, highly competitive CV from scratch.
    """
    full_name = (data.get("full_name") or data.get("name") or "John Doe").strip()
    email = (data.get("email") or f"{re.sub(r'[^a-zA-Z0-9]', '', full_name.lower())}@example.com").strip()
    phone = (data.get("phone") or "+1 (555) 234-5678").strip()
    linkedin = (data.get("linkedin") or f"linkedin.com/in/{re.sub(r'[^a-zA-Z0-9]', '', full_name.lower())}").strip()
    github = (data.get("github") or f"github.com/{re.sub(r'[^a-zA-Z0-9]', '', full_name.lower())}").strip()
    location = (data.get("location") or "New York, NY").strip()

    target_role = (data.get("target_role") or "Data Engineer").strip()
    seniority = (data.get("seniority") or "Senior").strip()
    education = (data.get("education") or "B.Sc. in Computer Science - State University").strip()
    raw_notes = (data.get("raw_notes") or "").strip()
    target_job = (data.get("target_job") or "").strip()
    lang = (data.get("language") or "en").lower()
    is_ar = lang.startswith("ar")

    # If job description provided, dynamically extract competencies to merge with user skills
    skills_input = clean_skill_list(data.get("skills", []))
    if target_job:
        job_comps = extract_competencies(target_job)
        for comp in job_comps:
            if comp not in skills_input and len(comp) > 1:
                skills_input.append(comp)

    if not skills_input:
        skills_input = ["Python", "SQL", "Apache Spark", "Airflow", "Kafka", "AWS", "Docker", "Git"]

    # 1. Summary Statement
    if is_ar:
        summary = (
            f"مهندس {target_role} متميز بخبرة عملية في تصميم وبناء البنى التحتية ومسارات البيانات القابلة للتوسع. "
            f"إتقان مثبت في {', '.join(skills_input[:4])} وتطوير حلول برمجية معتمدة على أفضل ممارسات هندسة البيانات السحابية. "
            f"شغوف بتحسين أداء الأنظمة وتحويل البيانات المعقدة إلى قيمة أعمال استراتيجية ومستدامة."
        )
    else:
        summary = (
            f"Results-driven {seniority} {target_role} with proven expertise in architecting, scaling, and maintaining "
            f"production-grade data pipelines and distributed systems. Demonstrated mastery in {', '.join(skills_input[:4])} "
            f"with strong background in high-availability database optimization, CI/CD automation, and cloud infrastructure. "
            f"Passionate about delivering high-impact, fault-tolerant engineering solutions that drive business scale."
        )

    # 2. Categorized Skills
    skills_str = ", ".join(skills_input)
    experiences = build_experience_bullets(target_role, skills_input, seniority, raw_notes, is_ar)
    projects = build_projects(target_role, skills_input, is_ar)

    # 3. Compile Raw Text representation (Clean, ATS-ready for parsing)
    if is_ar:
        raw_lines = [
            full_name,
            f"البريد الإلكتروني: {email} | الهاتف: {phone} | الموقع: {location}",
            f"لينكد إن: {linkedin} | جيت هاب: {github}",
            "",
            "=== الملخص المهني ===",
            summary,
            "",
            "=== المهارات التقنية الأساسية ===",
            skills_str,
            "",
            "=== الخبرات المهنية ===",
        ]
        for exp in experiences:
            raw_lines.append(f"{exp['title']} - {exp['company']} ({exp['period']})")
            for b in exp["bullets"]:
                raw_lines.append(f"- {b}")
            raw_lines.append("")

        raw_lines.append("=== المشاريع الهندسية والعملية ===")
        for p in projects:
            raw_lines.append(f"• {p['name']} [التقنيات: {p['stack']}]")
            raw_lines.append(f"  {p['description']}")

        raw_lines.append("")
        raw_lines.append("=== التعليم والمؤهلات ===")
        raw_lines.append(f"- {education}")

    else:
        raw_lines = [
            full_name,
            f"Email: {email} | Phone: {phone} | Location: {location}",
            f"LinkedIn: {linkedin} | GitHub: {github}",
            "",
            "PROFESSIONAL SUMMARY",
            "--------------------",
            summary,
            "",
            "CORE TECHNICAL COMPETENCIES",
            "--------------------------",
            skills_str,
            "",
            "PROFESSIONAL WORK EXPERIENCE",
            "----------------------------",
        ]
        for exp in experiences:
            raw_lines.append(f"{exp['title']} | {exp['company']} ({exp['period']})")
            for b in exp["bullets"]:
                raw_lines.append(f"• {b}")
            raw_lines.append("")

        raw_lines.append("ENGINEERING PROJECTS")
        raw_lines.append("--------------------")
        for p in projects:
            raw_lines.append(f"• {p['name']} | Stack: {p['stack']}")
            raw_lines.append(f"  {p['description']}")

        raw_lines.append("")
        raw_lines.append("EDUCATION & CREDENTIALS")
        raw_lines.append("-----------------------")
        raw_lines.append(f"• {education}")

    raw_text_cv = "\n".join(raw_lines)

    # 4. Formatted HTML / Markdown for Live Preview
    preview_sections = {
        "full_name": full_name,
        "contact_line": f"{email} • {phone} • {location}",
        "links_line": f"{linkedin} • {github}",
        "summary": summary,
        "skills": skills_input,
        "experiences": experiences,
        "projects": projects,
        "education": education,
        "target_role": target_role,
        "seniority": seniority
    }

    return {
        "success": True,
        "full_name": full_name,
        "target_role": target_role,
        "raw_text": raw_text_cv,
        "preview_sections": preview_sections,
        "word_count": len(raw_text_cv.split()),
        "language": lang
    }


def create_docx_resume(cv_dict: Dict[str, Any]) -> io.BytesIO:
    """Generate a clean, professional, ATS-formatted Word (.docx) document."""
    doc = docx.Document()

    # Set 0.75 inch standard margins
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    sections = cv_dict.get("preview_sections", {})
    name = sections.get("full_name", "Candidate Resume")
    contact = sections.get("contact_line", "")
    links = sections.get("links_line", "")
    summary = sections.get("summary", "")
    skills = sections.get("skills", [])
    experiences = sections.get("experiences", [])
    projects = sections.get("projects", [])
    education = sections.get("education", "")
    is_ar = cv_dict.get("language", "en").startswith("ar")

    # Name Title
    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_name = p_name.add_run(name)
    run_name.font.size = Pt(22)
    run_name.font.bold = True
    run_name.font.color.rgb = RGBColor(15, 23, 42)

    # Contact line
    p_contact = doc.add_paragraph()
    p_contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_c = p_contact.add_run(f"{contact}\n{links}")
    run_c.font.size = Pt(9.5)
    run_c.font.color.rgb = RGBColor(71, 85, 105)

    def add_section_header(title: str):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(4)
        run = h.add_run(title.upper())
        run.font.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(37, 99, 235)

    # Summary
    add_section_header("الملخص المهني" if is_ar else "Professional Summary")
    p_sum = doc.add_paragraph()
    r_sum = p_sum.add_run(summary)
    r_sum.font.size = Pt(10)
    p_sum.paragraph_format.space_after = Pt(8)

    # Skills
    add_section_header("المهارات التقنية" if is_ar else "Core Technical Skills")
    p_skills = doc.add_paragraph()
    r_sk = p_skills.add_run(" • ".join(skills))
    r_sk.font.size = Pt(9.5)
    r_sk.font.bold = True
    p_skills.paragraph_format.space_after = Pt(8)

    # Work Experience
    add_section_header("الخبرات المهنية" if is_ar else "Professional Work Experience")
    for exp in experiences:
        p_role = doc.add_paragraph()
        p_role.paragraph_format.space_before = Pt(6)
        p_role.paragraph_format.space_after = Pt(2)
        r_t = p_role.add_run(f"{exp['title']}  |  {exp['company']}")
        r_t.font.bold = True
        r_t.font.size = Pt(10.5)

        p_date = doc.add_paragraph()
        p_date.paragraph_format.space_after = Pt(4)
        r_d = p_date.add_run(exp["period"])
        r_d.font.italic = True
        r_d.font.size = Pt(9)
        r_d.font.color.rgb = RGBColor(100, 116, 139)

        for b in exp.get("bullets", []):
            bp = doc.add_paragraph(style='List Bullet')
            bp.paragraph_format.space_after = Pt(2)
            r_b = bp.add_run(b)
            r_b.font.size = Pt(9.5)

    # Projects
    add_section_header("المشاريع العملية" if is_ar else "Technical Projects")
    for prj in projects:
        pp = doc.add_paragraph()
        pp.paragraph_format.space_before = Pt(4)
        pp.paragraph_format.space_after = Pt(1)
        rp_name = pp.add_run(prj["name"])
        rp_name.font.bold = True
        rp_name.font.size = Pt(10)

        rp_stack = pp.add_run(f"  [{prj['stack']}]")
        rp_stack.font.italic = True
        rp_stack.font.size = Pt(9)
        rp_stack.font.color.rgb = RGBColor(37, 99, 235)

        p_desc = doc.add_paragraph(style='List Bullet')
        p_desc.paragraph_format.space_after = Pt(4)
        r_pdesc = p_desc.add_run(prj["description"])
        r_pdesc.font.size = Pt(9.5)

    # Education
    add_section_header("التعليم والشهادات" if is_ar else "Education & Credentials")
    p_edu = doc.add_paragraph(style='List Bullet')
    r_edu = p_edu.add_run(education)
    r_edu.font.size = Pt(10)

    output_stream = io.BytesIO()
    doc.save(output_stream)
    output_stream.seek(0)
    return output_stream
