import pytest
from main import rank_resumes, screen_candidates, display_results, JOB_DESCRIPTION, RESUMES


class TestResumeScreening:
    def test_default_dataset_ranking(self):
        """Test default job description and resumes rankings."""
        ranked = rank_resumes(JOB_DESCRIPTION, RESUMES)
        
        # Verify all candidates are accounted for
        candidate_names = [name for name, _ in ranked]
        assert set(candidate_names) == set(RESUMES.keys())
        assert len(ranked) == len(RESUMES)
        
        # Piyush is top candidate with strong Python/ML match
        assert ranked[0][0] == "Piyush"
        assert ranked[0][1] >= 0.55

    def test_ranking_is_sorted_descending(self):
        """Verify scores are in descending order."""
        ranked = rank_resumes(JOB_DESCRIPTION, RESUMES)
        scores = [score for _, score in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_scores_are_within_valid_bounds(self):
        """Verify all scores are strictly between 0.0 and 1.0."""
        ranked = rank_resumes(JOB_DESCRIPTION, RESUMES)
        for name, score in ranked:
            assert 0.0 <= score <= 1.0, f"Score for {name} ({score}) out of bounds [0, 1]"

    def test_perfect_match_score(self):
        """A resume that matches the job description exactly should achieve 1.0."""
        job = "Python Machine Learning Data Science SQL Docker"
        resumes = {
            "PerfectCandidate": "Python Machine Learning Data Science SQL Docker",
            "UnrelatedCandidate": "Cooking Baking Pastry French Cuisine Culinary",
        }
        ranked = rank_resumes(job, resumes)
        scores_dict = dict(ranked)

        assert scores_dict["PerfectCandidate"] == pytest.approx(1.0, rel=1e-3)
        assert scores_dict["UnrelatedCandidate"] == pytest.approx(0.0, abs=1e-3)
        assert ranked[0][0] == "PerfectCandidate"

    def test_stemming_variation_matching(self):
        """Verify that morphological variations (pipelines vs pipeline, building vs built) match."""
        job = "Experience building data pipelines and managing relational databases."
        resumes = {
            "StemmedMatch": "Built scalable data pipeline architecture with relational database management.",
            "Unrelated": "Gardening flowers plants landscaping."
        }
        ranked = rank_resumes(job, resumes)
        assert ranked[0][0] == "StemmedMatch"
        assert ranked[0][1] >= 0.70

    def test_data_engineering_domain(self):
        """Verify screening on real Data Engineering skills (Airflow, Spark, Kafka, SQL, ETL)."""
        job = """
        Looking for a Data Engineer with Apache Airflow, PySpark, Kafka, and SQL experience.
        Must build ETL data pipelines and deploy on AWS.
        """
        resumes = {
            "Mazen": "Data Engineer experienced in building ETL data pipelines with PySpark, Kafka streaming, and Airflow. Expert in PostgreSQL and AWS.",
            "FrontendDev": "Frontend developer with React, TypeScript, and Tailwind CSS. No data engineering or distributed systems experience."
        }
        detailed = screen_candidates(job, resumes)
        mazen_res = next(c for c in detailed if c["name"] == "Mazen")
        frontend_res = next(c for c in detailed if c["name"] == "FrontendDev")

        assert mazen_res["score"] >= 0.80
        assert mazen_res["skill_score"] >= 0.80
        assert frontend_res["score"] < 0.20
        assert len(frontend_res["negated"]) > 0

    def test_negation_penalty_applied(self):
        """
        Verify that saying 'No machine learning background' penalizes the candidate
        compared to an otherwise similar candidate without that negative statement.
        """
        job = "Machine learning engineer with Python and TensorFlow experience."
        resumes = {
            "PositiveCandidate": "Python developer with machine learning and TensorFlow experience.",
            "NegatedCandidate": "Python developer. No machine learning background. Limited TensorFlow knowledge."
        }
        ranked = rank_resumes(job, resumes)
        scores = dict(ranked)
        
        assert scores["PositiveCandidate"] > scores["NegatedCandidate"]
        assert scores["NegatedCandidate"] < 0.25

    def test_relative_qualification_ranking(self):
        """Candidate with more relevant keywords should rank strictly higher."""
        job = "Looking for Senior React developer proficient with TypeScript, Next.js, and CSS."
        resumes = {
            "CandidateHigh": "Senior React and TypeScript developer with extensive Next.js and modern CSS experience.",
            "CandidateMedium": "Junior React developer with basic JavaScript and CSS.",
            "CandidateLow": "Java backend developer with Spring Boot and Oracle database.",
        }
        ranked = rank_resumes(job, resumes)
        
        names_order = [name for name, _ in ranked]
        assert names_order[0] == "CandidateHigh"
        assert names_order[1] == "CandidateMedium"
        assert names_order[2] == "CandidateLow"

    def test_single_candidate(self):
        """Test screening when only one candidate is provided."""
        job = "Data Analyst Python SQL Tableau"
        resumes = {"Alice": "Python and SQL data analysis"}
        ranked = rank_resumes(job, resumes)
        assert len(ranked) == 1
        assert ranked[0][0] == "Alice"
        assert ranked[0][1] > 0.0

    def test_display_results_runs_without_error(self, capsys):
        """Verify display_results executes cleanly and prints expected output."""
        ranked = [("CandidateA", 0.854), ("CandidateB", 0.421)]
        display_results(ranked)
        captured = capsys.readouterr().out
        assert "AUTOMATED RESUME SCREENING RESULTS" in captured
        assert "CandidateA" in captured
        assert "CandidateB" in captured
        assert "85.40%" in captured
        assert "Top candidate: CandidateA" in captured


class TestResumeValidation:
    """Tests for CV verification and non-CV rejection."""

    def test_genuine_cv_accepted(self):
        """Verify standard resumes with experience and skills are accepted."""
        from resume_parser import is_valid_resume
        cv_text = (
            "Mazen Abd Elraheem - Software Engineer\n"
            "Email: mazen@example.com | Phone: +201012345678\n"
            "Experience: 4 years building backend systems using Python, SQL, and Docker containerization.\n"
            "Education: Bachelor of Computer Science, Cairo University.\n"
            "Skills: Python, FastAPI, Flask, PostgreSQL, Git, Redis."
        )
        is_valid, reason, details = is_valid_resume(cv_text)
        assert is_valid is True
        assert details["has_experience"] is True
        assert details["has_education"] is True
        assert details["has_skills"] is True

    def test_invoice_rejected(self):
        """Verify invoices and financial receipts are rejected as non-CV."""
        from resume_parser import is_valid_resume
        invoice = (
            "TAX INVOICE #98231\n"
            "Bill To: Global Tech Supplies LLC\n"
            "Purchase Order: PO-2026-88\n"
            "Item 1: Server rack - Unit Price: $1,200 - Subtotal: $1,200\n"
            "Item 2: Cat6 Cables - Unit Price: $150 - Subtotal: $150\n"
            "Total Amount Due: $1,350. VAT Number: 9940291.\n"
            "Payment Terms: Net 30 days."
        )
        is_valid, reason, details = is_valid_resume(invoice)
        assert is_valid is False
        assert "فاتورة" in reason or "Invoice" in reason

    def test_short_or_empty_document_rejected(self):
        """Verify short phrases and empty documents are rejected."""
        from resume_parser import is_valid_resume
        assert is_valid_resume("")[0] is False
        assert is_valid_resume("Hello, please consider my job application.")[0] is False

    def test_grocery_list_rejected(self):
        """Verify random unrelated documents without CV sections are rejected."""
        from resume_parser import is_valid_resume
        random_doc = (
            "Weekly Shopping List:\n"
            "Buy 2 cartons of organic whole milk, 1 loaf of artisan bread,\n"
            "half dozen fresh eggs, 1 kilo of red apples, granulated white sugar,\n"
            "ground Colombian coffee beans, green mint tea bags, and chocolate cookies."
        )
        is_valid, reason, details = is_valid_resume(random_doc)
        assert is_valid is False
        assert "هيكل السيرة الذاتية" in reason or "CV" in reason

    def test_api_validate_resume_endpoint_json(self):
        """Test POST /api/validate-resume with JSON payload."""
        from app import app
        client = app.test_client()

        # Valid candidate
        res = client.post("/api/validate-resume", json={
            "name": "Sarah",
            "text": "Machine Learning Engineer with 5 years experience in Python, pandas, scikit-learn. Education: BSc Computer Science."
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert data["is_valid"] is True

        # Invalid candidate
        res_inv = client.post("/api/validate-resume", json={
            "name": "SpamDoc",
            "text": "Just checking in to say hi to the recruiting team."
        })
        assert res_inv.status_code == 200
        data_inv = res_inv.get_json()
        assert data_inv["success"] is True
        assert data_inv["is_valid"] is False

    def test_api_screen_excludes_invalid_resumes(self):
        """Test POST /api/screen separates valid resumes from rejected ones."""
        from app import app
        client = app.test_client()

        payload = {
            "job_description": "Looking for Python Engineer with SQL and Git",
            "candidates": [
                {
                    "name": "Mazen",
                    "text": "Data Engineer with 4 years experience in Python, SQL databases, and Git. Education: BSc in Engineering."
                },
                {
                    "name": "InvoiceDoc",
                    "text": "INVOICE #401 Bill To: Corporation. Subtotal: $400. Total Amount Due: $450. VAT Number: 1029."
                }
            ]
        }
        res = client.post("/api/screen", json=payload)
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert len(data["ranked"]) == 1
        assert data["ranked"][0]["name"] == "Mazen"
        assert len(data["rejected"]) == 1
        assert data["rejected"][0]["name"] == "InvoiceDoc"


class TestChatAndCvGapAnalysis:
    def test_audit_cv_and_identify_gaps(self):
        """Verify that gap analysis correctly detects missing competencies and structure."""
        from resume_parser import audit_cv_and_identify_gaps

        job = "Looking for a Data Engineer with Apache Spark, Kafka, Airflow, and Snowflake."
        cv = """
        John Doe
        Email: john@example.com | Phone: +1-555-0199
        Experienced Python developer with 3 years building SQL databases and basic ETL pipelines.
        Education: BSc in Computer Science.
        Skills: Python, SQL, Git, Linux.
        """
        audit = audit_cv_and_identify_gaps(cv, job)
        assert audit["job_alignment"] is not None
        missing = audit["job_alignment"]["missing_skills"]
        # Spark, Kafka, Airflow or Snowflake should be in missing
        assert any(k in ["spark", "kafka", "airflow", "snowflake"] for k in [m.lower() for m in missing])
        assert len(audit["actionable_steps"]) > 0

    def test_generate_gap_analysis_markdown_arabic_and_english(self):
        """Verify markdown generation for both Arabic and English."""
        from resume_parser import audit_cv_and_identify_gaps, generate_gap_analysis_markdown

        job = "Python Machine Learning scikit-learn Docker"
        cv = "Python developer with Docker experience. Email: dev@example.com Phone: 123456"

        audit = audit_cv_and_identify_gaps(cv, job)
        ar_report = generate_gap_analysis_markdown(audit, language="ar")
        en_report = generate_gap_analysis_markdown(audit, language="en")

        assert "تحليل السيرة الذاتية" in ar_report
        assert "المطلوب" in ar_report
        assert "Resume Gap Analysis" in en_report

    def test_api_chat_upload_cv_text_file(self):
        """Test POST /api/chat/upload-cv parses uploaded file."""
        import io
        from app import app
        client = app.test_client()

        file_bytes = b"Alex Rivera\nEmail: alex@example.com Phone: 555-1234\nExperience: Senior React and TypeScript developer with 5 years."
        data = {
            "file": (io.BytesIO(file_bytes), "alex_resume.txt")
        }
        res = client.post("/api/chat/upload-cv", data=data, content_type="multipart/form-data")
        assert res.status_code == 200
        payload = res.get_json()
        assert payload["success"] is True
        assert "Alex Rivera" in payload["text"]
        assert payload["word_count"] > 10

    def test_api_ollama_chat_cv_gap_analysis_response(self):
        """Test POST /api/ollama/chat generates gap analysis for submitted CV."""
        from app import app
        client = app.test_client()

        payload = {
            "message": "ايه اللي ناقص في الـ CV بتاعي ومحتاج أعمل ايه؟",
            "cv_text": "Software developer with Python and Flask. Missing machine learning and cloud.",
            "context": {
                "job_description": "Data Scientist with Python, scikit-learn, TensorFlow, and AWS cloud."
            }
        }
        res = client.post("/api/ollama/chat", json=payload)
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        reply = data["reply"]
        assert "تحليل" in reply or "المهارات" in reply or "المطلوب" in reply

    def test_api_ollama_chat_ats_general_question(self):
        """Test POST /api/ollama/chat answers general ATS inquiry without requiring candidates."""
        from app import app
        client = app.test_client()

        payload = {
            "message": "ما هي أفضل نصائح لتخطي فحص الـ ATS؟",
            "context": {"job_description": "", "ranked": []}
        }
        res = client.post("/api/ollama/chat", json=payload)
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "ATS" in data["reply"] or "السير الذاتية" in data["reply"]


class TestInterviewKitService:
    def test_generate_interview_kit_unit(self):
        """Verify that interview kit generates questions for gaps and strengths."""
        from interview_service import generate_interview_kit

        job = "Looking for a Data Engineer with Apache Spark, Kafka, Airflow, and Snowflake."
        cv = "Python and SQL developer with 3 years building web apps. Education: BSc Computer Science."
        kit = generate_interview_kit(
            candidate_name="Omar",
            job_desc=job,
            resume_text=cv,
            language="ar"
        )
        assert kit["candidate_name"] == "Omar"
        assert kit["total_questions"] >= 3
        # Should have gap questions for missing spark/kafka/airflow/snowflake
        gap_qs = [q for q in kit["questions"] if q["type"] == "gap_probing"]
        assert len(gap_qs) > 0
        first_q = gap_qs[0]
        assert "question_ar" in first_q
        assert "question_en" in first_q
        assert "model_answer_ar" in first_q
        assert "rubric_ar" in first_q

    def test_api_generate_interview_kit_endpoint(self):
        """Verify POST /api/interview/generate-kit returns structured JSON kit."""
        from app import app
        client = app.test_client()

        payload = {
            "candidate_name": "Mazen Abd Elraheem",
            "job_description": "Data Engineer with PySpark, Kafka, Airflow, and AWS.",
            "resume_text": "Experienced Data Engineer in PySpark, Kafka, and Airflow.",
            "language": "ar"
        }
        res = client.post("/api/interview/generate-kit", json=payload)
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "kit" in data
        assert len(data["kit"]["questions"]) >= 2


class TestCvBuilderService:
    def test_generate_cv_from_scratch_english(self):
        """Verify generation of full ATS-compliant English CV from scratch."""
        from cv_builder_service import generate_cv_from_scratch
        from resume_parser import is_valid_resume

        data = {
            "full_name": "Tariq Mansour",
            "email": "tariq@example.com",
            "phone": "+1 (555) 019-3829",
            "target_role": "Data Engineer",
            "seniority": "Senior",
            "skills": ["Python", "SQL", "Apache Spark", "Airflow", "Kafka", "AWS", "Docker"],
            "education": "B.Sc. in Computer Science - Cairo University",
            "language": "en"
        }
        res = generate_cv_from_scratch(data)
        assert res["success"] is True
        raw_text = res["raw_text"]
        assert "Tariq Mansour" in raw_text
        assert "PROFESSIONAL SUMMARY" in raw_text
        assert "CORE TECHNICAL COMPETENCIES" in raw_text
        assert "PROFESSIONAL WORK EXPERIENCE" in raw_text

        # Verify that our genuine resume validator recognizes it as a valid CV
        is_valid, reason, _ = is_valid_resume(raw_text)
        assert is_valid is True, f"Generated CV failed validation: {reason}"

    def test_generate_cv_from_scratch_arabic(self):
        """Verify generation of full Arabic CV from scratch."""
        from cv_builder_service import generate_cv_from_scratch
        from resume_parser import is_valid_resume

        data = {
            "full_name": "طارق منصور",
            "email": "tariq@example.com",
            "phone": "+20 100 123 4567",
            "target_role": "مهندس بيانات",
            "seniority": "أول",
            "skills": ["بايثون", "سيكوال", "Spark", "Airflow", "Kafka"],
            "education": "بكالوريوس علوم الحاسب - جامعة القاهرة",
            "language": "ar"
        }
        res = generate_cv_from_scratch(data)
        assert res["success"] is True
        raw_text = res["raw_text"]
        assert "طارق منصور" in raw_text
        assert "الملخص المهني" in raw_text
        assert "المهارات التقنية" in raw_text

        # Verify validator
        is_valid, reason, _ = is_valid_resume(raw_text)
        assert is_valid is True, f"Generated Arabic CV failed validation: {reason}"

    def test_create_docx_resume_stream(self):
        """Verify generating in-memory Word document (.docx)."""
        from cv_builder_service import generate_cv_from_scratch, create_docx_resume

        cv = generate_cv_from_scratch({
            "full_name": "Sarah Miller",
            "target_role": "Data Engineer",
            "skills": ["Python", "SQL", "Spark"]
        })
        stream = create_docx_resume(cv)
        stream_bytes = stream.read()
        assert len(stream_bytes) > 2000
        # Check standard zip/docx header PK\x03\x04
        assert stream_bytes.startswith(b"PK\x03\x04")

    def test_api_cv_generate_and_export_endpoints(self):
        """Test API endpoints /api/cv/generate and /api/cv/export-docx."""
        from app import app
        client = app.test_client()

        # 1. Generate endpoint
        gen_res = client.post("/api/cv/generate", json={
            "full_name": "Karim Adel",
            "target_role": "Frontend React Developer",
            "skills": ["React", "TypeScript", "Next.js", "Tailwind CSS"],
            "language": "en"
        })
        assert gen_res.status_code == 200
        gen_data = gen_res.get_json()
        assert gen_data["success"] is True
        assert "Karim Adel" in gen_data["raw_text"]

        # 2. Export Word docx endpoint
        exp_res = client.post("/api/cv/export-docx", json=gen_data)
        assert exp_res.status_code == 200
        assert exp_res.mimetype == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        assert len(exp_res.data) > 2000


class TestVoiceAndChatCvBuilder:
    """Test Suite for Voice & Chat CV Builder extraction, generation, and API."""

    def test_parse_freeform_voice_requirements_arabic(self):
        from cv_builder_service import parse_freeform_or_voice_requirements
        spoken = "اسمي محمد محمود، مهندس بيانات خبرة 4 سنوات في بايثون وسبارك وكافكا وبوستجريس، ومعايا بكالوريوس حاسبات"
        parsed = parse_freeform_or_voice_requirements(spoken, target_job_context="Data Engineer Spark Kafka ETL")
        assert parsed["full_name"] == "محمد محمود"
        assert "بيانات" in parsed["target_role"] or "Data Engineer" in parsed["target_role"]
        assert parsed["seniority"] in ["Senior", "Mid-Level"]
        assert "python" in parsed["skills"].lower()
        assert "spark" in parsed["skills"].lower()
        assert parsed["language"] == "ar"

    def test_parse_freeform_voice_requirements_english(self):
        from cv_builder_service import parse_freeform_or_voice_requirements
        spoken = "My name is Sarah Connor. I am a Senior Frontend Developer with 5 years experience in React, TypeScript, and Next.js."
        parsed = parse_freeform_or_voice_requirements(spoken)
        assert parsed["full_name"] == "Sarah Connor"
        assert "Frontend Developer" in parsed["target_role"]
        assert parsed["seniority"] == "Senior"
        assert "react" in parsed["skills"].lower()
        assert parsed["language"] == "en"

    def test_generate_cv_from_voice_or_chat_e2e(self):
        from cv_builder_service import generate_cv_from_voice_or_chat
        from resume_parser import is_valid_resume
        spoken = "اعملي سي في بايثون وسبارك وكافكا وداتا إنجينيرينج"
        cv = generate_cv_from_voice_or_chat(spoken, target_job_context="Data Engineer ETL pipeline")
        assert cv["success"] is True
        assert len(cv["raw_text"]) > 200
        valid, msg, details = is_valid_resume(cv["raw_text"])
        assert valid is True

    def test_api_cv_generate_voice_endpoint(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/cv/generate-voice", json={
            "text": "اسمي كريم عادل، مهندس برمجيات خبرة سنتين في بايثون وفلاسك وجيت",
            "target_job": "Software Engineer Python Flask"
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert data["cv_data"]["full_name"] == "كريم عادل"
        assert "raw_text" in data

    def test_api_ollama_chat_cv_generation_intent(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/ollama/chat", json={
            "message": "اعملي سي في مهندس بيانات عندي خبرة في بايثون وسبارك",
            "context": {"job_description": "Data Engineer Spark Kafka"}
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert data.get("is_cv_generation") is True
        assert "cv_data" in data
        assert "Data Engineer" in data["cv_data"]["target_role"] or "بيانات" in data["cv_data"]["target_role"]


class TestUnknownQuestionAndMultiMajor:
    """Verify unknown-question database response and multi-major support."""

    def test_unknown_question_english_not_in_database(self):
        from app import generate_smart_recruitment_reply
        reply = generate_smart_recruitment_reply("What is the capital of France?", "", [])
        assert "not in the database" in reply.lower()

    def test_unknown_question_arabic_not_in_database(self):
        from app import generate_smart_recruitment_reply
        reply = generate_smart_recruitment_reply("ما هي عاصمة فرنسا؟", "", [])
        assert "غير موجود في قاعدة البيانات" in reply

    def test_chat_endpoint_unknown_question(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/ollama/chat", json={
            "message": "Who won the 2022 World Cup?",
            "context": {}
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "not in the database" in data["reply"].lower()
        assert data.get("in_database") is False

    def test_majors_inquiry_in_chat(self):
        from app import generate_smart_recruitment_reply
        reply = generate_smart_recruitment_reply("What majors do you support?", "", [])
        assert "Engineering" in reply
        assert "Healthcare" in reply
        assert "Finance" in reply

    def test_non_cs_screening_finance_and_healthcare(self):
        from main import rank_resumes
        job_desc = "Registered Nurse with Patient Care, EHR, Triage, BLS and ACLS"
        resumes = {
            "Nurse Salma": "Registered Nurse with 5 years Patient Care, EHR, Triage, BLS, ACLS.",
            "Dev Alex": "Frontend React and TypeScript developer."
        }
        ranked = rank_resumes(job_desc, resumes)
        assert ranked[0][0] == "Nurse Salma"
        assert ranked[0][1] > ranked[1][1]

    def test_non_cs_cv_builder_civil_engineer(self):
        from cv_builder_service import generate_cv_from_scratch
        from resume_parser import is_valid_resume
        cv = generate_cv_from_scratch({
            "full_name": "Youssef Ibrahim",
            "target_role": "Civil Engineer",
            "skills": ["AutoCAD", "Revit", "SAP2000", "OSHA"],
            "language": "en"
        })
        assert cv["success"] is True
        assert "Civil" in cv["raw_text"]
        assert "AutoCAD" in cv["raw_text"]
        is_valid, _, _ = is_valid_resume(cv["raw_text"])
        assert is_valid is True

    def test_non_cs_interview_kit_finance(self):
        from interview_service import generate_interview_kit
        kit = generate_interview_kit(
            candidate_name="Nadia Hassan",
            job_desc="Senior Financial Analyst with IFRS, Financial Modeling, Excel, and Budgeting",
            resume_text="Financial Analyst experienced in Excel and Budgeting. No IFRS experience.",
            language="en"
        )
        assert kit["total_questions"] >= 3
        titles = " ".join(q.get("target_competency", "") for q in kit["questions"])
        assert "IFRS" in titles or "Audit" in titles

    def test_api_cv_generate_with_explicit_major(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/cv/generate", json={
            "full_name": "Salma Nabil",
            "major": "healthcare",
            "target_role": "Registered Nurse",
            "skills": [],
            "language": "en"
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        assert "Patient Care" in data["raw_text"]
        assert "Nursing" in data["raw_text"]

    def test_api_cv_generate_marketeer_ignores_unrelated_step1_job(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/cv/generate", json={
            "full_name": "Mazen Abd Elraheem",
            "major": "auto",
            "target_role": "Marketeer",
            "skills": "",
            "education": "B.Sc. in Computer Science & Information Systems - Cairo University",
            "target_job": "Data Engineer with Python, SQL, Apache Spark, Airflow, Kafka",
            "language": "en"
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        raw = data["raw_text"]
        assert "Marketeer" in raw
        assert "SEO" in raw or "Google Ads" in raw
        assert "Apache Spark" not in raw
        assert "Marketing" in raw

    def test_api_cv_templates_and_all_45_roles(self):
        from app import app
        from cv_builder_service import detect_major_domain
        client = app.test_client()
        res = client.get("/api/cv/templates")
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        templates = data["templates"]
        assert len(templates) == 45
        majors = {t["major"] for t in templates}
        assert majors == {"tech", "engineering", "healthcare", "finance", "marketing", "law", "education", "design"}
        for t in templates:
            detected = detect_major_domain(t["role_en"], [t["skills"]], t["edu_en"])
            assert detected == t["major"], f"Template {t['role_en']} detected {detected} != {t['major']}"

    def test_api_cv_generate_with_dynamic_user_expertise_and_clean_skills(self):
        from app import app
        client = app.test_client()
        res = client.post("/api/cv/generate", json={
            "full_name": "Nadia Hassan",
            "major": "law",
            "target_role": "Legal Counsel",
            "skills": "Contract Drafting, Legal Research, Corporate Law",
            "experiences": [
                {
                    "title": "Senior Legal Counsel",
                    "company": "Nile Corporate Law Partners",
                    "period": "2021 - Present",
                    "bullets": [
                        "Drafted and negotiated 120+ commercial SaaS and vendor agreements.",
                        "Led regulatory compliance audits across MENA operations."
                    ]
                }
            ],
            "target_job": "Data Engineer with Python, Apache Spark, Airflow, Kafka",
            "include_job_skills": False,
            "language": "en"
        })
        assert res.status_code == 200
        data = res.get_json()
        assert data["success"] is True
        raw = data["raw_text"]
        assert "Nile Corporate Law Partners" in raw
        assert "Drafted and negotiated 120+ commercial SaaS and vendor agreements." in raw
        assert "Apache Spark" not in raw
        assert "data pipeline" not in raw.lower()
        assert data["preview_sections"]["skills"] == ["Contract Drafting", "Legal Research", "Corporate Law"]





