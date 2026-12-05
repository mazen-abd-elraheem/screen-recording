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


def detect_major_domain(target_role: str = "", skills: List[str] = None, education: str = "", target_job: str = "") -> str:
    """Detect the professional major/domain from role, skills, education, or job description."""
    combined = " ".join([
        target_role or "",
        " ".join(skills or []),
        education or "",
        target_job or ""
    ]).lower()

    if any(k in combined for k in ["nurse", "nursing", "doctor", "physician", "medical", "clinical", "patient care", "pharmacy", "pharmacist", "ehr", "emr", "bls", "acls", "تمريض", "طبيب", "طب", "صيدل", "رعاية صحية", "مريض"]):
        return "healthcare"
    if any(k in combined for k in ["finance", "financial", "accountant", "accounting", "ifrs", "gaap", "audit", "cpa", "cfa", "budgeting", "valuation", "مالي", "محاسب", "محاسبة", "تدقيق", "تمويل"]):
        return "finance"
    if any(k in combined for k in ["civil", "structural", "mechanical", "electrical", "autocad", "revit", "sap2000", "etabs", "construction", "site supervision", "hvac", "plc", "مدني", "إنشائي", "ميكانيك", "كهرباء", "معماري", "أوتوكاد"]):
        return "engineering"
    if any(k in combined for k in ["marketing", "marketer", "marketeer", "seo", "sem", "ppc", "google ads", "ga4", "brand", "social media", "sales", "crm", "advertising", "copywriter", "تسويق", "مسوق", "مبيعات", "علامة تجارية"]):
        return "marketing"
    if any(k in combined for k in ["lawyer", "legal", "attorney", "paralegal", "contract drafting", "compliance", "law", "قانون", "محامي", "عقود", "امتثال"]):
        return "law"
    if any(k in combined for k in ["teacher", "instructor", "lecturer", "professor", "curriculum", "classroom", "education", "معلم", "مدرس", "أستاذ", "تعليم", "مناهج"]):
        return "education"
    if any(k in combined for k in ["graphic design", "ui/ux", "ux/ui", "figma", "photoshop", "illustrator", "interior design", "مصمم", "تصميم جرافيك", "تصميم داخلي"]):
        return "design"
    return "tech"


def build_experience_bullets(target_role: str, skills: List[str], seniority: str, raw_notes: str, is_ar: bool, domain: str = "tech") -> List[Dict[str, Any]]:
    """Build high-impact work experience bullet points tailored to the candidate's major/domain."""
    top_skills = ", ".join(skills[:3]) or ("التخصصات الأساسية" if is_ar else "core competencies")
    fourth_skill = skills[3] if len(skills) > 3 else top_skills

    domain_templates = {
        "healthcare": {
            "ar": (
                "مستشفى الرعاية التخصصية", "مركز الخدمات الطبية المتكاملة", f"أخصائي {target_role} مساعد",
                [
                    f"تقديم رعاية سريرية عالية الجودة للمرضى وتطبيق معايير {top_skills} مع الالتزام الكامل ببروتوكولات السلامة.",
                    "توثيق الحالات الطبية بدقة في السجلات الصحية الإلكترونية (EHR) وتقليل أخطاء التسليم بين الورديات بنسبة 30%.",
                    "التعامل السريع مع حالات الطوارئ والفرز الطبي بالتنسيق مع الفريق الطبي متعدد التخصصات."
                ],
                [
                    f"متابعة العلامات الحيوية وتنفيذ الخطط العلاجية وإجراءات {fourth_skill} وفق معايير الجودة الصحية.",
                    "تثقيف المرضى وعائلاتهم حول خطط الرعاية والوقاية من العدوى."
                ]
            ),
            "en": (
                "Metropolitan Medical Center", "Regional Healthcare Network", f"Associate {target_role}",
                [
                    f"Delivered evidence-based patient care utilizing {top_skills}, maintaining 99% compliance with clinical safety protocols.",
                    "Streamlined EHR/EMR clinical documentation and shift handoffs, reducing charting discrepancies by 30%.",
                    "Coordinated rapid triage and multidisciplinary treatment plans across high-acuity clinical units."
                ],
                [
                    f"Administered medications, monitored vital signs, and upheld {fourth_skill} standards across daily caseloads.",
                    "Educated patients and families on discharge care plans and preventive health measures."
                ]
            )
        },
        "finance": {
            "ar": (
                "مجموعة الخليج للاستشارات المالية", "شركة الأفق للتدقيق والمحاسبة", f"محلل / محاسب {target_role} مساعد",
                [
                    f"إعداد التقارير المالية الدورية والنماذج التحليلية باستخدام {top_skills} وفق معايير المحاسبة الدولية.",
                    "تحسين دورة الإغلاق المالي الشهري وتقليل وقت إعداد الميزانيات والتوقعات بنسبة 35%.",
                    "إجراء عمليات التدقيق الداخلي والمطابقات البنكية وضمان الامتثال الكامل للضوابط الرقابية."
                ],
                [
                    f"تحليل الانحرافات المالية وتقديم توصيات خفض التكاليف باستخدام {fourth_skill}.",
                    "التنسيق مع المدققين الخارجيين وإعداد ملفات الضرائب والتقارير الإدارية."
                ]
            ),
            "en": (
                "Apex Financial Advisory Group", "Horizon Audit & Assurance", f"Associate {target_role}",
                [
                    f"Prepared monthly/quarterly financial statements and dynamic models using {top_skills}, ensuring 100% regulatory compliance.",
                    "Accelerated month-end close workflows and variance reporting, reducing turnaround time by 35%.",
                    "Conducted internal audit reconciliations and risk assessments across multi-entity accounts."
                ],
                [
                    f"Built budgeting forecasts and cost-optimization analyses leveraging {fourth_skill}.",
                    "Partnered with external auditors and leadership to maintain clean audit trails."
                ]
            )
        },
        "engineering": {
            "ar": (
                "شركة البنيان للاستشارات الهندسية", "مجموعة المشاريع والإنشاءات الحديثة", f"مهندس {target_role} موقع/تصميم",
                [
                    f"إعداد ومراجعة المخططات والتصاميم الهندسية باستخدام {top_skills} مع ضمان مطابقتها للكود الهندسي.",
                    "الإشراف الميداني على تنفيذ الأعمال الهندسية وضبط الجودة والسلامة المهنية مما قلل الهدر بنسبة 25%.",
                    "إدارة الجداول الزمنية وحصر الكميات والتنسيق الفعال مع المقاولين والاستشاريين."
                ],
                [
                    f"إجراء الحسابات الهندسية ومراجعة طلبات الاعتماد الفني (RFI) باستخدام {fourth_skill}.",
                    "متابعة اختبارات الجودة الموقعية وإعداد تقارير التقدم الأسبوعية."
                ]
            ),
            "en": (
                "Sterling Engineering Consultants", "Vanguard Infrastructure Corp.", f"Junior {target_role}",
                [
                    f"Executed technical designs, drawings, and structural/system analyses using {top_skills} in full compliance with industry codes.",
                    "Supervised site execution, quality assurance, and OSHA safety standards, reducing rework and material waste by 25%.",
                    "Coordinated project schedules, BOQs, and contractor deliverables across multidisciplinary teams."
                ],
                [
                    f"Performed engineering calculations, clash detection, and RFI reviews utilizing {fourth_skill}.",
                    "Monitored field inspections and authored weekly technical progress reports."
                ]
            )
        },
        "marketing": {
            "ar": (
                "وكالة نمو للتسويق الرقمي", "شركة العلامات التجارية الحديثة", f"أخصائي {target_role} مشارك",
                [
                    f"تخطيط وتنفيذ حملات تسويقية متكاملة عبر {top_skills} مما رفع معدل التحويلات بنسبة 42%.",
                    "تحليل أداء الحملات وسلوك الجمهور عبر لوحات القياس وتحسين عائد الإنفاق الإعلاني (ROAS).",
                    "إدارة استراتيجية المحتوى وحملات الـ CRM لزيادة ولاء العملاء وتوليد الفرص البيعية."
                ],
                [
                    f"إجراء أبحاث السوق وتحليل المنافسين وتحسين محركات البحث باستخدام {fourth_skill}.",
                    "التنسيق مع فرق المبيعات والتصميم لإطلاق حملات ترويجية عالية التأثير."
                ]
            ),
            "en": (
                "GrowthPulse Digital Agency", "Vertex Brand Partners", f"Associate {target_role}",
                [
                    f"Planned and executed multi-channel growth campaigns using {top_skills}, increasing qualified conversions by 42%.",
                    "Analyzed funnel attribution and A/B test performance to optimize ROAS and reduce customer acquisition cost.",
                    "Managed content strategy and CRM lifecycle workflows to boost retention and lead generation."
                ],
                [
                    f"Conducted market research, competitor benchmarking, and campaign tracking via {fourth_skill}.",
                    "Collaborated with sales and creative teams to launch high-converting product campaigns."
                ]
            )
        },
        "law": {
            "ar": (
                "مكتب العدالة للاستشارات القانونية", "مجموعة العقود والامتثال التجاري", f"مستشار قانوني مساعد ({target_role})",
                [
                    f"صياغة ومراجعة العقود والاتفاقيات التجارية وتطبيق معايير {top_skills} بدقة قانونية عالية.",
                    "إجراء البحوث القانونية وإعداد المذكرات وتقييم المخاطر التنظيمية للشركات.",
                    "تمثيل العملاء في المفاوضات وتقديم الاستشارات القانونية الوقائية."
                ],
                [
                    f"متابعة الامتثال التنظيمي وحفظ السجلات القانونية باستخدام {fourth_skill}.",
                    "مراجعة السياسات الداخلية وضمان توافقها مع اللوائح المعمول بها."
                ]
            ),
            "en": (
                "Lexington Legal Partners", "Meridian Corporate Counsel", f"Associate {target_role}",
                [
                    f"Drafted, reviewed, and negotiated commercial contracts and agreements applying {top_skills} with high precision.",
                    "Conducted comprehensive legal research, due diligence, and regulatory risk assessments.",
                    "Advised corporate stakeholders on compliance governance and dispute resolution."
                ],
                [
                    f"Maintained legal documentation and regulatory filings utilizing {fourth_skill}.",
                    "Reviewed internal policies to ensure alignment with statutory requirements."
                ]
            )
        },
        "education": {
            "ar": (
                "أكاديمية التميز التعليمية", "مؤسسة المعرفة للتدريب والتطوير", f"محاضر / معلم {target_role} مساعد",
                [
                    f"تطوير وتدريس المناهج التعليمية وتطبيق استراتيجيات {top_skills} لرفع تحصيل الطلاب بنسبة 30%.",
                    "إعداد خطط الدروس التفاعلية وتقييمات الأداء الدورية وتقديم التغذية الراجعة البناءة.",
                    "دمج تقنيات التعليم الحديثة في الفصول الدراسية وتحفيز التفكير النقدي."
                ],
                [
                    f"تنظيم الأنشطة الصفية والورش التدريبية باستخدام {fourth_skill}.",
                    "التواصل المستمر مع أولياء الأمور والإدارة الأكاديمية لمتابعة تقدم المتعلمين."
                ]
            ),
            "en": (
                "Horizon International Academy", "BrightFuture Learning Institute", f"Assistant {target_role}",
                [
                    f"Designed and delivered engaging curricula using {top_skills}, improving student assessment outcomes by 30%.",
                    "Developed structured lesson plans, formative assessments, and individualized learning support.",
                    "Integrated educational technology to foster active participation and critical thinking."
                ],
                [
                    f"Facilitated classroom management and student workshops incorporating {fourth_skill}.",
                    "Collaborated with faculty and parents to track academic progress."
                ]
            )
        },
        "design": {
            "ar": (
                "استوديو إبداع للتصميم", "شركة الرؤية البصرية الرقمية", f"مصمم {target_role} مشارك",
                [
                    f"تصميم واجهات وهويات بصرية متكاملة باستخدام {top_skills} مما حسّن تجربة المستخدم بنسبة 38%.",
                    "إعداد النماذج الأولية (Prototypes) وإجراء اختبارات قابلية الاستخدام مع العملاء.",
                    "ضمان اتساق الهوية البصرية عبر جميع المنصات الرقمية والمطبوعة."
                ],
                [
                    f"التعاون مع فرق التطوير والتسويق لتسليم التصاميم بدقة عبر {fourth_skill}.",
                    "تحديث مكتبة المكونات التصميمية ومعايير إمكانية الوصول."
                ]
            ),
            "en": (
                "StudioForma Creative", "PixelCraft Digital Lab", f"Junior {target_role}",
                [
                    f"Designed cohesive visual systems and user experiences using {top_skills}, lifting user engagement by 38%.",
                    "Created wireframes, interactive prototypes, and conducted usability testing sessions.",
                    "Maintained brand consistency and design system standards across digital and print assets."
                ],
                [
                    f"Collaborated with product and marketing teams to deliver production assets via {fourth_skill}.",
                    "Refined accessibility and responsive layout guidelines."
                ]
            )
        },
        "tech": {
            "ar": (
                "شركة التقنيات المتقدمة للحلول الرقمية", "منظومة الأنظمة السحابية", f"مهندس {target_role} مساعد",
                [
                    f"تصميم وبناء أنظمة وحلول برمجية قابلة للتوسع باستخدام {top_skills}، مما ساهم في خفض زمن المعالجة بنسبة 40%.",
                    "أتمتة خطوط التكامل والنشر ومراقبة الأداء لضمان موثوقية الأنظمة بنسبة تشغيل بلغت 99.9%.",
                    "تحسين أداء قواعد البيانات وإعادة هيكلة الاستعلامات مما قلل زمن الاستجابة بمعدل 35%."
                ],
                [
                    f"التعاون مع فرق التطوير لتحديث البنية التحتية وتطبيق أفضل الممارسات باستخدام {fourth_skill}.",
                    "إعداد لوحات تحكم تحليلية ومؤشرات قياس أداء لدعم اتخاذ القرارات."
                ]
            ),
            "en": (
                "Apex Global Solutions & Technologies", "Nexus Cloud Systems Inc.", f"Associate {target_role}",
                [
                    f"Architected and deployed scalable, fault-tolerant solutions using {top_skills}, reducing end-to-end latency by 45%.",
                    "Optimized system performance and workflows, resulting in a 35% improvement in operational efficiency.",
                    "Implemented automated testing, CI/CD pipelines, and proactive monitoring, maintaining 99.95% availability."
                ],
                [
                    f"Engineered core modules and integrations utilizing {fourth_skill} and industry best practices.",
                    "Collaborated with cross-functional teams to enforce quality standards and documentation."
                ]
            )
        }
    }

    tpl = domain_templates.get(domain, domain_templates["tech"])["ar" if is_ar else "en"]
    comp1, comp2, title2, bullets1, bullets2 = tpl
    bullets1 = list(bullets1)
    if raw_notes:
        bullets1.append(f"{'إنجازات إضافية' if is_ar else 'Key Focus & Achievements'}: {raw_notes}")

    return [
        {
            "title": f"{seniority} {target_role}",
            "company": comp1,
            "period": "2022 - حتى الآن" if is_ar else "2022 - Present",
            "bullets": bullets1
        },
        {
            "title": title2,
            "company": comp2,
            "period": "2020 - 2022",
            "bullets": bullets2
        }
    ]


def build_projects(target_role: str, skills: List[str], is_ar: bool, domain: str = "tech") -> List[Dict[str, Any]]:
    """Build domain-relevant showcase projects or case studies."""
    stack1 = ", ".join(skills[:4]) or target_role
    stack2 = ", ".join(skills[2:5]) or stack1

    projects_by_domain = {
        "healthcare": {
            "ar": [
                {"name": "برنامج تحسين سلامة المرضى وتقليل العدوى", "stack": stack1, "description": "تطبيق بروتوكولات الفحص الوقائي وتوثيق EHR مما ساهم في خفض معدلات العدوى السريرية بنسبة 28%."},
                {"name": "مبادرة تسريع الفرز الطبي في الطوارئ", "stack": stack2, "description": "إعادة تنظيم مسار تقييم الحالات الحرجة وتدريب الطاقم الطبي على معايير الاستجابة السريعة."}
            ],
            "en": [
                {"name": "Clinical Patient Safety & Infection Reduction Initiative", "stack": stack1, "description": "Implemented standardized preventive checklists and EHR tracking, reducing unit infection rates by 28%."},
                {"name": "Emergency Triage Workflow Optimization", "stack": stack2, "description": "Streamlined acute patient intake and multidisciplinary escalation protocols to cut wait times by 22%."}
            ]
        },
        "finance": {
            "ar": [
                {"name": "نموذج التقييم المالي والتدفقات النقدية المخصومة (DCF)", "stack": stack1, "description": "بناء نموذج مالي متكامل للقوائم الثلاث مع تحليل الحساسية لدعم قرارات الاستثمار والتوسع."},
                {"name": "مشروع أتمتة الإغلاق المالي والمطابقات", "stack": stack2, "description": "إعادة هيكلة جداول المطابقة الشهرية وتقليل الأخطاء اليدوية وزمن الإقفال بنسبة 35%."}
            ],
            "en": [
                {"name": "3-Statement Financial & DCF Valuation Model", "stack": stack1, "description": "Built a dynamic valuation and sensitivity model supporting capital allocation and executive forecasting."},
                {"name": "Automated Month-End Close & Reconciliation Framework", "stack": stack2, "description": "Standardized ERP reconciliation templates, cutting close cycle duration by 35%."}
            ]
        },
        "engineering": {
            "ar": [
                {"name": "تصميم وتنفيذ مشروع إنشائي/هندسي متكامل", "stack": stack1, "description": "إعداد المخططات التنفيذية وحساب الأحمال ومراجعة التعارضات الهندسية قبل بدء التنفيذ الموقعي."},
                {"name": "خطة ضبط الجودة والسلامة الموقعية", "stack": stack2, "description": "تطبيق معايير السلامة المهنية وجدولة الفحوصات الموقعية لضمان التسليم دون حوادث."}
            ],
            "en": [
                {"name": "Integrated Structural & MEP Design Delivery", "stack": stack1, "description": "Produced full construction drawings, load calculations, and clash-free BIM coordination models."},
                {"name": "Site Quality Assurance & Safety Compliance Program", "stack": stack2, "description": "Instituted field inspection checklists and OSHA safety audits achieving zero lost-time incidents."}
            ]
        },
        "marketing": {
            "ar": [
                {"name": "حملة النمو الرقمي وتحسين محركات البحث (SEO)", "stack": stack1, "description": "رفع الزيارات العضوية بنسبة 65% خلال 6 أشهر عبر تحسين المحتوى التقني واستهداف الكلمات المفتاحية."},
                {"name": "منظومة أتمتة التسويق ورفع التحويلات", "stack": stack2, "description": "تصميم مسارات CRM واختبارات A/B لتحسين معدل تحويل العملاء المحتملين."}
            ],
            "en": [
                {"name": "Organic Growth & Technical SEO Overhaul", "stack": stack1, "description": "Grew organic search traffic by 65% in 6 months through keyword architecture and content optimization."},
                {"name": "Multi-Channel Paid & CRM Funnel Optimization", "stack": stack2, "description": "Executed A/B landing page tests and CRM nurturing sequences to boost lead conversion by 32%."}
            ]
        },
        "law": {
            "ar": [
                {"name": "مراجعة وهيكلة حزمة العقود التجارية", "stack": stack1, "description": "توحيد بنود الحماية القانونية وتقليل مخاطر النزاعات التعاقدية عبر قوالب معتمدة."},
                {"name": "برنامج الامتثال التنظيمي وحوكمة الشركات", "stack": stack2, "description": "إعداد مصفوفة الامتثال ومراجعة السياسات الداخلية وفق أحدث اللوائح."}
            ],
            "en": [
                {"name": "Commercial Contract Playbook & Risk Standardization", "stack": stack1, "description": "Standardized indemnity and SLA clauses, reducing contract review turnaround by 40%."},
                {"name": "Corporate Regulatory Compliance Audit", "stack": stack2, "description": "Designed a compliance tracking matrix aligning internal policies with statutory regulations."}
            ]
        },
        "education": {
            "ar": [
                {"name": "تصميم منهج تفاعلي وتقييمات مهارية", "stack": stack1, "description": "تطوير وحدات دراسية تطبيقية رفعت نسبة تفاعل الطلاب ونتائج الاختبارات."},
                {"name": "مبادرة دمج التقنية في التعلم", "stack": stack2, "description": "تطبيق أدوات التعليم الرقمي لتخصيص المسارات التعليمية وفق مستوى كل طالب."}
            ],
            "en": [
                {"name": "Interactive Curriculum & Competency Assessment Redesign", "stack": stack1, "description": "Developed hands-on learning modules that improved student engagement and pass rates."},
                {"name": "Blended Learning & EdTech Integration", "stack": stack2, "description": "Adopted digital assessment tools to personalize feedback and track student mastery."}
            ]
        },
        "design": {
            "ar": [
                {"name": "تصميم نظام هوية بصرية وتجربة مستخدم متكاملة", "stack": stack1, "description": "بناء دليل هوية بصرية ومكتبة مكونات قابلة لإعادة الاستخدام عبر الويب والجوال."},
                {"name": "إعادة تصميم رحلة المستخدم ورفع سهولة الاستخدام", "stack": stack2, "description": "إجراء اختبارات المستخدمين وتبسيط واجهات الاستخدام لزيادة إتمام المهام."}
            ],
            "en": [
                {"name": "End-to-End Brand Identity & Design System", "stack": stack1, "description": "Created a scalable component library and visual language across web and mobile touchpoints."},
                {"name": "User Journey Redesign & Usability Study", "stack": stack2, "description": "Conducted user testing and streamlined key flows to raise task completion by 35%."}
            ]
        },
        "tech": {
            "ar": [
                {"name": "منصة معالجة وتحليل البيانات الحية (Real-Time Platform)", "stack": stack1, "description": "بناء مسار بيانات حي لمعالجة التدفقات وإتاحتها للاستعلام الفوري مع معالجة الأعطال."},
                {"name": "منظومة الأتمتة وتكامل الخدمات البرمجية", "stack": stack2, "description": "تطوير خدمات موثوقة ومؤتمتة مع اختبارات شاملة ولوحات مراقبة فورية."}
            ],
            "en": [
                {"name": "Enterprise Real-Time Platform & Automation Engine", "stack": stack1, "description": "Engineered a scalable, fault-tolerant platform with automated monitoring and high throughput."},
                {"name": "Automated Workflow & Analytics Integration", "stack": stack2, "description": "Designed automated processing workflows featuring validation checks and stakeholder reporting."}
            ]
        }
    }
    return projects_by_domain.get(domain, projects_by_domain["tech"])["ar" if is_ar else "en"]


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
    raw_notes = (data.get("raw_notes") or "").strip()
    target_job = (data.get("target_job") or "").strip()
    lang = (data.get("language") or "en").lower()
    is_ar = lang.startswith("ar")

    # Determine major/domain from explicit major, or detect from target_role + skills + education
    skills_input = clean_skill_list(data.get("skills", []))
    explicit_major = (data.get("major") or "").strip().lower()
    valid_domains = {"tech", "engineering", "healthcare", "finance", "marketing", "law", "education", "design"}
    detected_from_role = detect_major_domain(target_role, skills_input, data.get("education") or "", "")

    if explicit_major in valid_domains and not (explicit_major == "tech" and detected_from_role != "tech"):
        domain = explicit_major
    else:
        domain = detected_from_role if detected_from_role != "tech" or not target_job else detect_major_domain(target_role, skills_input, data.get("education") or "", target_job)

    # Only merge competencies from target_job if it matches the candidate's domain
    if target_job:
        job_domain = detect_major_domain("", [], "", target_job)
        if job_domain == domain:
            filler_words = {"experienced", "experience", "requirements", "required", "design", "build", "maintain", "scalable", "strong", "proficient", "seeking", "ability", "knowledge", "using", "working", "years"}
            job_comps = extract_competencies(target_job)
            for comp in job_comps:
                if comp.lower() not in filler_words and comp not in skills_input and len(comp) > 1:
                    skills_input.append(comp)

    default_education_by_domain = {
        "healthcare": "B.Sc. in Nursing / Medical Sciences - State University",
        "finance": "B.Sc. in Finance & Accounting - State University",
        "engineering": "B.Sc. in Civil / Mechanical Engineering - State University",
        "marketing": "B.A. in Marketing & Business Administration - State University",
        "law": "LL.B. Bachelor of Laws - State University",
        "education": "B.Ed. in Education & Curriculum Studies - State University",
        "design": "B.F.A. in Graphic & Interactive Design - State University",
        "tech": "B.Sc. in Computer Science - State University"
    }
    # If user didn't provide custom education and current value is the generic CS default for a non-tech major, use domain default
    raw_edu = (data.get("education") or "").strip()
    if not raw_edu or (domain != "tech" and "computer science" in raw_edu.lower() and not any(k in (target_role or "").lower() for k in ["software", "data", "developer", "ml", "ai"])):
        education = default_education_by_domain.get(domain, default_education_by_domain["tech"])
    else:
        education = raw_edu

    default_skills_by_domain = {
        "healthcare": ["Patient Care", "EHR / EMR", "Triage", "BLS", "ACLS", "Infection Control", "Clinical Documentation"],
        "finance": ["Financial Modeling", "IFRS", "GAAP", "Excel", "Budgeting", "Forecasting", "SAP ERP"],
        "engineering": ["AutoCAD", "Revit", "SAP2000", "Structural Analysis", "Project Management", "OSHA", "Quality Assurance"],
        "marketing": ["SEO", "Google Ads", "GA4", "Content Strategy", "CRM", "Market Research", "Brand Management"],
        "law": ["Contract Drafting", "Legal Research", "Compliance", "Due Diligence", "Corporate Law", "Negotiation"],
        "education": ["Curriculum Development", "Lesson Planning", "Classroom Management", "Student Assessment", "EdTech"],
        "design": ["Figma", "Adobe Creative Suite", "UI/UX", "Wireframing", "Prototyping", "Brand Identity"],
        "tech": ["Python", "SQL", "Apache Spark", "Airflow", "Kafka", "AWS", "Docker", "Git"]
    }
    if not skills_input:
        skills_input = default_skills_by_domain.get(domain, default_skills_by_domain["tech"])

    # 1. Summary Statement (domain-aware)
    if is_ar:
        summary = (
            f"أخصائي {target_role} متميز بخبرة عملية في تطبيق المعايير المهنية وتحقيق نتائج قابلة للقياس. "
            f"إتقان مثبت في {', '.join(skills_input[:4])} وتطوير حلول عملية عالية الجودة في مجال التخصص. "
            f"شغوف بالتميز المهني والعمل الجماعي وتحقيق قيمة مستدامة للمؤسسة."
        )
    else:
        summary = (
            f"Results-driven {seniority} {target_role} with proven expertise in delivering high-impact outcomes "
            f"and upholding industry best practices. Demonstrated mastery in {', '.join(skills_input[:4])} "
            f"with a strong track record of quality execution, cross-functional collaboration, and measurable performance. "
            f"Passionate about driving continuous improvement and organizational excellence."
        )

    # 2. Categorized Skills
    skills_str = ", ".join(skills_input)
    experiences = build_experience_bullets(target_role, skills_input, seniority, raw_notes, is_ar, domain=domain)
    projects = build_projects(target_role, skills_input, is_ar, domain=domain)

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
            "=== المهارات التقنية الأساسية ===" if domain == "tech" else "=== المهارات والكفاءات الأساسية ===",
            skills_str,
            "",
            "=== الخبرات المهنية ===",
        ]
        for exp in experiences:
            raw_lines.append(f"{exp['title']} - {exp['company']} ({exp['period']})")
            for b in exp["bullets"]:
                raw_lines.append(f"- {b}")
            raw_lines.append("")

        raw_lines.append("=== المشاريع الهندسية والعملية ===" if domain == "tech" else "=== المشاريع والإنجازات العملية ===")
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
        (r'data\s*scientist|عالم\s*بيانات', "Data Scientist" if not is_ar else "عالم بيانات (Data Scientist)"),
        (r'civil\s*engineer|structural\s*engineer|مهندس\s*مدني|مهندس\s*إنشائي', "Civil & Structural Engineer" if not is_ar else "مهندس مدني وإنشائي"),
        (r'mechanical\s*engineer|مهندس\s*ميكانيك', "Mechanical Engineer" if not is_ar else "مهندس ميكانيك"),
        (r'electrical\s*engineer|مهندس\s*كهرباء', "Electrical Engineer" if not is_ar else "مهندس كهرباء"),
        (r'architect|مهندس\s*معماري', "Architect" if not is_ar else "مهندس معماري"),
        (r'financial\s*analyst|محلل\s*مالي', "Financial Analyst" if not is_ar else "محلل مالي"),
        (r'accountant|محاسب', "Senior Accountant" if not is_ar else "محاسب"),
        (r'nurse|ممرض|تمريض', "Registered Nurse" if not is_ar else "أخصائي تمريض"),
        (r'doctor|physician|طبيب', "Physician / Medical Doctor" if not is_ar else "طبيب"),
        (r'pharmacist|صيدل', "Clinical Pharmacist" if not is_ar else "صيدلي إكلينيكي"),
        (r'marketing|مسوق|تسويق', "Digital Marketing Specialist" if not is_ar else "أخصائي تسويق رقمي"),
        (r'lawyer|legal|محامي|مستشار\s*قانوني', "Legal Counsel / Lawyer" if not is_ar else "مستشار قانوني / محامي"),
        (r'teacher|instructor|معلم|مدرس', "Teacher / Educator" if not is_ar else "معلم / محاضر"),
        (r'hr|human\s*resources|موارد\s*بشرية', "HR Specialist" if not is_ar else "أخصائي موارد بشرية"),
        (r'designer|مصمم', "UI/UX & Graphic Designer" if not is_ar else "مصمم جرافيك وواجهات"),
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
    edu_match = re.search(r'(?:بكالوريوس|ماجستير|دكتوراه|b\.?sc|b\.?a|bachelor|master|phd|degree|جامعة|كلية)\s*([^\n,،\.]+)', raw_text, re.IGNORECASE)
    if edu_match:
        education = edu_match.group(0).strip()
    else:
        detected_dom = detect_major_domain(target_role, skills_extracted, "", target_job_context)
        ar_edu_map = {
            "healthcare": "بكالوريوس في التمريض / العلوم الطبية - جامعة القاهرة",
            "finance": "بكالوريوس في التجارة والمحاسبة والمالية - جامعة القاهرة",
            "engineering": "بكالوريوس في الهندسة المدنية / الميكانيكية - جامعة القاهرة",
            "marketing": "بكالوريوس في إدارة الأعمال والتسويق - جامعة القاهرة",
            "law": "ليسانس في الحقوق والقانون - جامعة القاهرة",
            "education": "بكالوريوس في التربية والمناهج - جامعة القاهرة",
            "design": "بكالوريوس في الفنون الجميلة والتصميم - جامعة القاهرة",
            "tech": "بكالوريوس في علوم الحاسب والمعلومات - جامعة القاهرة"
        }
        en_edu_map = {
            "healthcare": "B.Sc. in Nursing / Medical Sciences - State University",
            "finance": "B.Sc. in Finance & Accounting - State University",
            "engineering": "B.Sc. in Civil / Mechanical Engineering - State University",
            "marketing": "B.A. in Marketing & Business Administration - State University",
            "law": "LL.B. Bachelor of Laws - State University",
            "education": "B.Ed. in Education & Curriculum Studies - State University",
            "design": "B.F.A. in Graphic & Interactive Design - State University",
            "tech": "B.Sc. in Computer Science & Information Systems - State University"
        }
        education = ar_edu_map.get(detected_dom, ar_edu_map["tech"]) if is_ar else en_edu_map.get(detected_dom, en_edu_map["tech"])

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

