"""
AI Technical Interview Simulator & Question Kit Generator
Generates candidate-specific technical interview questions, model answers,
and grading rubrics targeted directly at verified resume gaps and strengths.
"""

from typing import List, Dict, Any
from resume_parser import audit_cv_and_identify_gaps


# Domain-specific deep question templates for technical tools
TOOL_INTERVIEW_KNOWLEDGE = {
    "kafka": {
        "title": "Apache Kafka / Event Streaming",
        "question_en": "We noticed limited direct experience with Apache Kafka. If you needed to design a fault-tolerant real-time ingestion pipeline, how would you ensure exactly-once semantics and handle consumer lag?",
        "question_ar": "لاحظنا عدم وجود خبرة كافية في Apache Kafka. إذا طُلب منك تصميم مسار معالجة بيانات حي ومرن ضد الأعطال، كيف تضمن معالجة الرسائل لمرة واحدة فقط (Exactly-once) وتتعامل مع تأخر المستهلكين (Consumer Lag)؟",
        "model_answer_en": "The candidate should explain Kafka topic partitions, consumer group offset commits, idempotency in producers (enable.idempotence=true), transactional APIs, and monitoring tools like Kafka Exporter/Prometheus to scale consumer instances when lag spikes.",
        "model_answer_ar": "يجب أن يوضح المرشح تقسيم الموضوعات (Partitions)، والتحكم في إزاحة المستهلكين (Offsets)، واستخدام المعالجة المتباينة التكرار (Idempotent Producers)، ومراقبة معدل التأخر ومضاعفة المستهلكين عند الحاجة.",
        "rubric_en": "Strong: Differentiates at-least-once vs exactly-once with clear operational recovery strategies. Weak: Vague description of queues with no distributed streaming concepts.",
        "rubric_ar": "درجة ممتازة: يميّز بوضوح بين خيارات التوصيل ويقترح حلولاً معمارية واقعية. درجة ضعيفة: يتحدث عن طوابير الرسائل بشكل سطحي دون فهم لمعمارية Kafka."
    },
    "spark": {
        "title": "Apache Spark / PySpark",
        "question_en": "Your profile shows limited PySpark background for this role. How do you handle data skew and memory spill (OOM errors) when executing large distributed shuffle operations?",
        "question_ar": "سيرتك الذاتية تفتقر إلى خبرة عملية معمقة في PySpark. كيف تتعامل مع مشكلة انحراف البيانات (Data Skew) ونفاد الذاكرة (OOM) أثناء عمليات الخلط والتوزيع (Shuffle) في البيانات الضخمة؟",
        "model_answer_en": "Candidate should discuss salting keys, broadcast joins for small-to-large dataset joins, adjusting spark.sql.shuffle.partitions, Adaptive Query Execution (AQE), and inspecting the Spark UI DAG stages.",
        "model_answer_ar": "يجب أن يشرح المرشح تقنية إضافة الأملاح للمفاتيح (Salting)، واستخدام دمج البث (Broadcast Joins)، وتعديل عدد أقسام الـ Shuffle، ومراجعة مراحل الـ DAG في Spark UI.",
        "rubric_en": "Strong: Demonstrates practical tuning experience with Spark UI and partition sizing. Weak: Suggests only adding more RAM without architectural optimizations.",
        "rubric_ar": "درجة ممتازة: يبرز فهماً دقيقاً لكيفية ضبط الذاكرة ومراقبة التنفيذ. درجة ضعيفة: يقترح زيادة سعة الخوادم فقط دون معالجة السبب البرمجي."
    },
    "airflow": {
        "title": "Apache Airflow / Orchestration",
        "question_en": "Since Airflow is a core requirement, how do you design resilient DAGs that support backfilling, idempotency, and alert on pipeline failures without hardcoding credentials?",
        "question_ar": "نظراً لأن Airflow متطلب رئيسي، كيف تصمم مسارات DAGs مرنة تدعم إعادة التشغيل التاريخي (Backfilling) والعمليات المعزولة (Idempotency) وتنبيهات الأعطال دون كتابة كلمات المرور داخل الكود؟",
        "model_answer_en": "Candidate should describe task isolation, using Airflow Connections/Variables with Secret Backends (AWS Secrets Manager/Vault), catchup configuration, SLA callbacks, and writing idempotent tasks that overwrite deterministic partitions.",
        "model_answer_ar": "يجب أن يوضح استخدام Airflow Connections مع مديري الأسرار (AWS Secrets Manager)، وضبط إعدادات catchup، والتعامل مع كتابة البيانات بنظام الكتابة فوق الأقسام لتفادي التكرار عند إعادة التشغيل.",
        "rubric_en": "Strong: Emphasizes idempotent atomic task design and secrets management. Weak: Confuses task cron schedules with stateful execution logic.",
        "rubric_ar": "درجة ممتازة: يركز على العمليات المعزولة وتأمين البيانات الحساسة. درجة ضعيفة: يعامل الـ DAG كملف تشغيل خطي بسيط دون معالجة الفشل."
    },
    "snowflake": {
        "title": "Snowflake / Cloud Data Warehousing",
        "question_en": "The role requires Snowflake experience which is missing from your CV. How do Snowflake's virtual warehouses, micro-partitions, and clustering keys optimize query costs and performance?",
        "question_ar": "تتطلب الوظيفة خبرة في Snowflake وهي غير موضحة في سيرتك. كيف تساهم المستودعات الافتراضية (Virtual Warehouses) والتقسيم الدقيق (Micro-partitioning) في تحسين أداء الاستعلامات وتقليل التكاليف؟",
        "model_answer_en": "Candidate should explain the separation of storage and compute, auto-suspending idle warehouses, clustering keys for pruning high-cardinality queries, and zero-copy cloning for safe staging.",
        "model_answer_ar": "يجب أن يشرح فصل التخزين عن المعالجة (Decoupling Storage & Compute)، والإيقاف التلقائي للمستودعات غير النشطة لتوفير التكاليف، واستخدام مفاتيح التجميع لتسريع الاستعلامات.",
        "rubric_en": "Strong: Understands compute sizing economics and partition pruning. Weak: Treats Snowflake like standard PostgreSQL without cloud warehouse knowledge.",
        "rubric_ar": "درجة ممتازة: يعي الجانب الاقتصادي لإدارة الحوسبة السحابية. درجة ضعيفة: يعامله كقاعدة بيانات تقليدية دون معرفة معماريته الخاصة."
    },
    "docker": {
        "title": "Docker & Containerization",
        "question_en": "Docker is not explicitly detailed in your experience. How do you structure a multi-stage Dockerfile for a Python service to achieve minimal image footprint and hardened security?",
        "question_ar": "استخدام Docker غير مفصل في سيرتك الذاتية. كيف تصمم ملف Dockerfile متعدد المراحل (Multi-stage) لخدمة بايثون لتقليل حجم الصورة وتحصين الأمان ضد الثغرات؟",
        "model_answer_en": "Candidate should describe separate build and runtime stages, using minimal base images (like alpine or distroless), avoiding root users with USER directive, caching requirements.txt layer, and excluding secrets via .dockerignore.",
        "model_answer_ar": "يجب أن يوضح فصل بيئة البناء عن بيئة التشغيل، واستخدام صور أساسية خفيفة وآمنة، وتجنب تشغيل الحاوية بصلاحيات root، وحماية البيانات السرية عبر .dockerignore.",
        "rubric_en": "Strong: Mentions multi-stage builds, non-root users, and layer caching. Weak: Provides only basic 'docker run' and 'docker build' commands.",
        "rubric_ar": "درجة ممتازة: يبرز ممارسات أمنية وحجم صور مدروس. درجة ضعيفة: يعرف فقط أوامر التشغيل السطحية."
    },
    "aws": {
        "title": "AWS Cloud Infrastructure",
        "question_en": "AWS is listed as a job requirement. What IAM least-privilege principles and managed services (S3, EMR, Athena, RDS) would you utilize to secure and automate cloud data pipelines?",
        "question_ar": "خدمات AWS السحابية مذكورة كمتطلب أساسي. ما هي مبادئ صلاحيات IAM الأقل (Least-privilege) والخدمات السحابية التي ستعتمد عليها لتأمين مسار البيانات وأتمتته؟",
        "model_answer_en": "Candidate should highlight IAM roles over static access keys, S3 bucket policies with server-side encryption (KMS), security groups, and decoupled storage-querying using S3 with Athena/Glue.",
        "model_answer_ar": "يجب أن يركز المرشح على استخدام أدوار IAM Roles بدلاً من المفاتيح الثابتة، وتشفير S3 عبر KMS، واستخدام الخدمات المدارة مثل Athena وGlue لمعالجة البيانات بأمان.",
        "rubric_en": "Strong: Prioritizes IAM roles, encryption at rest/transit, and automated orchestration. Weak: Relies on static root keys.",
        "rubric_ar": "درجة ممتازة: يعتمد على IAM Roles والتشفير المدار. درجة ضعيفة: يفتقر لأساسيات أمان الخدمات السحابية."
    },
    "sql": {
        "title": "Advanced SQL & Relational Databases",
        "question_en": "How do you diagnose and refactor a complex SQL analytical query that causes full table scans and high I/O latency on multi-million row tables?",
        "question_ar": "كيف تقوم بتشخيص وتحسين استعلام SQL تحليلي معقد يسبب مسحاً كاملاً للجداول (Full Table Scan) وبطئاً شديداً في قراءة الأقراص على ملايين السجلات؟",
        "model_answer_en": "Candidate should use EXPLAIN ANALYZE to identify cost bottlenecks, create composite/partial indexes, eliminate non-SARGable WHERE clauses, replace subqueries with CTEs or window functions, and consider table partitioning.",
        "model_answer_ar": "يجب أن يوضح استخدام EXPLAIN ANALYZE لمعرفة خطة التنفيذ، وإنشاء فهارس مناسبة (Indexes)، وتجنب الدوال على الأعمدة المفهرسة، واستخدام النوافذ التحليلية Window Functions وتقسيم الجداول.",
        "rubric_en": "Strong: Discusses EXPLAIN output, indexing trade-offs, and partition pruning. Weak: Only suggests adding generic indexes blindly.",
        "rubric_ar": "درجة ممتازة: يحلل خطة التنفيذ ويوازن بين الفهرسة وتكاليف الكتابة. درجة ضعيفة: يقترح إضافة فهارس عشوائية دون تشخيص."
    },
    "python": {
        "title": "Python Engineering & Concurrency",
        "question_en": "In high-throughput data processing, how do you decide between Python multiprocessing, multithreading, and asyncio, considering the Global Interpreter Lock (GIL)?",
        "question_ar": "أثناء معالجة تدفقات البيانات الضخمة، كيف تختار بين Multiprocessing و Multithreading و Asyncio في بايثون مع الأخذ في الاعتبار قفل المترجم العالمي (GIL)؟",
        "model_answer_en": "Candidate should explain GIL prevents true parallel CPU execution in threading, so CPU-bound work requires multiprocessing or Cython/C-extensions; I/O-bound tasks benefit from asyncio or threading with connection pooling.",
        "model_answer_ar": "يجب أن يوضح أن قفل GIL يمنع المعالجة المتوازية للعمليات المعتمدة على المعالج (CPU-bound) في الـ Threads، وبالتالي تتطلب Multiprocessing، بينما مهام الاتصال والشبكة (I/O-bound) تناسبها Asyncio.",
        "rubric_en": "Strong: Accurately maps CPU vs I/O workloads to multiprocessing vs asyncio. Weak: Claims multithreading speeds up heavy mathematical CPU calculations.",
        "rubric_ar": "درجة ممتازة: يميز بدقة بين مهام الذاكرة والمعالج والاتصال. درجة ضعيفة: يعتقد أن الـ Threads تسرع الحسابات الثقيلة في بايثون."
    }
}


def generate_interview_kit(candidate_name: str, job_desc: str, resume_text: str, language: str = "ar") -> Dict[str, Any]:
    """
    Generate tailored technical interview questions, expected answers, and grading rubrics
    based on the candidate's exact gap analysis and qualifications.
    """
    clean_name = candidate_name.strip() or "Candidate"
    audit = audit_cv_and_identify_gaps(resume_text, job_desc)
    align = audit.get("job_alignment") or {}

    matched_skills = align.get("matched_skills", [])
    missing_skills = align.get("missing_skills", [])
    negated_skills = align.get("negated_skills", [])
    skill_score = align.get("skill_score_percent", "0%")
    struct_missing = audit.get("struct_missing", [])

    questions: List[Dict[str, Any]] = []
    q_counter = 1

    # 1. Generate Gap Probing Questions (Missing Technologies)
    # Target top missing skills found in job requirements
    gap_targets = []
    for m in (negated_skills + missing_skills):
        m_lower = m.lower().strip()
        if m_lower not in gap_targets and len(m_lower) > 2:
            gap_targets.append(m_lower)

    for target in gap_targets[:3]:
        # Check if known tool has pre-crafted deep technical template
        matched_tool_key = next((k for k in TOOL_INTERVIEW_KNOWLEDGE if k in target or target in k), None)
        if matched_tool_key:
            tool_data = TOOL_INTERVIEW_KNOWLEDGE[matched_tool_key]
            questions.append({
                "id": q_counter,
                "type": "gap_probing",
                "category_en": "Technical Gap Probing",
                "category_ar": "فحص الفجوات التقنية الأساسية",
                "target_competency": tool_data["title"],
                "question_en": tool_data["question_en"],
                "question_ar": tool_data["question_ar"],
                "model_answer_en": tool_data["model_answer_en"],
                "model_answer_ar": tool_data["model_answer_ar"],
                "rubric_en": tool_data["rubric_en"],
                "rubric_ar": tool_data["rubric_ar"]
            })
            q_counter += 1
        else:
            # Dynamic template for other missing technologies
            clean_target = target.upper() if len(target) <= 4 else target.capitalize()
            questions.append({
                "id": q_counter,
                "type": "gap_probing",
                "category_en": "Missing Requirement Verification",
                "category_ar": "التحقق من المهارات المفقودة للوظيفة",
                "target_competency": clean_target,
                "question_en": f"The job description requires hands-on proficiency in {clean_target}, which was not clearly demonstrated in your resume. Have you worked on related tools or what is your architecture approach to implementing {clean_target} in production?",
                "question_ar": f"يتطلب الوصف الوظيفي خبرة عملية في {clean_target}، وهي غير موضحة بوضوح في سيرتك الذاتية. هل استخدمت بدائل مماثلة وما هي خطتك المعمارية لتطبيق {clean_target} في بيئة العمل؟",
                "model_answer_en": f"Candidate should demonstrate deep conceptual grasp of {clean_target}'s role in modern architecture, mention equivalent tools they have mastered, and present a concise 14-day onboarding strategy.",
                "model_answer_ar": f"يجب أن يثبت المرشح فهمه المعماري لأهمية {clean_target}، ويذكر الأدوات المكافئة التي أتقنها وخطة عملية وسريعة للتطبيق في غضون أسبوعين.",
                "rubric_en": f"Strong: Transparent about gaps while citing transferable engineering fundamentals. Weak: Feigns expertise without practical architectural depth.",
                "rubric_ar": "درجة ممتازة: شفاف بشأن نقطة ضعفه مع إثبات قدرة سريعة على التعلم والنقل التقني. درجة ضعيفة: يدعي المعرفة دون أساس علمي."
            })
            q_counter += 1

    # 2. Core Competency & Hands-on Architecture Questions (Verified Strengths)
    for m in matched_skills[:2]:
        m_lower = m.lower().strip()
        matched_tool_key = next((k for k in TOOL_INTERVIEW_KNOWLEDGE if k in m_lower or m_lower in k), None)
        if matched_tool_key and not any(q.get("target_competency") == TOOL_INTERVIEW_KNOWLEDGE[matched_tool_key]["title"] for q in questions):
            tool_data = TOOL_INTERVIEW_KNOWLEDGE[matched_tool_key]
            questions.append({
                "id": q_counter,
                "type": "strength_validation",
                "category_en": "Core Competency Deep-Dive",
                "category_ar": "التحقق العملي من المهارات المتقنة",
                "target_competency": tool_data["title"],
                "question_en": tool_data["question_en"],
                "question_ar": tool_data["question_ar"],
                "model_answer_en": tool_data["model_answer_en"],
                "model_answer_ar": tool_data["model_answer_ar"],
                "rubric_en": tool_data["rubric_en"],
                "rubric_ar": tool_data["rubric_ar"]
            })
            q_counter += 1

    # 3. Systems Design, Scale & Reliability Question
    questions.append({
        "id": q_counter,
        "type": "system_design",
        "category_en": "Architecture & Failure Recovery",
        "category_ar": "تصميم الأنظمة وإدارة الأعطال البرمجية",
        "target_competency": "System Reliability & Observability",
        "question_en": "Describe a scenario where a critical data service or API you built failed in production or faced massive data loss. How did you diagnose the root cause, mitigate immediate damage, and automate post-mortem prevention?",
        "question_ar": "اشرح موقفاً واجهت فيه عطلاً حرجاً أو فقداناً للبيانات في نظام قمت ببنائه أثناء مرحلة الإنتاج (Production). كيف قمت بتشخيص السبب الجذري ومعالجة الأثر الفوري وضمان عدم تكرار المشكلة؟",
        "model_answer_en": "Candidate should detail structured incident response: rollback/failover, analyzing distributed logs/traces (OpenTelemetry/ELK), identifying the root trigger, creating regression tests, and implementing circuit breakers or dead-letter queues.",
        "model_answer_ar": "يجب أن يشرح تسلسلاً منهجياً لمعالجة الأعطال: تشغيل الأنظمة البديلة (Failover)، وفحص السجلات الموزعة (Logs)، وتحديد السبب الجذري، وكتابة اختبارات وقائية وتطبيق قواطع الدوائر (Circuit Breakers).",
        "rubric_en": "Strong: Pragmatic, accountable, focuses on observability and automated prevention. Weak: Blames external infrastructure without systemic solutions.",
        "rubric_ar": "درجة ممتازة: مسؤول وواقعي، يركز على المراقبة والأتمتة الوقائية. درجة ضعيفة: يلقي اللوم على الخوادم دون تقديم حلول معمارية."
    })
    q_counter += 1

    # 4. Behavioral & Cross-functional Delivery Question
    questions.append({
        "id": q_counter,
        "type": "collaboration",
        "category_en": "Technical Leadership & Collaboration",
        "category_ar": "القيادة التقنية والتواصل الفعال",
        "target_competency": "Cross-Functional Engineering",
        "question_en": "How do you handle situations where non-technical product managers demand impossible delivery deadlines for complex technical pipelines? Walk us through a specific negotiation.",
        "question_ar": "كيف تتصرف عندما يطلب منك مسؤولو المنتج غير التقنيين مواعيد تسليم غير واقعية لأنظمة تقنية معقدة؟ اشرح كيف تفاوض وتصل لحل متوازن دون التضحية بجودة الكود.",
        "model_answer_en": "Candidate should show empathy and business awareness: breaking down the deliverable into an MVP (Minimum Viable Product), presenting concrete trade-offs (scope vs. timeline vs. technical debt), and using data-driven estimations.",
        "model_answer_ar": "يجب أن يظهر المرشح وعياً بمتطلبات العمل: تقسيم المشروع إلى منتج أولي (MVP)، وعرض المفاضلات بوضوح (تقليل النطاق مقابل سرعة التسليم)، والتفاوض بناءً على تقديرات تقنية واقعية.",
        "rubric_en": "Strong: Balances technical excellence with business pragmatism. Weak: Rigid confrontation or accepting unachievable work that inevitably crashes.",
        "rubric_ar": "درجة ممتازة: يوازن بين الجودة وسرعة الإنجاز بمرونة واحترافية. درجة ضعيفة: يتعنت في الرفض أو يوافق على ما لا يمكن تنفيذه."
    })

    summary_ar = (
        f"تم إعداد خطة مقابلة مخصصة للمرشح {clean_name} (نسبة التوافق: {skill_score}). "
        f"تركز الأسئلة على التحقق من {len(gap_targets)} فجوات تقنية مع فحص قدرات تصميم الأنظمة والتعامل مع الأعطال."
    )
    summary_en = (
        f"Customized interview kit compiled for {clean_name} ({skill_score} Match). "
        f"Targeted to probe {len(gap_targets)} competency gap(s) and validate system resilience under scale."
    )

    return {
        "candidate_name": clean_name,
        "skill_score_percent": skill_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "negated_skills": negated_skills,
        "struct_missing": struct_missing,
        "summary_ar": summary_ar,
        "summary_en": summary_en,
        "total_questions": len(questions),
        "questions": questions
    }
