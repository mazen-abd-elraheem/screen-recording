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


def parse_freeform_or_voice_requirements(text: str, target_job_context: str = "", language: str = "auto") -> Dict[str, Any]:
    """
    Intelligently extracts CV parameters from unstructured voice transcripts or chat prompts.
    Performs smart auto-completion for missing sections based on the target role and job context.
    """
    raw_text = (text or "").strip()

    # 1. Language detection
    if language in ["ar", "en"]:
        is_ar = (language == "ar")
    else:
        ar_matches = len(re.findall(r'[\u0600-\u06FF]', raw_text))
        is_ar = (ar_matches > 3)
    lang = "ar" if is_ar else "en"

    # 2. Extract Candidate Name
    full_name = ""
    name_match_ar = re.search(r'(?:اسمي|أنا|انا|الاسم(?:\s*هو)?)\s*[:\-]?\s*([^\s,،\.]+[\s]+[^\s,،\.]+)', raw_text, re.IGNORECASE)
    if name_match_ar:
        full_name = name_match_ar.group(1).strip()
    else:
        name_match_en = re.search(r'(?:my name is|i am|name is|candidate name:?)\s*[:\-]?\s*([A-Za-z]+(?:\s+[A-Za-z]+)?)', raw_text, re.IGNORECASE)
        if name_match_en:
            full_name = name_match_en.group(1).strip()

    if not full_name:
        full_name = "م. أحمد عبد الرحمن" if is_ar else "Alex Morgan"

    # 3. Extract Target Role
    target_role = ""
    role_patterns = [
        (r'data\s*engineer|مهندس\s*بيانات', "Data Engineer" if not is_ar else "مهندس بيانات (Data Engineer)"),
        (r'machine\s*learning|ml\s*engineer|مهندس\s*تعلم\s*آلي', "Machine Learning Engineer" if not is_ar else "مهندس تعلم آلي (ML Engineer)"),
        (r'software\s*engineer|مهندس\s*برمجيات', "Software Engineer" if not is_ar else "مهندس برمجيات (Software Engineer)"),
        (r'frontend|front-end|مطور\s*واجهات', "Frontend Developer" if not is_ar else "مطور واجهات (Frontend Developer)"),
        (r'backend|back-end|مطور\s*خلفيات', "Backend Developer" if not is_ar else "مطور خلفيات برمجية (Backend Developer)"),
        (r'full\s*stack|مطور\s*شامل', "Full Stack Developer" if not is_ar else "مطور ويب شامل (Full Stack)"),
        (r'devops|cloud\s*engineer|مهندس\s*سحابي', "DevOps & Cloud Engineer" if not is_ar else "مهندس سحابي وعمليات (DevOps Engineer)"),
        (r'data\s*scientist|عالم\s*بيانات', "Data Scientist" if not is_ar else "عالم بيانات (Data Scientist)")
    ]

    for pat, role_name in role_patterns:
        if re.search(pat, raw_text, re.IGNORECASE):
            target_role = role_name
            break

    if not target_role and target_job_context:
        for pat, role_name in role_patterns:
            if re.search(pat, target_job_context, re.IGNORECASE):
                target_role = role_name
                break

    if not target_role:
        target_role = "Data Engineer" if not is_ar else "مهندس برمجيات وبيانات (Data Engineer)"

    # 4. Extract Seniority
    seniority = "Senior"
    if re.search(r'junior|مبتدئ|حديث\s*تخرج|entry', raw_text, re.IGNORECASE):
        seniority = "Junior / Entry"
    elif re.search(r'mid|متوسط', raw_text, re.IGNORECASE):
        seniority = "Mid-Level"
    elif re.search(r'lead|principal|قائد|رئيسي', raw_text, re.IGNORECASE):
        seniority = "Lead / Principal"
    else:
        years_match = re.search(r'(\d+)\s*(?:سنوات|سنة|years|yrs)', raw_text, re.IGNORECASE)
        if years_match:
            y = int(years_match.group(1))
            if y >= 5:
                seniority = "Senior"
            elif y >= 2:
                seniority = "Mid-Level"
            else:
                seniority = "Junior / Entry"

    # 5. Extract Skills & Competencies
    skills_extracted = extract_competencies(raw_text)
    common_techs = [
        "python", "sql", "pyspark", "spark", "airflow", "kafka", "docker", "kubernetes", 
        "aws", "gcp", "azure", "postgresql", "mysql", "mongodb", "redis", "react", 
        "typescript", "javascript", "node.js", "next.js", "fastapi", "flask", "django",
        "git", "ci/cd", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "etl"
    ]
    raw_lower = raw_text.lower()
    for tech in common_techs:
        if tech in raw_lower and tech not in skills_extracted:
            skills_extracted.append(tech)

    # Arabic transliterations to standard technical skill names
    ar_tech_map = {
        "بايثون": "python",
        "سبارك": "spark",
        "بايسبارك": "pyspark",
        "كافكا": "kafka",
        "بوستجريس": "postgresql",
        "بوستجري": "postgresql",
        "سيكول": "sql",
        "اس كيو ال": "sql",
        "ماي اس كيو ال": "mysql",
        "دوكر": "docker",
        "كوبرنيتس": "kubernetes",
        "ايرفلو": "airflow",
        "رياكت": "react",
        "تايب سكريبت": "typescript",
        "جافا سكريبت": "javascript",
        "جافا": "java",
        "فلاسك": "flask",
        "فاست ايه بي اي": "fastapi",
        "ديجانجو": "django",
        "تعلم آلي": "machine learning",
        "ماشين ليرنينج": "machine learning",
        "علم بيانات": "data science",
        "داتا ساينس": "data science",
        "هندسة بيانات": "data engineering",
        "داتا انجنير": "data engineering",
        "لينكس": "linux",
        "جيت": "git",
        "باندا": "pandas",
        "بانداس": "pandas",
        "نمباي": "numpy",
        "تنسرفلو": "tensorflow",
        "بايتورش": "pytorch"
    }
    for ar_term, en_tech in ar_tech_map.items():
        if ar_term in raw_lower and en_tech not in skills_extracted:
            skills_extracted.append(en_tech)

    if target_job_context:
        job_skills = extract_competencies(target_job_context)
        for js in job_skills:
            if js not in skills_extracted:
                skills_extracted.append(js)

    if len(skills_extracted) < 3:
        if "data" in target_role.lower():
            default_techs = ["python", "sql", "apache spark", "airflow", "kafka", "postgresql", "aws", "docker"]
        elif "frontend" in target_role.lower():
            default_techs = ["react", "typescript", "javascript", "next.js", "tailwind css", "html5", "git"]
        elif "machine learning" in target_role.lower():
            default_techs = ["python", "scikit-learn", "tensorflow", "pytorch", "pandas", "numpy", "docker", "fastapi"]
        else:
            default_techs = ["python", "sql", "git", "docker", "restful api", "ci/cd", "linux"]
        
        for dt in default_techs:
            if dt not in skills_extracted:
                skills_extracted.append(dt)

    # 6. Extract Education
    edu_match = re.search(r'(?:بكالوريوس|ماجستير|دكتوراه|b\.?sc|bachelor|master|phd|degree|جامعة|كلية)\s*([^\n,،\.]+)', raw_text, re.IGNORECASE)
    if edu_match:
        education = edu_match.group(0).strip()
    else:
        education = "بكالوريوس في علوم الحاسب والمعلومات - جامعة القاهرة" if is_ar else "B.Sc. in Computer Science & Information Systems - State University"

    # 7. Contact Info
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', raw_text)
    phone_match = re.search(r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\./0-9]{7,15}', raw_text)

    clean_n = re.sub(r'[^a-zA-Z0-9]', '', full_name.lower()) or "candidate"
    email = email_match.group(0) if email_match else f"{clean_n}.tech@example.com"
    phone = phone_match.group(0) if phone_match else ("+20 100 234 5678" if is_ar else "+1 (555) 019-2834")
    location = "القاهرة، مصر" if is_ar else "San Francisco, CA (or Remote)"

    return {
        "full_name": full_name,
        "target_role": target_role,
        "seniority": seniority,
        "email": email,
        "phone": phone,
        "location": location,
        "skills": ", ".join(skills_extracted),
        "education": education,
        "raw_notes": raw_text,
        "target_job": target_job_context,
        "language": lang
    }


def generate_cv_from_voice_or_chat(text: str, target_job_context: str = "", language: str = "auto") -> Dict[str, Any]:
    """
    End-to-end generator: parses spoken/chat input and creates an ATS-ready CV.
    """
    parsed_input = parse_freeform_or_voice_requirements(text, target_job_context, language)
    cv_data = generate_cv_from_scratch(parsed_input)
    cv_data["source"] = "voice_chat"
    cv_data["original_prompt"] = text
    return cv_data

