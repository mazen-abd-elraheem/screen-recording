"""
Automated Resume Screening - Web Application
Flask backend serving an interactive UI for screening and ranking resumes.
"""

import os
import sys
import re
import requests
from flask import Flask, render_template, request, jsonify, send_file
from main import rank_resumes, screen_candidates
from resume_parser import (
    extract_text_from_file,
    analyze_keyword_matches,
    is_valid_resume,
    audit_cv_and_identify_gaps,
    generate_gap_analysis_markdown
)
from voice_service import process_voice_command, generate_audio_speech, transcribe_audio_file
from interview_service import generate_interview_kit
from cv_builder_service import (
    ATS_ROLE_TEMPLATES,
    generate_cv_from_scratch,
    create_docx_resume,
    generate_cv_from_voice_or_chat,
    parse_freeform_or_voice_requirements
)

# Ensure UTF-8 output
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
app.jinja_env.auto_reload = True

PRESET_JOBS = [
    {
        "id": "data-engineer",
        "title": "Data Engineer (Spark, Airflow, Kafka, ETL, SQL)",
        "job_desc": (
            "We are seeking an experienced Data Engineer to design, build and maintain scalable ETL data pipelines.\n"
            "Requirements:\n"
            "- Hands-on experience with Apache Airflow, Apache Spark / PySpark, and Kafka\n"
            "- Strong proficiency in Python and SQL (PostgreSQL, BigQuery, Snowflake)\n"
            "- Experience building automated data pipelines, data warehousing, and ETL architectures\n"
            "- Knowledge of cloud infrastructure (AWS or GCP), Docker, and Git version control"
        ),
        "candidates": [
            {
                "name": "Mazen Abd Elraheem",
                "text": "Data Engineer with 4 years experience building automated ETL data pipelines using PySpark, Kafka streaming, and Airflow orchestration. Expert in PostgreSQL, SQL data warehousing, and AWS cloud services. Proficient in Docker and Git."
            },
            {
                "name": "Sarah Al-Mansoor",
                "text": "Machine Learning Engineer with 5 years experience in Python, scikit-learn, pandas, NumPy, and Flask REST APIs. Skilled in PostgreSQL, Git, and Docker."
            },
            {
                "name": "Alex Rivera",
                "text": "Lead Frontend Developer specializing in React, Next.js, TypeScript, and modern CSS. No data engineering or distributed computing background."
            }
        ]
    },
    {
        "id": "ml-python",
        "title": "Python & Machine Learning Engineer",
        "job_desc": (
            "We are seeking an experienced Python Developer with machine learning expertise.\n"
            "Requirements:\n"
            "- Strong proficiency in Python, scikit-learn, pandas, and NumPy\n"
            "- Experience building REST APIs using Flask or FastAPI\n"
            "- Knowledge of SQL databases (PostgreSQL/MySQL) and Git version control\n"
            "- Exposure to Docker containerization and cloud deployments is a plus"
        ),
        "candidates": [
            {
                "name": "Piyush",
                "text": "Python developer with 3 years of experience. Skilled in scikit-learn, pandas, NumPy and Flask. Built multiple RESTful APIs. Familiar with PostgreSQL and version control with Git."
            },
            {
                "name": "Riya",
                "text": "Full-stack Python developer. Uses Flask, scikit-learn, pandas, and NumPy daily. Strong SQL skills, active Git user, builds data pipelines."
            },
            {
                "name": "Suchak",
                "text": "Data scientist with expertise in machine learning, TensorFlow, pandas, and NumPy. Published research in NLP. Comfortable with Python and Git."
            },
            {
                "name": "Nikhil",
                "text": "Java backend developer with Spring Boot. Limited Python experience. Worked with SQL databases and REST APIs extensively."
            },
            {
                "name": "Tippsy",
                "text": "Front-end developer experienced in React, JavaScript, HTML and CSS. Some Python scripting knowledge. No machine learning background."
            }
        ]
    },
    {
        "id": "frontend-react",
        "title": "Senior Frontend React Developer",
        "job_desc": (
            "Looking for a Senior Frontend Developer to lead client web development.\n"
            "Requirements:\n"
            "- Expert in React, TypeScript, Next.js, and modern JavaScript (ES6+)\n"
            "- Proficient in Tailwind CSS, responsive layouts, and UI animations\n"
            "- Experience with state management (Redux / Zustand) and REST API integration\n"
            "- Familiarity with Git, automated testing (Jest/Cypress), and CI/CD"
        ),
        "candidates": [
            {
                "name": "Alex Rivera",
                "text": "Lead Frontend Developer with 4 years in React, Next.js, TypeScript, and Tailwind CSS. Built responsive web applications and integrated REST APIs."
            },
            {
                "name": "Tariq Aziz",
                "text": "Full-stack engineer with React, Node.js, Express, MongoDB, and basic TypeScript knowledge. Experienced in building responsive landing pages."
            },
            {
                "name": "Sarah Al-Mansoor",
                "text": "Machine Learning Engineer specializing in Python, TensorFlow, scikit-learn, pandas, and data visualization. Basic HTML/CSS knowledge."
            }
        ]
    },
    {
        "id": "finance-analyst",
        "title": "Financial Analyst & Accountant (IFRS, Excel, Modeling)",
        "job_desc": (
            "We are seeking a Financial Analyst & Senior Accountant to manage financial reporting and forecasting.\n"
            "Requirements:\n"
            "- Strong proficiency in Financial Modeling, Valuation, Budgeting, and Forecasting\n"
            "- Expert in Excel (Pivot Tables, VBA) and ERP systems (SAP or Oracle)\n"
            "- Deep knowledge of IFRS, GAAP, auditing, and regulatory compliance\n"
            "- CFA or CPA certification is a strong plus"
        ),
        "candidates": [
            {
                "name": "Nadia Hassan",
                "text": "Senior Financial Analyst with 5 years experience in Financial Modeling, Valuation, Budgeting, and Forecasting. Expert in Excel, SAP ERP, IFRS, and GAAP reporting. CFA Level II candidate."
            },
            {
                "name": "Karim Mansour",
                "text": "Staff Accountant experienced in GAAP auditing, Excel Pivot Tables, and monthly reconciliations. Familiar with Oracle ERP. No financial modeling or valuation experience."
            },
            {
                "name": "Alex Rivera",
                "text": "Frontend Web Developer specializing in React and TypeScript. No accounting, IFRS, or financial analysis background."
            }
        ]
    },
    {
        "id": "civil-engineer",
        "title": "Civil & Structural Engineer (AutoCAD, Revit, SAP2000)",
        "job_desc": (
            "Looking for a Civil & Structural Engineer to oversee structural design and site execution.\n"
            "Requirements:\n"
            "- Hands-on proficiency in AutoCAD, Revit (BIM), and SAP2000 or ETABS\n"
            "- Experience in structural analysis, site supervision, and quantity surveying\n"
            "- Knowledge of Project Management, OSHA workplace safety, and quality assurance\n"
            "- Strong coordination with contractors and multidisciplinary teams"
        ),
        "candidates": [
            {
                "name": "Eng. Youssef Ibrahim",
                "text": "Civil & Structural Engineer with 6 years experience in structural analysis, AutoCAD, Revit BIM, SAP2000, and ETABS. Managed site supervision, quantity surveying, and OSHA safety compliance."
            },
            {
                "name": "Omar Farouk",
                "text": "Site Engineer experienced in AutoCAD drafting, project management, and contractor coordination. Limited structural analysis and no Revit BIM experience."
            },
            {
                "name": "Riya Patel",
                "text": "Python and Machine Learning Developer with Flask and SQL experience. No civil engineering or AutoCAD background."
            }
        ]
    },
    {
        "id": "healthcare-nurse",
        "title": "Registered Nurse & Clinical Care (Patient Care, EHR, BLS)",
        "job_desc": (
            "Seeking a Registered Nurse (RN) to deliver high-quality clinical patient care.\n"
            "Requirements:\n"
            "- Proven experience in Patient Care, Triage, and Clinical Assessment\n"
            "- Proficiency in Electronic Health Records (EHR / EMR) and clinical documentation\n"
            "- Active BLS and ACLS certifications with strict infection control standards\n"
            "- Experience in pharmacology and medication administration"
        ),
        "candidates": [
            {
                "name": "Dr. Salma Nabil",
                "text": "Registered Clinical Nurse with 5 years ICU experience in Patient Care, Triage, Clinical Assessment, and medication administration. Certified in BLS and ACLS. Proficient in EHR / EMR documentation and infection control."
            },
            {
                "name": "Heba Tarek",
                "text": "Junior Clinic Nurse with 2 years experience in patient care, vital signs, and BLS. Limited EHR experience and no ACLS certification."
            },
            {
                "name": "Mazen Abd Elraheem",
                "text": "Data Engineer specializing in PySpark, Kafka, and Airflow. No clinical nursing or healthcare background."
            }
        ]
    },
    {
        "id": "digital-marketing",
        "title": "Digital Marketing & Growth Specialist (SEO, Ads, GA4)",
        "job_desc": (
            "We are hiring a Digital Marketing Specialist to drive organic and paid growth.\n"
            "Requirements:\n"
            "- Hands-on experience with SEO, SEM, Google Ads (PPC), and Content Strategy\n"
            "- Proficient in Google Analytics (GA4), market research, and conversion optimization\n"
            "- Experience managing CRM workflows (HubSpot or Salesforce) and social media campaigns\n"
            "- Strong copywriting and brand management skills"
        ),
        "candidates": [
            {
                "name": "Lina Adel",
                "text": "Digital Marketing Specialist with 4 years in SEO, Google Ads (PPC), Content Strategy, and GA4 analytics. Managed HubSpot CRM campaigns, social media, and brand management."
            },
            {
                "name": "Ziad Sami",
                "text": "Social Media Coordinator with experience in content creation and market research. Limited SEO and no Google Analytics (GA4) or CRM experience."
            },
            {
                "name": "Nikhil Sharma",
                "text": "Java Backend Developer with Spring Boot and SQL. No digital marketing or SEO background."
            }
        ]
    }
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/presets", methods=["GET"])
def get_presets():
    return jsonify(PRESET_JOBS)


def format_enriched_results(detailed_candidates, resumes):
    """Format screened candidates into detailed frontend presentation dicts."""
    results = []
    for rank, c in enumerate(detailed_candidates, start=1):
        name = c["name"]
        score = c["score"]
        resume_text = resumes.get(name, "")
        snippet = resume_text[:220] + ("..." if len(resume_text) > 220 else "")

        # Tier categorization (Calibrated Realistic Ranges)
        if score >= 0.65:
            tier = "high"
            badge = "High Match"
        elif score >= 0.35:
            tier = "medium"
            badge = "Moderate Fit"
        else:
            tier = "low"
            badge = "Low Match"

        results.append({
            "rank": rank,
            "name": name,
            "score": round(float(score), 4),
            "score_percent": f"{score * 100:.1f}%",
            "skill_match_percent": f"{c.get('skill_score', score) * 100:.1f}%",
            "context_match_percent": f"{c.get('context_score', score) * 100:.1f}%",
            "skills_ratio": f"{c.get('matched_count', 0)} of {c.get('total_competencies', 0)} skills found",
            "tier": tier,
            "badge": badge,
            "matched_keywords": c.get("matched", [])[:15],
            "missing_keywords": c.get("missing", [])[:15],
            "negated_keywords": c.get("negated", [])[:10],
            "snippet": snippet,
            "char_count": len(resume_text)
        })
    return results


@app.route("/api/validate-resume", methods=["POST"])
def validate_resume():
    """
    Validates uploaded file(s) or raw candidate text to determine if it's a genuine CV.
    Returns validation status, reason, and metadata.
    """
    try:
        # 1. Check if files were uploaded via multipart/form-data
        if "file" in request.files or "files[]" in request.files:
            files = request.files.getlist("files[]")
            if not files and "file" in request.files:
                files = [request.files.get("file")]

            results = []
            for file in files:
                if file and file.filename:
                    fname = file.filename
                    try:
                        text = extract_text_from_file(file, fname)
                        is_valid, reason, details = is_valid_resume(text)
                        results.append({
                            "filename": fname,
                            "is_valid": is_valid,
                            "reason": reason,
                            "word_count": details.get("word_count", 0),
                            "sections": details.get("sections_found", [])
                        })
                    except Exception as extract_err:
                        results.append({
                            "filename": fname,
                            "is_valid": False,
                            "reason": f"تعذر استخراج النصوص من الملف ({str(extract_err)})",
                            "word_count": 0,
                            "sections": []
                        })

            return jsonify({
                "success": True,
                "results": results,
                "all_valid": all(r["is_valid"] for r in results) if results else False
            })

        # 2. Check if JSON text was sent
        data = request.get_json(silent=True) or {}
        text = data.get("text", "")
        name = data.get("name", "Candidate")
        is_valid, reason, details = is_valid_resume(text)
        return jsonify({
            "success": True,
            "name": name,
            "is_valid": is_valid,
            "reason": reason,
            "word_count": details.get("word_count", 0),
            "sections": details.get("sections_found", [])
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/screen", methods=["POST"])
def screen_resumes():
    try:
        rejected_candidates = []
        resumes = {}

        # Check if form data or JSON
        if request.is_json:
            data = request.get_json()
            job_desc = data.get("job_description", "").strip()
            raw_candidates = data.get("candidates", [])
            for c in raw_candidates:
                name = c.get("name", "").strip()
                text = c.get("text", "").strip()
                if name and text:
                    is_valid, reason, details = is_valid_resume(text)
                    if is_valid:
                        resumes[name] = text
                    else:
                        rejected_candidates.append({
                            "name": name,
                            "filename": name,
                            "reason": reason,
                            "word_count": details.get("word_count", 0)
                        })
        else:
            job_desc = request.form.get("job_description", "").strip()

            # Parse text candidates
            names = request.form.getlist("candidate_names[]")
            texts = request.form.getlist("candidate_texts[]")
            for name, text in zip(names, texts):
                if name.strip() and text.strip():
                    is_valid, reason, details = is_valid_resume(text.strip())
                    if is_valid:
                        resumes[name.strip()] = text.strip()
                    else:
                        rejected_candidates.append({
                            "name": name.strip(),
                            "filename": name.strip(),
                            "reason": reason,
                            "word_count": details.get("word_count", 0)
                        })

            # Parse uploaded files (.pdf, .docx, .txt)
            files = request.files.getlist("files[]")
            for file in files:
                if file and file.filename:
                    fname = file.filename
                    cand_name = os.path.splitext(fname)[0]
                    try:
                        extracted_text = extract_text_from_file(file, fname)
                        if extracted_text.strip():
                            is_valid, reason, details = is_valid_resume(extracted_text)
                            if is_valid:
                                resumes[cand_name] = extracted_text
                            else:
                                rejected_candidates.append({
                                    "name": cand_name,
                                    "filename": fname,
                                    "reason": reason,
                                    "word_count": details.get("word_count", 0)
                                })
                    except Exception as extract_err:
                        rejected_candidates.append({
                            "name": cand_name,
                            "filename": fname,
                            "reason": f"تعذر استخراج النصوص من الملف ({str(extract_err)})",
                            "word_count": 0
                        })

        if not job_desc:
            return jsonify({"error": "Job description cannot be empty."}), 400

        if not resumes:
            reasons_summary = " | ".join(f"{r['filename']}: {r['reason']}" for r in rejected_candidates)
            error_msg = f"لم يتم قبول أي ملف كسيرة ذاتية صالحة. {reasons_summary}" if rejected_candidates else "Please provide at least one valid candidate resume or upload a valid CV file."
            return jsonify({
                "error": error_msg,
                "rejected": rejected_candidates
            }), 400

        # Run Universal Screening Engine
        detailed_candidates = screen_candidates(job_desc, resumes)
        results = format_enriched_results(detailed_candidates, resumes)

        return jsonify({
            "success": True,
            "total_candidates": len(results),
            "top_candidate": results[0]["name"] if results else None,
            "ranked": results,
            "rejected": rejected_candidates,
            "total_rejected": len(rejected_candidates)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/voice/interact", methods=["POST"])
def voice_interact():
    """
    Accepts user audio recording (or voice text fallback), transcribes it,
    understands intent (screen candidates, update job description, load preset, query),
    executes action, and returns both text and audio recording response (record back to user).
    """
    try:
        # 1. Extract audio if provided
        audio_file = None
        if "audio" in request.files:
            audio_file = request.files["audio"]
        elif "file" in request.files:
            audio_file = request.files["file"]

        # 2. Extract fallback text or language
        fallback_text = ""
        language = "auto"
        job_desc = ""
        resumes = {}

        if request.is_json:
            data = request.get_json() or {}
            fallback_text = data.get("text", data.get("fallback_text", ""))
            language = data.get("language", "auto")
            job_desc = data.get("job_description", "").strip()
            candidates = data.get("candidates", [])
            for c in candidates:
                n = c.get("name", "").strip()
                t = c.get("text", "").strip()
                if n and t:
                    resumes[n] = t
        else:
            fallback_text = request.form.get("text", request.form.get("fallback_text", "")).strip()
            language = request.form.get("language", "auto")
            job_desc = request.form.get("job_description", "").strip()

            # Parse text candidates
            names = request.form.getlist("candidate_names[]")
            texts = request.form.getlist("candidate_texts[]")
            for name, text in zip(names, texts):
                if name.strip() and text.strip():
                    resumes[name.strip()] = text.strip()

        # If candidates are empty but preset was specified or default can be used
        if not resumes and not job_desc:
            # Check default preset
            default_p = PRESET_JOBS[0]
            job_desc = default_p["job_desc"]
            resumes = {c["name"]: c["text"] for c in default_p["candidates"]}

        # Process voice interaction
        voice_result = process_voice_command(
            audio_file_or_bytes=audio_file,
            fallback_text=fallback_text,
            current_job_desc=job_desc,
            current_candidates=resumes,
            language=language
        )

        response_payload = {
            "success": voice_result.get("success", False),
            "transcribed_text": voice_result.get("transcribed_text", ""),
            "response_text": voice_result.get("response_text", ""),
            "audio_base64": voice_result.get("audio_base64"),
            "audio_format": voice_result.get("audio_format", "mp3"),
            "action": voice_result.get("action", "none"),
            "action_data": voice_result.get("action_data", {})
        }

        # If action was screen, enrich ranking results for frontend leaderboard
        if voice_result.get("action") == "screen":
            action_data = voice_result.get("action_data", {})
            detailed_candidates = action_data.get("ranked", [])
            enriched = format_enriched_results(detailed_candidates, resumes)
            response_payload["ranked"] = enriched
            response_payload["total_candidates"] = len(enriched)
            response_payload["top_candidate"] = enriched[0]["name"] if enriched else None

        return jsonify(response_payload)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/voice/speak", methods=["POST"])
def voice_speak():
    """
    Generate speech audio for any given text.
    Returns base64 audio data URI.
    """
    try:
        data = request.get_json() if request.is_json else request.form
        text = (data.get("text") or "").strip()
        language = data.get("language", "en")

        if not text:
            return jsonify({"success": False, "error": "No text provided."}), 400

        result = generate_audio_speech(text, language=language)
        return jsonify(result)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/voice/transcribe", methods=["POST"])
def voice_transcribe():
    """
    Transcribe an uploaded audio recording into text.
    """
    try:
        audio_file = request.files.get("audio") or request.files.get("file")
        if not audio_file:
            return jsonify({"success": False, "error": "No audio file provided."}), 400

        language = request.form.get("language", "auto")
        result = transcribe_audio_file(audio_file, language=language)
        return jsonify(result)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/interview/generate-kit", methods=["POST"])
def api_generate_interview_kit():
    """
    Generate tailored technical interview questions, model answers, and grading rubrics
    based on the candidate's exact CV gap analysis and job requirements.
    """
    try:
        data = request.get_json(force=True) if request.is_json else request.form
        candidate_name = (data.get("candidate_name") or data.get("name") or "Candidate").strip()
        job_desc = (data.get("job_description") or "").strip()
        resume_text = (data.get("resume_text") or data.get("cv_text") or "").strip()
        language = data.get("language", "ar")

        # If resume_text not passed, try to look up candidate in preset jobs or fallback
        if not resume_text:
            for job in PRESET_JOBS:
                for c in job.get("candidates", []):
                    if c.get("name", "").strip().lower() == candidate_name.lower():
                        resume_text = c.get("text", "")
                        if not job_desc:
                            job_desc = job.get("job_desc", "")
                        break
                if resume_text:
                    break

        if not job_desc:
            job_desc = "Software / Data Engineer with Python, SQL, and Cloud infrastructure."

        kit = generate_interview_kit(
            candidate_name=candidate_name,
            job_desc=job_desc,
            resume_text=resume_text,
            language=language
        )
        return jsonify({
            "success": True,
            "kit": kit
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/cv/templates", methods=["GET"])
def api_get_cv_templates():
    """Return all supported ATS role templates grouped across majors."""
    return jsonify({"success": True, "templates": ATS_ROLE_TEMPLATES})


@app.route("/api/cv/generate", methods=["POST"])
def api_generate_cv_from_scratch():
    """
    Generate a full, ATS-optimized, metric-driven CV from scratch based on user input.
    """
    try:
        data = request.get_json(force=True) if request.is_json else request.form
        result = generate_cv_from_scratch(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/cv/generate-voice", methods=["POST"])
def api_generate_cv_from_voice():
    """
    Generate an ATS-ready CV directly from unstructured voice transcripts or chat prompts.
    """
    try:
        data = request.get_json(force=True) if request.is_json else request.form
        text = (data.get("text") or data.get("prompt") or "").strip()
        job_context = (data.get("target_job") or data.get("job_description") or "").strip()
        language = (data.get("language") or "auto").strip()
        if not text:
            return jsonify({"success": False, "error": "No voice text or prompt provided."}), 400

        cv_data = generate_cv_from_voice_or_chat(text, job_context, language)

        audio_b64 = None
        try:
            is_ar = (cv_data.get("language") == "ar")
            summary_speech = (
                f"تم إنشاء السيرة الذاتية بنجاح لـ {cv_data.get('full_name')} في دور {cv_data.get('target_role')}."
                if is_ar else
                f"Successfully generated ATS resume for {cv_data.get('full_name')} as {cv_data.get('target_role')}."
            )
            audio_obj = generate_audio_speech(summary_speech, language="ar" if is_ar else "en")
            if audio_obj.get("success"):
                audio_b64 = audio_obj.get("audio_base64")
        except Exception:
            pass

        return jsonify({
            "success": True,
            "cv_data": cv_data,
            "raw_text": cv_data.get("raw_text"),
            "audio_base64": audio_b64
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/cv/export-docx", methods=["POST"])
def api_export_cv_docx():
    """
    Export the generated CV as an ATS-formatted Microsoft Word (.docx) document.
    """
    try:
        data = request.get_json(force=True) if request.is_json else request.form
        cv_data = data.get("cv") or data
        full_name = cv_data.get("full_name") or cv_data.get("preview_sections", {}).get("full_name") or "Candidate"
        clean_name = re.sub(r"[^\w\-]", "_", full_name)

        docx_stream = create_docx_resume(cv_data)
        return send_file(
            docx_stream,
            as_attachment=True,
            download_name=f"{clean_name}_Resume.docx",
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================================
# Voice Tutorial Speaker & Ollama Chatbot Service
# ============================================================================

TUTORIAL_TEXT_EN = (
    "Welcome to the Automated Resume Screening Platform. "
    "Here is how to use the system in four simple steps. "
    "Step one: Define your job requirements in the Job Description box, or click the microphone icon to dictate them. "
    "Step two: Add candidate resumes. You can enter text profiles or upload PDF, Word, and text documents. "
    "Step three: Click Screen and Rank Resumes, or speak your command using the Voice Screener. "
    "Our Universal NLP Engine scores candidates using an eighty percent skill match weight, a twenty percent calibrated context score, and deducts points for disclaimed skills. "
    "Step four: Review the ranked leaderboard, listen to the spoken winner evaluation, and use our Ollama AI chatbot to ask in-depth questions or generate interview questions. "
    "You are all set to begin!"
)

TUTORIAL_TEXT_AR = (
    "مرحباً بك في منصة فرز السير الذاتية الآلية. "
    "إليك كيفية استخدام النظام في أربع خطوات سهلة. "
    "الخطوة الأولى: حدد متطلبات الوظيفة في صندوق الوصف الوظيفي، أو اضغط زر الميكروفون لإملائها صوتياً. "
    "الخطوة الثانية: أضف السير الذاتية للمرشحين كنصوص، أو ارفع ملفات بي دي إف ووورد. "
    "الخطوة الثالثة: اضغط على زر فرز وترتيب السير الذاتية، أو استخدم المساعد الصوتي لفرزها بالصوت. "
    "يقوم محرك المعالجة اللغوية بتقييم المرشحين بناءً على ثمانين بالمائة للمهارات وعشرين بالمائة للسياق، مع خصم للمهارات المنفية. "
    "الخطوة الرابعة: استعرض لوحة النتائج واستمع لتقييم المرشح الأول، وتحدث مع مساعد أولاما الذكي للحصول على تحليلات وأسئلة مقابلات مخصصة. "
    "نتمنى لك تجربة موفقة!"
)

TUTORIAL_STEPS_EN = [
    {
        "step": 1,
        "title": "Define Job Requirements",
        "description": "Write or dictate the target competencies and skills needed for the open position."
    },
    {
        "step": 2,
        "title": "Ingest Candidate Resumes",
        "description": "Paste candidate text profiles or drag & drop multi-page PDF, Word (.docx), and TXT files."
    },
    {
        "step": 3,
        "title": "Screen with Universal NLP",
        "description": "The engine normalizes terms with Porter Stemmer, maps technical aliases, and computes calibrated hybrid scores."
    },
    {
        "step": 4,
        "title": "Leaderboard & Ollama Assistant",
        "description": "Review ranked candidate cards, listen to audio reviews, and ask the local Ollama AI for interview questions."
    }
]

TUTORIAL_STEPS_AR = [
    {
        "step": 1,
        "title": "تحديد متطلبات الوظيفة",
        "description": "اكتب أو أملِ متطلبات الوظيفة والمهارات المستهدفة مثل بايثون، سيكول، سبارك، ودوكر."
    },
    {
        "step": 2,
        "title": "إدخال السير الذاتية",
        "description": "الصق نصوص المرشحين أو اسحب وأفلت ملفات الـ PDF أو Word (.docx) مباشرة."
    },
    {
        "step": 3,
        "title": "الفرز بمحرك المعالجة اللغوية",
        "description": "توحيد جذور الكلمات بـ Porter Stemming ومعايرة النسب بدون أي تخفيف أو تحيز."
    },
    {
        "step": 4,
        "title": "لوحة الصدارة ومساعد أولاما الذكي",
        "description": "استعراض الترتيب وسماع المراجعة الصوتية ومحاورة المساعد الذكي لتوليد أسئلة المقابلات."
    }
]

OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")


@app.route("/api/chat/upload-cv", methods=["POST"])
def chat_upload_cv():
    """
    Directly parse and extract text from an uploaded CV file (.pdf, .docx, .txt) for the chat assistant.
    """
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "error": "لم يتم إرفاق أي ملف (No file uploaded)."}), 400
        file = request.files["file"]
        if not file or not file.filename:
            return jsonify({"success": False, "error": "اسم الملف غير صالح (Invalid file)."}), 400

        fname = file.filename
        extracted_text = extract_text_from_file(file, fname)
        if not extracted_text.strip():
            return jsonify({"success": False, "error": "الملف فارغ أو تعذر قراءة النصوص منه (File contains no readable text)."}), 400

        is_valid, reason, details = is_valid_resume(extracted_text)
        return jsonify({
            "success": True,
            "filename": fname,
            "text": extracted_text,
            "is_valid_cv": is_valid,
            "validation_reason": reason,
            "word_count": len(extracted_text.split())
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def generate_smart_recruitment_reply(user_query: str, job_desc: str, candidates: list, cv_text: str = "") -> str:
    """
    Intelligent analytical engine for recruitment, CV audit, gap analysis, and talent consulting.
    Handles general CV questions, specific CV audits (uploaded/pasted/selected candidate),
    and candidate screening insights with bilingual support (Arabic and English).
    """
    clean_query = (user_query or "").strip()
    q_lower = clean_query.lower()
    is_ar = bool(re.search(r"[\u0600-\u06FF]", clean_query))

    # 1. Direct CV provided or attached for gap analysis
    effective_cv = cv_text.strip() if cv_text else ""
    if not effective_cv and len(clean_query.split()) >= 30 and any(k in q_lower for k in ["experience", "education", "skills", "خبرة", "مهارات", "تعليم"]):
        effective_cv = clean_query

    if effective_cv:
        audit = audit_cv_and_identify_gaps(effective_cv, job_desc)
        return generate_gap_analysis_markdown(audit, language="ar" if is_ar else "en")

    # 2. Check if user is asking about a specific candidate in the leaderboard
    if candidates:
        for c in candidates:
            c_name = c.get("name", "")
            if c_name and c_name.lower() in q_lower:
                c_score = c.get("score_percent", "N/A")
                matched = c.get("matched_keywords", [])
                missing = c.get("missing_keywords", [])
                negated = c.get("negated_keywords", [])

                if is_ar:
                    return (
                        f"### تقرير تقييم المرشح: **{c_name}** (نسبة التوافق: {c_score})\n\n"
                        f"- **المهارات المطابقة للوظيفة**: {', '.join(matched[:6]) or 'لا توجد'}\n"
                        f"- **المهارات الناقصة والمطلوبة**: {', '.join(missing[:6]) or 'مستوفٍ لكافة المتطلبات'}\n"
                        f"- **المهارات المنفية**: {', '.join(negated) or 'لا يوجد مهارات منفية'}\n\n"
                        f"**المطلوب من {c_name} للتأهل الكامل**:\n"
                        f"1. إثبات الكفاءة في التقنيات الناقصة ({', '.join(missing[:3]) or 'الخبرات المعمارية المتقدمة'}).\n"
                        f"2. توثيق مشاريع عملية تثبت التطبيق الفعلي لتلك المهارات.\n"
                        f"3. مناقشة أسباب استبعاد أو نفي المهارات المذكورة في المقابلة التقنية."
                    )
                else:
                    return (
                        f"### Candidate Assessment Report: **{c_name}** ({c_score} Match)\n\n"
                        f"- **Matched Competencies**: {', '.join(matched[:6]) or 'None'}\n"
                        f"- **Missing Requirements**: {', '.join(missing[:6]) or 'All core requirements satisfied'}\n"
                        f"- **Negated Skills**: {', '.join(negated) or 'None'}\n\n"
                        f"**Required Steps for Full Qualification**:\n"
                        f"1. Demonstrate practical competency in missing stack ({', '.join(missing[:3]) or 'system architecture'}).\n"
                        f"2. Add production project references showing hands-on deployment.\n"
                        f"3. Address any negated technologies during technical screening."
                    )

    # 3. Gap Analysis Intent without attached CV
    if any(k in q_lower for k in ["ناقص", "نواقص", "مطلوب", "فحص", "تقييم cv", "gap", "missing", "audit", "analyze cv", "evaluate cv"]):
        if candidates:
            top = candidates[0]
            top_name = top.get("name", "Top Candidate")
            top_score = top.get("score_percent", "N/A")
            top_matched = top.get("matched_keywords", [])
            top_missing = top.get("missing_keywords", [])
            top_negated = top.get("negated_keywords", [])

            if is_ar:
                return (
                    f"### تحليل النواقص والمطلوب للمرشح المتصدر: **{top_name}** ({top_score})\n\n"
                    f"- **المهارات المتوفرة المطابقة**: {', '.join(top_matched[:6]) or 'غير محددة'}\n"
                    f"- **المهارات الناقصة للوظيفة**: {', '.join(top_missing[:5]) or 'لا توجد نواقص جوهرية'}\n"
                    f"- **مهارات منفية أو مذكورة سلبياً**: {', '.join(top_negated) or 'لا يوجد'}\n\n"
                    f"**خطوات تحسين السيرة الذاتية**:\n"
                    f"1. **إضافة المهارات المفقودة**: إدراج مشاريع أو شهادات تغطي ({', '.join(top_missing[:3]) or 'التقنيات المتقدمة'}).\n"
                    f"2. **تدقيق التوافق مع ATS**: ذكر الكلمات المفتاحية للوظيفة بوضوح واستخدام صيغ أفعال قيادية.\n"
                    f"3. **إبراز النتائج بالأرقام**: دعم قسم الخبرات بنسب مئوية وأرقام محددة.\n\n"
                    f"*ملاحظة: يمكنك إرفاق أي سيرة ذاتية أخرى عبر أيقونة الإرفاق أسفل الشات لتحليلها فوراً.*"
                )
            else:
                return (
                    f"### Gap Analysis for Top Candidate: **{top_name}** ({top_score})\n\n"
                    f"- **Matched Competencies**: {', '.join(top_matched[:6]) or 'None'}\n"
                    f"- **Missing Job Requirements**: {', '.join(top_missing[:5]) or 'None'}\n"
                    f"- **Negated Competencies**: {', '.join(top_negated) or 'None'}\n\n"
                    f"**Required Steps to Qualify**:\n"
                    f"1. **Address Missing Stack**: Cover gaps in {', '.join(top_missing[:3]) or 'advanced tooling'}.\n"
                    f"2. **ATS Optimization**: Match exact keyword terms from the target job posting.\n"
                    f"3. **Quantify Impact**: Add measurable metrics in recent work experience.\n\n"
                    f"*Tip: Attach any CV file with the attachment button below to audit it directly.*"
                )
        else:
            if is_ar:
                return (
                    "### فحص ما ينقص السيرة الذاتية وتحديد المطلوب\n\n"
                    "لأقوم بفحص سيرتك الذاتية وتحديد النواقص بدقة، أضف السيرة الذاتية بإحدى الطرق التالية:\n\n"
                    "1. **إرفاق ملف CV**: اضغط على أيقونة الإرفاق أسفل الشات لرفع ملف PDF أو Word DOCX أو TXT.\n"
                    "2. **لصق نص السيرة الذاتية**: الصق محتوى السيرة الذاتية هنا في الشات.\n"
                    "3. **اختيار وظيفة وسير ذاتية**: اختر أحد النماذج الجاهزة أو ارفع السير الذاتية في مساحة العمل.\n\n"
                    "**سيتم تقييم العناصر التالية:**\n"
                    "- المهارات الناقصة مقارنة بالوظيفة المستهدفة.\n"
                    "- اكتمال هيكل السيرة الذاتية وتوافقها مع أنظمة ATS.\n"
                    "- خطوات عملية محددة للوصول إلى التطابق الكامل."
                )
            else:
                return (
                    "### CV Gap and Requirements Analysis\n\n"
                    "Provide a resume using any of these methods to audit missing requirements:\n\n"
                    "1. **Attach CV File**: Use the attachment button below to upload a PDF, DOCX, or TXT file.\n"
                    "2. **Paste CV Text**: Paste resume content directly into this chat.\n"
                    "3. **Select Job Preset**: Choose a job preset or upload candidates in the main workspace.\n\n"
                    "**Evaluation scope:**\n"
                    "- Missing technical requirements against the job description.\n"
                    "- Resume structural completeness and ATS compliance.\n"
                    "- Concrete steps to improve the match score."
                )

    # 4. ATS Optimization Inquiries
    if any(k in q_lower for k in ["ats", "نظام ats", "تتبع المتقدمين", "اجتياز ats"]):
        if is_ar:
            return (
                "### إرشادات اجتياز أنظمة فحص السير الذاتية (ATS)\n\n"
                "1. **التنسيق البسيط والنظيف**: استخدم تصميماً عمودياً واحداً وتجنب الجداول المعقدة والرسومات ومربعات النصوص.\n"
                "2. **مطابقة الكلمات المفتاحية**: استخرج المهارات والتقنيات المذكورة في الوصف الوظيفي واذكرها بنفس التسميات.\n"
                "3. **عناوين الأقسام القياسية**: استخدم مسميات واضحة مثل الخبرات المهنية، المهارات، والتعليم.\n"
                "4. **النتائج المقاسة بالأرقام**: اكتب مهامك باستخدام أرقام ونسب مئوية واضحة.\n"
                "5. **صيغة الملف المناسبة**: احفظ السيرة الذاتية بصيغة PDF أو Word (.docx) مع نص قابل للتحديد.\n\n"
                "*يمكنك إرفاق السيرة الذاتية هنا لفحص توافقها مع ATS مباشرة.*"
            )
        else:
            return (
                "### Guidelines to Pass Applicant Tracking Systems (ATS)\n\n"
                "1. **Single-Column Layout**: Avoid complex tables, multi-column sidebars, and embedded graphics.\n"
                "2. **Keyword Alignment**: Mirror core competencies from the job description using exact terms.\n"
                "3. **Standard Section Headers**: Use recognized titles such as Work Experience, Skills, Education, and Projects.\n"
                "4. **Quantified Impact**: Express achievements with concrete numbers and measurable outcomes.\n"
                "5. **Text-Selectable Formats**: Export clean PDF or Word (.docx) files.\n\n"
                "*Attach a CV via the attachment button below for an instant ATS structure audit.*"
            )

    # 5. How to write CV sections (Experience, Projects, Skills)
    if any(k in q_lower for k in ["خبرة", "خبرات", "مشاريع", "مشروع", "مهارات", "ملخص", "تعليم", "شهادات", "experience", "project", "projects", "skill", "summary", "education", "certification", "certifications"]):
        if is_ar:
            return (
                "### كيفية كتابة وتنسيق أقسام السيرة الذاتية\n\n"
                "1. **الملخص المهني**: 3 إلى 4 أسطر في البداية تلخص سنوات خبرتك وتخصصك المهني وأبرز قيمة تضيفها.\n"
                "2. **قسم الخبرات**: ابدأ كل نقطة بفعل قيادي واضح واذكر النتيجة بالأرقام (لجميع التخصصات: هندسة، طب، مالية، تقنية، تسويق، إلخ).\n"
                "3. **قسم المشاريع أو الإنجازات**: اذكر اسم المشروع أو الحالة العملية والمشكلة التي عالجتها والأدوات المستخدمة والنتيجة.\n"
                "4. **قسم المهارات**: قسّم المهارات إلى فئات واضحة (المهارات التخصصية، البرامج والأدوات، الشهادات المهنية، اللغات).\n"
                "5. **تجنب النفي**: تجنب عبارات مثل 'لا أملك خبرة في...' لأن محركات الفرز تخصم من التقييم.\n\n"
                "*أرسل أي قسم من سيرتك الذاتية هنا لمراجعته وإعادة صياغته.*"
            )
        else:
            return (
                "### Best Practices for Key CV Sections\n\n"
                "1. **Professional Summary**: Write 3 to 4 concise sentences covering your major/specialty, experience level, and core impact.\n"
                "2. **Work Experience**: Start each bullet with an action verb and include measurable outcomes (applicable to any field: Engineering, Healthcare, Finance, Tech, Marketing, Law, etc.).\n"
                "3. **Projects / Portfolio / Case Studies**: State the challenge addressed, tools or methodologies applied, and measurable results.\n"
                "4. **Skills**: Group competencies by category (Domain Skills, Software & Tools, Certifications, Languages) for fast scanning.\n"
                "5. **Avoid Negative Phrasing**: Omit disclaimers such as 'no experience with' because screening engines penalize negated terms.\n\n"
                "*Paste any resume section here to review and refine it.*"
            )

    # 6. Interview Questions Intent
    if any(k in q_lower for k in ["interview", "question", "questions", "مقابلة", "اسئلة", "أسئلة"]):
        if candidates:
            top = candidates[0]
            top_name = top.get("name", "Top Candidate")
            top_score = top.get("score_percent", "N/A")
            top_matched = top.get("matched_keywords", [])
            top_missing = top.get("missing_keywords", [])
            missing_str = ", ".join(top_missing[:3]) if top_missing else "advanced domain problem-solving"

            if is_ar:
                return (
                    f"### أسئلة المقابلة المخصصة للمرشح المتصدر: **{top_name}** ({top_score})\n\n"
                    f"1. **التحقق من المهارات الأساسية**: في خبراتك السابقة، كيف وظفت مهاراتك في ({', '.join(top_matched[:2]) or 'تخصصك'}) لتحقيق نتائج ملموسة؟\n"
                    f"2. **اختبار النواقص ({missing_str})**: لاحظنا عدم ذكر خبرة كافية في ({missing_str})، هل تعاملت مع بدائل أو معايير مماثلة؟\n"
                    f"3. **الجودة وحل المشكلات**: اشرح موقفاً واجهت فيه تحدياً عملياً حرجاً في مجال عملك وكيف تعاملت معه.\n"
                    f"4. **العمل الجماعي والتواصل**: كيف تنسق مع الفرق الأخرى وتترجم متطلبات العمل إلى نتائج عملية؟"
                )
            else:
                return (
                    f"### Targeted Interview Questions for **{top_name}** ({top_score} Match)\n\n"
                    f"1. **Core Competency Validation**: In your previous roles, how did you apply {', '.join(top_matched[:2]) or 'your core skills'} to deliver measurable impact?\n"
                    f"2. **Gap Assessment ({missing_str})**: We noted limited explicit experience in {missing_str}. Have you worked with comparable tools or methodologies?\n"
                    f"3. **Problem Solving & Quality**: Describe a critical operational or domain challenge you resolved and how you prevented recurrence.\n"
                    f"4. **Cross-Functional Collaboration**: How do you align with stakeholders from different departments to meet deadlines?"
                )
        else:
            if is_ar:
                return (
                    "### أهم أسئلة المقابلات الاحترافية لمختلف التخصصات\n\n"
                    "1. **الكفاءة التخصصية**: ما أبرز مشروع أو إنجاز عملي طبقت فيه مهاراتك الأساسية وحققت نتائج قابلة للقياس؟\n"
                    "2. **إدارة الأزمات والجودة**: كيف تتعامل مع الأخطاء الحرجة أو ضغط العمل مع الحفاظ على معايير الجودة والسلامة؟\n"
                    "3. **التطوير المستمر**: ما أحدث الأدوات أو المعايير في تخصصك التي تعلمتها مؤخراً؟\n"
                    "4. **التواصل والعمل الجماعي**: كيف تشرح قراراتك المهنية لأشخاص من خارج تخصصك؟\n\n"
                    "*اختر وظيفة ومرشحين من الشاشة الرئيسية لتوليد أسئلة مخصصة لكل مرشح وتخصص.*"
                )
            else:
                return (
                    "### Professional Interview Questions Across Majors\n\n"
                    "1. **Core Domain Competency**: Walk us through a major project or case where your core skills produced measurable results.\n"
                    "2. **Quality & Risk Management**: How do you handle high-pressure situations or critical errors while maintaining quality and compliance?\n"
                    "3. **Continuous Learning**: Which recent tools, standards, or methodologies in your major have you adopted?\n"
                    "4. **Stakeholder Communication**: How do you explain complex domain decisions to non-specialist colleagues or clients?\n\n"
                    "*Select a job preset or screen candidates to generate candidate- and major-specific questions automatically.*"
                )

    # 7. Comparison Intent
    if any(k in q_lower for k in ["compare", "comparison", "مقارنة", "قارن", "الفرق"]):
        if candidates and len(candidates) >= 2:
            top = candidates[0]
            second = candidates[1]
            top_name = top.get("name", "Top Candidate")
            top_score = top.get("score_percent", "N/A")
            top_matched = top.get("matched_keywords", [])
            top_missing = top.get("missing_keywords", [])

            sec_name = second.get("name", "Second Candidate")
            sec_score = second.get("score_percent", "N/A")
            sec_matched = second.get("matched_keywords", [])
            sec_missing = second.get("missing_keywords", [])

            if is_ar:
                return (
                    f"### مقارنة بين المتصدرين: {top_name} مقابل {sec_name}\n\n"
                    f"- **المركز الأول: {top_name} ({top_score})**\n"
                    f"  - **نقاط القوة**: تغطية مهارات أساسية ({', '.join(top_matched[:4]) or 'المهارات المطلوبة'}).\n"
                    f"  - **نقاط للتحقق**: يفتقر إلى ({', '.join(top_missing[:3]) or 'لا يوجد'}).\n\n"
                    f"- **المركز الثاني: {sec_name} ({sec_score})**\n"
                    f"  - **نقاط القوة**: توفر مهارات ({', '.join(sec_matched[:4]) or 'مهارات فرعية'}).\n"
                    f"  - **سبب الترتيب الأدنى**: نسبة تغطية تقنية أقل ونواقص في ({', '.join(sec_missing[:3]) or 'متطلبات أساسية'}).\n\n"
                    f"**التوصية**: المرشح **{top_name}** هو الأنسب للوظيفة الحالية لتطابقه الأقوى مع المتطلبات التقنية."
                )
            else:
                return (
                    f"### Comparative Evaluation: {top_name} vs. {sec_name}\n\n"
                    f"- **Rank #1: {top_name} ({top_score})**\n"
                    f"  - **Key Strengths**: Verified competencies in {', '.join(top_matched[:4]) or 'core requirements'}.\n"
                    f"  - **Areas to Probe**: Missing {', '.join(top_missing[:3]) or 'none'}.\n\n"
                    f"- **Rank #2: {sec_name} ({sec_score})**\n"
                    f"  - **Key Strengths**: Demonstrated skills in {', '.join(sec_matched[:4]) or 'related tools'}.\n"
                    f"  - **Reason for Lower Rank**: Lower competency coverage and missing {', '.join(sec_missing[:3]) or 'core stack'}.\n\n"
                    f"**Recommendation**: **{top_name}** shows stronger overall alignment and is recommended for first-round interviews."
                )
        elif candidates:
            return f"يوجد مرشح واحد حالياً في القائمة ({candidates[0].get('name', 'المرشح الأول')}). أضف مرشحين آخرين لإجراء مقارنة تفصيلية."

    # 8. Supported Majors / Fields Inquiry
    if any(k in q_lower for k in ["major", "majors", "field", "fields", "specialty", "specialties", "discipline", "تخصص", "تخصصات", "مجال", "مجالات"]):
        if is_ar:
            return (
                "### التخصصات والمجالات المدعومة في النظام\n\n"
                "النظام يدعم فرز السير الذاتية، وبناء السيرة الذاتية، وأسئلة المقابلات لمختلف التخصصات وليس علوم الحاسب فقط:\n\n"
                "- **علوم الحاسب وتقنية المعلومات**: هندسة البيانات، الذكاء الاصطناعي، تطوير الويب، الشبكات والأمن السيبراني.\n"
                "- **الهندسة**: الهندسة المدنية، المعمارية، الميكانيكية، الكهربائية، والصناعية (AutoCAD, Revit, SAP2000, PLC).\n"
                "- **الطب والرعاية الصحية**: التمريض، الطب البشري، الصيدلة، وإدارة المستشفيات (EHR, BLS, ACLS, Patient Care).\n"
                "- **إدارة الأعمال والمالية**: المحاسبة، التحليل المالي، الموارد البشرية، وإدارة المشاريع (IFRS, CFA, Excel, PMP).\n"
                "- **التسويق والمبيعات**: التسويق الرقمي، SEO، إدارة العلامات التجارية، وCRM.\n"
                "- **القانون والتعليم والتصميم**: العقود والامتثال، تطوير المناهج، والتصميم الجرافيكي وUI/UX.\n\n"
                "*اختر أحد النماذج الجاهزة أو اكتب وصف الوظيفة لأي تخصص في الخطوة 1.*"
            )
        else:
            return (
                "### Supported Majors & Career Fields\n\n"
                "The platform supports CV screening, resume building, and interview generation across many majors — not just Computer Science:\n\n"
                "- **Computer Science & IT**: Data Engineering, Machine Learning, Web/Software Development, Cloud & DevOps.\n"
                "- **Engineering & Architecture**: Civil, Structural, Mechanical, Electrical, Industrial (AutoCAD, Revit, SAP2000, Six Sigma).\n"
                "- **Medicine & Healthcare**: Nursing, Medicine, Pharmacy, Clinical Care (Patient Care, EHR/EMR, BLS, ACLS).\n"
                "- **Business, Finance & HR**: Accounting, Financial Analysis, Project Management, Talent Acquisition (IFRS, CFA, Excel, PMP).\n"
                "- **Marketing & Sales**: Digital Marketing, SEO/SEM, Google Analytics, CRM.\n"
                "- **Law, Education & Design**: Legal Research, Compliance, Curriculum Development, Graphic & UI/UX Design.\n\n"
                "*Choose a preset or enter any major's job description in Step 1.*"
            )

    # 9. Friendly Greeting / Help Overview (only for actual greetings or help requests)
    greeting_pattern = r"^(?:hi|hello|hey|help|good\s*(?:morning|afternoon|evening)|what\s+can\s+you\s+do|who\s+are\s+you|مرحبا|مرحباً|اهلا|أهلا|أهلاً|السلام\s+عليكم|هاي|مساعدة|ماذا\s+تفعل|كيف\s+تساعدني)[\s!?.،؟]*$"
    if re.match(greeting_pattern, q_lower):
        if is_ar:
            return (
                "### المساعد الذكي لمراجعة السير الذاتية والتوظيف\n\n"
                "يمكنني مساعدتك في الجوانب التالية لجميع التخصصات:\n\n"
                "- **تحليل النواقص والمطلوب**: أرفق أي سيرة ذاتية لتحديد المهارات الناقصة وهيكل السيرة وما هو مطلوب للتأهل.\n"
                "- **إرشادات ATS وتنسيق الأقسام**: اسأل عن كتابة الخبرات والمشاريع والمهارات والملخص المهني.\n"
                "- **الاستماع الصوتي**: اضغط على أيقونة السماعة بجانب أي رد للاستماع إليه.\n"
                "- **أسئلة المقابلات والمقارنات**: قارن بين المرشحين وولد أسئلة مقابلة مخصصة.\n\n"
                "*أرفق سيرة ذاتية عبر زر الإرفاق أو اكتب سؤالك للمتابعة.*"
            )
        else:
            return (
                "### AI Recruiter and Resume Consultant\n\n"
                "I can assist with CV analysis, candidate screening, and interview prep across all majors:\n\n"
                "- **Gap and Requirements Analysis**: Attach a CV to identify missing skills and structural gaps.\n"
                "- **ATS Formatting**: Ask how to structure work experience, projects, summary, and skills.\n"
                "- **Voice Readout**: Use the speaker icon on any response to hear it aloud.\n"
                "- **Interview Questions and Comparison**: Generate targeted interview questions and candidate comparisons.\n\n"
                "*Attach a CV using the attachment button or type your question.*"
            )

    # 10. Unknown Question -> Explicitly state it is not in the database
    if is_ar:
        return (
            "### هذا السؤال غير موجود في قاعدة البيانات\n\n"
            "عذراً، **هذا السؤال غير موجود في قاعدة البيانات** الحالية أو يقع خارج نطاق استشارات التوظيف وفحص السير الذاتية.\n\n"
            "**يمكنك طرح أسئلة ضمن الموضوعات المتوفرة في قاعدة البيانات:**\n"
            "- **فحص السيرة الذاتية والنواقص**: أرفق أو الصق السيرة الذاتية لتحديد المهارات الناقصة.\n"
            "- **تقييم ومقارنة المرشحين**: اسأل عن مرشح بالاسم أو اطلب مقارنة بين أفضل مرشحين.\n"
            "- **أسئلة المقابلات**: اطلب توليد أسئلة مقابلة مخصصة.\n"
            "- **إرشادات ATS وكتابة السيرة**: اسأل عن اجتياز ATS أو كتابة الخبرات والمهارات.\n"
            "- **التخصصات المدعومة**: اسأل عن التخصصات المتاحة في النظام."
        )
    else:
        return (
            "### Question Not Found in Database\n\n"
            "Sorry, **this question is not in the database** or falls outside the recruitment and CV screening knowledge base.\n\n"
            "**Topics available in the database:**\n"
            "- **CV Gap & Requirements Audit**: Attach or paste a CV to check missing skills and ATS readiness.\n"
            "- **Candidate Insights & Comparison**: Ask about a candidate by name or compare the top 2 candidates.\n"
            "- **Interview Questions**: Request tailored interview questions for any major or role.\n"
            "- **ATS & CV Writing Tips**: Ask about ATS optimization, summary, experience, skills, or projects.\n"
            "- **Supported Majors**: Ask about supported majors across Engineering, Healthcare, Finance, CS, Marketing, Law, Education, and Design."
        )


# In-memory cache for static tutorial guides to eliminate redundant TTS synthesis
_TUTORIAL_AUDIO_CACHE = {}


@app.route("/api/tutorial/voice", methods=["GET", "POST"])
def voice_tutorial():
    """
    Generate or return the spoken voice tutorial audio and visual step guide.
    Caches the audio response in memory to avoid repetitive generation and network latency.
    """
    try:
        data = request.get_json(silent=True) if request.is_json else {}
        language = request.args.get("language") or (data.get("language") if data else "en")
        is_ar = language in ["ar", "ar-EG", "ar-SA"]
        cache_key = "ar" if is_ar else "en"

        # Return instantly from cache if already generated
        if cache_key in _TUTORIAL_AUDIO_CACHE:
            return jsonify(_TUTORIAL_AUDIO_CACHE[cache_key])

        script_text = TUTORIAL_TEXT_AR if is_ar else TUTORIAL_TEXT_EN
        steps = TUTORIAL_STEPS_AR if is_ar else TUTORIAL_STEPS_EN

        audio_res = generate_audio_speech(script_text, language="ar" if is_ar else "en")

        payload = {
            "success": True,
            "language": cache_key,
            "script": script_text,
            "steps": steps,
            "audio_base64": audio_res.get("audio_base64"),
            "audio_format": audio_res.get("format", "mp3")
        }

        # Cache on successful generation
        if audio_res.get("audio_base64"):
            _TUTORIAL_AUDIO_CACHE[cache_key] = payload

        return jsonify(payload)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/ollama/models", methods=["GET"])
def get_ollama_models():
    """
    Fetch list of available models from local Ollama instance.
    """
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            models = [m.get("name") for m in data.get("models", []) if m.get("name")]
            default_model = "mistral:latest" if "mistral:latest" in models else (models[0] if models else "phi3:mini")
            return jsonify({
                "status": "online",
                "models": models,
                "default_model": default_model,
                "url": OLLAMA_BASE_URL
            })
    except Exception:
        pass

    return jsonify({
        "status": "offline",
        "models": ["phi3:mini", "mistral:latest", "nebula-masri:latest"],
        "default_model": "mistral:latest",
        "url": OLLAMA_BASE_URL,
        "message": "Local Ollama service on port 11434 is standby or initializing."
    })


@app.route("/api/ollama/chat", methods=["POST"])
def ollama_chat():
    """
    Conversational AI Chatbot powered by local Ollama with candidate and job screening context.
    """
    try:
        data = request.get_json(force=True) if request.is_json else request.form
        user_message = (data.get("message") or "").strip()
        cv_text = (data.get("cv_text") or "").strip()
        if not user_message and not cv_text:
            return jsonify({"success": False, "error": "Message is empty."}), 400

        if not user_message and cv_text:
            user_message = "يرجى فحص السيرة الذاتية المرفقة وتحديد ما ينقصها وما هو المطلوب للتأهل للوظيفة."

        model = data.get("model") or "mistral:latest"
        history = data.get("history") or []
        context = data.get("context") or {}

        job_desc = context.get("job_description", "")
        candidates_ranked = context.get("ranked", [])

        # Check for CV generation intent (spoken voice note or chat message)
        action = data.get("action") or ""
        cv_intent_pattern = r"(?:اعمل(?:ي)?|اصنع|انشئ|سوي|بناء|توليد|كتابة|جهز(?:لي)?)\s*(?:لي\s*)?(?:سيرة(?:\s*ذاتية)?|cv|resume|سي\s*في|سيفي)|(?:create|build|generate|make|write)\s*(?:a\s*)?(?:cv|resume)|(?:voice\s*cv)|(?:سيرة\s*ذاتية\s*بالصوت)|(?:سي\s*في\s*بالصوت)|(?:سيفي\s*بالصوت)"
        is_cv_build_request = bool(action == "generate_voice_cv" or re.search(cv_intent_pattern, user_message, re.IGNORECASE))

        if is_cv_build_request:
            cv_result = generate_cv_from_voice_or_chat(user_message, job_desc)
            is_ar = (cv_result.get("language") == "ar")
            if is_ar:
                reply_text = (
                    f"**تم إنشاء السيرة الذاتية الاحترافية بنجاح بناءً على طلبك**\n\n"
                    f"- **المرشح:** {cv_result.get('full_name')}\n"
                    f"- **المسمى الوظيفي المستهدف:** {cv_result.get('target_role')}\n"
                    f"- **المستوى الوظيفي:** {cv_result.get('seniority')}\n"
                    f"- **المهارات الأساسية المستخرجة:** {cv_result.get('sections', {}).get('skills', '')}\n\n"
                    f"**الملخص المهني المتوافق مع ATS:**\n> {cv_result.get('sections', {}).get('summary', '')}\n\n"
                    f"صُممت السيرة الذاتية وفق نموذج Google XYZ ومعايير ATS. يمكنك فحصها في الخطوة 2 أو تحميلها بصيغة Word (.docx) أدناه:"
                )
                spoken_summary = f"تم إنشاء سيرتك الذاتية بنجاح لدور {cv_result.get('target_role')}. السيرة مطابقة تماماً لمعايير الـ ATS وجاهزة للفحص أو التحميل."
            else:
                reply_text = (
                    f"**ATS-Optimized Resume Generated**\n\n"
                    f"- **Candidate:** {cv_result.get('full_name')}\n"
                    f"- **Target Role:** {cv_result.get('target_role')}\n"
                    f"- **Seniority:** {cv_result.get('seniority')}\n"
                    f"- **Core Skills Extracted:** {cv_result.get('sections', {}).get('skills', '')}\n\n"
                    f"**ATS Executive Summary:**\n> {cv_result.get('sections', {}).get('summary', '')}\n\n"
                    f"Built using Google's XYZ action-verb format. Screen it directly in Step 2 or download as Word (.docx) below:"
                )
                spoken_summary = f"Successfully generated your ATS-optimized resume for {cv_result.get('target_role')}. Ready to screen or download."

            audio_b64 = None
            try:
                audio_obj = generate_audio_speech(spoken_summary, language="ar" if is_ar else "en")
                if audio_obj.get("success"):
                    audio_b64 = audio_obj.get("audio_base64")
            except Exception:
                pass

            return jsonify({
                "success": True,
                "reply": reply_text,
                "is_cv_generation": True,
                "cv_data": cv_result,
                "audio_base64": audio_b64,
                "model": "AI Voice Resume Builder Engine",
                "source": "cv_builder"
            })

        # Build context briefing for system prompt
        context_lines = []
        if job_desc:
            context_lines.append(f"Target Job Description:\n{job_desc[:1200]}")
        if cv_text:
            context_lines.append(f"Direct Candidate CV Provided for Analysis:\n{cv_text[:3500]}")
            # Compute deterministic ground-truth facts to anchor LLM and eliminate hallucinations
            try:
                ground_audit = audit_cv_and_identify_gaps(cv_text, job_desc)
                align = ground_audit.get("job_alignment") or {}
                matched_str = ", ".join(align.get("matched_skills", [])) or "None"
                missing_str = ", ".join(align.get("missing_skills", [])) or "None"
                negated_str = ", ".join(align.get("negated_skills", [])) or "None"
                struct_missing = ", ".join(ground_audit.get("struct_missing", [])) or "None"
                context_lines.append(
                    f"=== VERIFIED GROUND TRUTH FACTS (DO NOT CONTRADICT OR INVENT BEYOND THIS) ===\n"
                    f"- Strictly Verified Matched Skills: [{matched_str}]\n"
                    f"- Strictly Verified Missing Skills: [{missing_str}]\n"
                    f"- Negated/Disclaimed Skills: [{negated_str}]\n"
                    f"- Missing Structural Sections: [{struct_missing}]\n"
                    f"=============================================================================="
                )
            except Exception:
                pass

        if candidates_ranked:
            context_lines.append("Current Candidate Rankings & Breakdown:")
            for idx, c in enumerate(candidates_ranked[:5], start=1):
                c_name = c.get("name", f"Candidate {idx}")
                score = c.get("score_percent", "N/A")
                matched = ", ".join(c.get("matched_keywords", [])[:8]) or "None"
                missing = ", ".join(c.get("missing_keywords", [])[:8]) or "None"
                negated = ", ".join(c.get("negated_keywords", [])) or "None"
                context_lines.append(
                    f"#{idx} {c_name} (Match: {score}) - Matched: [{matched}] | Missing: [{missing}] | Negated: [{negated}]"
                )

        screening_context_str = "\n".join(context_lines)

        system_instruction = (
            "You are an expert AI Recruitment Consultant, Talent Evaluator, and Senior Resume Auditor. "
            "Your role is to help users and hiring managers with candidate qualifications, resume reviews, "
            "interview questions, and career advice.\n\n"
            f"--- SCREENING DATA CONTEXT ---\n{screening_context_str}\n------------------------------\n"
            "STRICT ANTI-HALLUCINATION & FACTUAL ACCURACY RULES (CRITICAL):\n"
            "1. Grounding Rule: Base your assessment EXCLUSIVELY on the verified ground truth facts and resume text provided above. Never assume, fabricate, or extrapolate unstated skills, tools, degrees, previous employers, or certifications.\n"
            "2. Negative Constraint: If a skill or qualification is not explicitly present in the text, you MUST declare it as MISSING. Never infer familiarity (e.g. knowing Python does NOT imply knowing PySpark unless explicitly written).\n"
            "3. If asked about information not found in the context, explicitly state that it is not present in the document rather than guessing.\n"
            "4. Database Scope Rule: If the user asks a general knowledge or out-of-domain question that is NOT related to recruitment, CVs, job screening, interviews, or career majors and is not in the provided context, explicitly respond: 'This question is not in the database.' (or 'هذا السؤال غير موجود في قاعدة البيانات.' in Arabic).\n\n"
            "Output Guidelines:\n"
            "- When analyzing any CV or candidate, provide a clear 3-part structured breakdown:\n"
            "  1. Matched vs. Missing Job Competencies (strictly citing verified skills).\n"
            "  2. CV Structure and ATS Audit (summary, experience formatting, measurable KPIs, missing sections).\n"
            "  3. Concrete Actionable Steps (truthful, realistic steps required to reach 100% match).\n"
            "- Answer any general CV or recruitment questions (e.g. ATS optimization, writing experience/projects, interview tips) with direct, practical advice.\n"
            "- Always respond in the exact same language as the user (Arabic if the user writes Arabic, English if English).\n"
            "- Format with clean Markdown headers and bullet points without decorative emojis."
        )

        # Prepare messages array for Ollama API
        messages = [{"role": "system", "content": system_instruction}]

        for h in history[-6:]:
            role = "user" if h.get("role") == "user" else "assistant"
            content = h.get("content", "")
            if content:
                messages.append({"role": role, "content": content})

        messages.append({"role": "user", "content": user_message})

        # Try connecting to Ollama
        try:
            ollama_payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": 2048,
                    "temperature": 0.15,
                    "top_p": 0.85
                }
            }
            res = requests.post(f"{OLLAMA_BASE_URL}/api/chat", json=ollama_payload, timeout=6)
            if res.status_code == 200:
                res_data = res.json()
                assistant_reply = res_data.get("message", {}).get("content", "")
                if assistant_reply:
                    return jsonify({
                        "success": True,
                        "reply": assistant_reply,
                        "model": model,
                        "source": "ollama"
                    })
        except Exception:
            pass

        # Intelligent Fallback Recruitment Analyst Engine
        fallback_reply = generate_smart_recruitment_reply(user_message, job_desc, candidates_ranked, cv_text=cv_text)
        not_in_db = ("not in the database" in fallback_reply.lower()) or ("غير موجود في قاعدة البيانات" in fallback_reply)
        return jsonify({
            "success": True,
            "reply": fallback_reply,
            "in_database": not not_in_db,
            "model": f"{model} (Rule-Based Fallback)",
            "source": "not_in_database" if not_in_db else "fallback"
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  Resume Screening Web App starting on http://127.0.0.1:5000")
    print("=" * 60 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
