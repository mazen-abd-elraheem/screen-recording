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
                        f"### 📋 تقرير تقييم المرشح: **{c_name}** (نسبة التوافق: {c_score})\n\n"
                        f"- **✅ المهارات المطابقة للوظيفة**: {', '.join(matched[:6]) or 'لا توجد'}\n"
                        f"- **❌ المهارات الناقصة والمطلوبة**: {', '.join(missing[:6]) or 'مستوفٍ لكافة المتطلبات'}\n"
                        f"- **⚠️ المهارات المنفية**: {', '.join(negated) or 'لا يوجد مهارات منفية'}\n\n"
                        f"🚀 **المطلوب من {c_name} للتأهل بنسبة 100%**:\n"
                        f"1. إثبات الكفاءة في التقنيات الناقصة ({', '.join(missing[:3]) or 'الخبرات المعمارية المتقدمة'}).\n"
                        f"2. توثيق مشاريع عملية تثبت التطبيق الفعلي لتلك المهارات.\n"
                        f"3. مناقشة أسباب استبعاد أو نفي المهارات المذكورة في المقابلة التقنية."
                    )
                else:
                    return (
                        f"### 📋 Candidate Assessment Report: **{c_name}** ({c_score} Match)\n\n"
                        f"- **✅ Matched Competencies**: {', '.join(matched[:6]) or 'None'}\n"
                        f"- **❌ Missing Requirements**: {', '.join(missing[:6]) or 'All core requirements satisfied'}\n"
                        f"- **⚠️ Disclaimed / Negated**: {', '.join(negated) or 'None'}\n\n"
                        f"🚀 **What Is Required For Full Qualification**:\n"
                        f"1. Demonstrate practical competency in missing stack ({', '.join(missing[:3]) or 'system architecture'}).\n"
                        f"2. Add production project references showcasing hands-on deployment.\n"
                        f"3. Address any disclaimed technologies during technical interview screening."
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
                    f"### 🔍 تحليل النواقص والمطلوب للمرشح المتصدر: **{top_name}** ({top_score})\n\n"
                    f"- **✅ المهارات المتوفرة المطابقة**: {', '.join(top_matched[:6]) or 'غير محددة'}\n"
                    f"- **❌ المهارات الناقصة للوظيفة**: {', '.join(top_missing[:5]) or 'لا توجد نواقص جوهرية'}\n"
                    f"- **⚠️ مهارات منفية أو مذكورة سلبياً**: {', '.join(top_negated) or 'لا يوجد'}\n\n"
                    f"🚀 **ما هو المطلوب بالضبط لتحسين الـ CV؟**\n"
                    f"1. **إضافة المهارات المفقودة**: إدراج مشاريع أو شهادات تغطي ({', '.join(top_missing[:3]) or 'التقنيات المتقدمة'}).\n"
                    f"2. **تدقيق الـ ATS**: التأكد من ذكر الكلمات المفتاحية للوظيفة بوضوح واستخدام صيغ الأفعال القيادية.\n"
                    f"3. **أرقام وإنجازات مقاسة**: تعزيز قسم الخبرات بنسب مئوية وأرقام محددة.\n\n"
                    f"💡 *ملاحظة: يمكنك إرفاق أي سيرة ذاتية أخرى عبر أيقونة المشبك 📎 أسفل الشات لتحليلها فوراً!*"
                )
            else:
                return (
                    f"### 🔍 Gap & Requirements Analysis for Leader: **{top_name}** ({top_score})\n\n"
                    f"- **✅ Matched Competencies**: {', '.join(top_matched[:6]) or 'None'}\n"
                    f"- **❌ Missing Job Requirements**: {', '.join(top_missing[:5]) or 'None'}\n"
                    f"- **⚠️ Negated Competencies**: {', '.join(top_negated) or 'None'}\n\n"
                    f"🚀 **Actionable Requirements To Qualify**:\n"
                    f"1. **Address Missing Stack**: Bridge knowledge gaps in ({', '.join(top_missing[:3]) or 'advanced tooling'}).\n"
                    f"2. **ATS Optimization**: Incorporate exact keyword synonyms from the target job posting.\n"
                    f"3. **Quantify Impact**: Include measurable metrics and KPIs in recent work experience.\n\n"
                    f"💡 *Tip: You can attach any CV file using the paperclip 📎 button below to audit it directly!*"
                )
        else:
            if is_ar:
                return (
                    "### 🔍 فحص ما ينقص السيرة الذاتية وتحديد المطلوب\n\n"
                    "لأقوم بفحص سيرتك الذاتية وتحديد النواقص والمطلوب بدقة، يرجى تزويدي بالـ CV بإحدى الطرق التالية:\n\n"
                    "1. **📎 إرفاق ملف CV**: اضغط على أيقونة المشبك أسفل الشات لرفع ملفك بصيغة (PDF أو Word DOCX أو TXT).\n"
                    "2. **📝 لصق نص السيرة الذاتية**: يمكنك نسخ ولصق محتوى الـ CV هنا في الشات مباشرة.\n"
                    "3. **🎯 اختيار وظيفة وسير ذاتية**: اختر أحد النماذج الجاهزة أو ارفع السير الذاتية في الشاشة الرئيسية وسأقوم بمقارنتها فوراً.\n\n"
                    "💡 **سأقوم فوراً بـ:**\n"
                    "- استخراج المهارات الناقصة مقارنة بالوظيفة المستهدفة.\n"
                    "- فحص هيكل الـ CV واكتمال الأقسام وتوافقها مع الـ ATS.\n"
                    "- تقديم خطة عمل بنقاط محددة بما هو مطلوب للتأهل بنسبة 100%!"
                )
            else:
                return (
                    "### 🔍 CV Gap & Requirements Analysis\n\n"
                    "To audit your resume and identify missing requirements, please provide your CV using any of these options:\n\n"
                    "1. **📎 Attach CV File**: Click the paperclip icon below to upload a PDF, Word DOCX, or TXT file.\n"
                    "2. **📝 Paste CV Text**: Paste your resume content directly into this chat.\n"
                    "3. **🎯 Select Job Preset**: Choose a job preset or upload candidates in the main window to screen them.\n\n"
                    "💡 **The AI will immediately evaluate:**\n"
                    "- Missing technical requirements vs. the target job description.\n"
                    "- CV structural completeness and ATS compliance.\n"
                    "- Exact action steps required to achieve a top match score!"
                )

    # 4. ATS Optimization Inquiries
    if any(k in q_lower for k in ["ats", "نظام ats", "تتبع المتقدمين", "اجتياز ats"]):
        if is_ar:
            return (
                "### 🎯 نصائح ذهبية لاجتياز أنظمة فحص السير الذاتية (ATS)\n\n"
                "1. **التنسيق البسيط والنظيف**: استخدم تصميماً عمودياً واحداً (Single Column) وتجنب الجداول المعقدة، والرسومات، ومربعات النصوص.\n"
                "2. **مطابقة الكلمات المفتاحية**: استخرج المهارات والتقنيات المذكورة في الوصف الوظيفي (مثل Python, Spark, Docker) واذكرها بنفس التسميات.\n"
                "3. **عناوين الأقسام القياسية**: استخدم مسميات واضحة مثل `الخبرات المهنية / Work Experience`، `المهارات / Skills`، `التعليم / Education`.\n"
                "4. **النتائج المقاسة بالأرقام**: اكتب مهامك باستخدام معادلة الإنجاز: (حققت النتيجة X مقاسة بـ Y من خلال عمل Z).\n"
                "5. **صيغة الملف المناسبة**: احفظ السيرة الذاتية كـ PDF أو Word (.docx) وتأكد أن النصوص قابلة للتحديد والنسخ.\n\n"
                "💡 *يمكنك إرفاق الـ CV الخاص بك هنا لأقوم بفحص توافقه مع الـ ATS فوراً!*"
            )
        else:
            return (
                "### 🎯 Key Guidelines to Pass Applicant Tracking Systems (ATS)\n\n"
                "1. **Clean & Standard Layout**: Use a single-column format. Avoid complex tables, multi-column sidebars, and graphics.\n"
                "2. **Targeted Keyword Alignment**: Extract core competencies directly from the job description (e.g., Python, Kafka, AWS) and match exact spelling.\n"
                "3. **Standard Section Headers**: Use recognized titles like `Work Experience`, `Skills`, `Education`, and `Projects`.\n"
                "4. **Quantified Impact (XYZ Formula)**: Express achievements with numbers (e.g., 'Improved data pipeline throughput by 35% processing 50M records daily').\n"
                "5. **ATS-Safe File Formats**: Export clean, text-selectable PDF or Word (.docx) files.\n\n"
                "💡 *Attach your CV via the paperclip 📎 button below for an instant ATS structure audit!*"
            )

    # 5. How to write CV sections (Experience, Projects, Skills)
    if any(k in q_lower for k in ["خبرة", "خبرات", "مشاريع", "مشروع", "مهارات", "ملخص", "experience", "project", "projects", "skill", "summary"]):
        if is_ar:
            return (
                "### ✍️ كيفية كتابة وتنسيق أقسام السيرة الذاتية باحترافية\n\n"
                "1. **الملخص المهني (Summary)**: 3 إلى 4 أسطر في بداية الـ CV تلخص سنوات خبرتك، مجالك التقني، وأبرز قيمة تضيفها للشركة.\n"
                "2. **قسم الخبرات (Work Experience)**: ابدأ كل نقطة بفعل قيادي (Designed, Developed, Orchestrated, Optimized) واذكر النتيجة بالأرقام بدلاً من سرد المسؤوليات فقط.\n"
                "3. **قسم المشاريع (Projects)**: اذكر اسم المشروع، المشكلة التي حلها، التقنيات المستخدمة (Tech Stack)، ورابط كود المشروع على GitHub.\n"
                "4. **قسم المهارات (Skills)**: قسّم المهارات إلى فئات: (لغات البرمجة، أطر العمل، قواعد البيانات، الأدوات السحابية).\n"
                "5. **تجنب النفي**: تجنب عبارات مثل 'معرفة بسيطة بـ...' أو 'لا أملك خبرة في...' لأن محركات الفرز تستبعدها فوراً.\n\n"
                "💡 *يمكنك إرسال أي قسم من سيرتك الذاتية هنا لمراجعته وإعادة صياغته!*"
            )
        else:
            return (
                "### ✍️ Professional Best Practices for Key CV Sections\n\n"
                "1. **Professional Summary**: 3-4 impactful sentences summarizing your engineering specialty, years of experience, and key value proposition.\n"
                "2. **Work Experience**: Lead every bullet point with strong action verbs (Architected, Engineered, Optimized, Delivered) accompanied by quantifiable KPIs.\n"
                "3. **Projects Portfolio**: Clearly describe the business problem, architectural stack utilized, and include clickable GitHub/demo links.\n"
                "4. **Categorized Skills**: Organize technical tools by domain (Languages, Frameworks, Cloud & DevOps, Databases) for instant recruiter readability.\n"
                "5. **Avoid Negative Qualifiers**: Never write 'basic knowledge of' or 'limited exposure to' as ATS engines apply disqualification penalties.\n\n"
                "💡 *Feel free to paste any section here to receive immediate feedback and enhancement suggestions!*"
            )

    # 6. Interview Questions Intent
    if any(k in q_lower for k in ["interview", "question", "questions", "مقابلة", "اسئلة", "أسئلة"]):
        if candidates:
            top = candidates[0]
            top_name = top.get("name", "Top Candidate")
            top_score = top.get("score_percent", "N/A")
            top_matched = top.get("matched_keywords", [])
            top_missing = top.get("missing_keywords", [])
            missing_str = ", ".join(top_missing[:3]) if top_missing else "advanced architectural system design"

            if is_ar:
                return (
                    f"### 🎯 أسئلة المقابلة التقنية المستهدفة للمرشح المتصدر: **{top_name}** ({top_score})\n\n"
                    f"1. **التحقق من المهارات الأساسية**: في مشاريعك السابقة، كيف وظفت مهاراتك في ({', '.join(top_matched[:2]) or 'تخصصك'}) لحل مشكلات التوسع والأداء؟\n"
                    f"2. **اختبار النواقص ({missing_str})**: لاحظنا عدم ذكر خبرة كافية في ({missing_str})، هل تعاملت مع بدائل مماثلة أو ما هي خطتك لتعلمها سريعاً؟\n"
                    f"3. **البنية المعمارية والموثوقية**: اشرح كيف تتعامل مع معالجة الأخطاء والمراقبة (Monitoring) والاختبار الآلي لضمان استقرار الأنظمة؟\n"
                    f"4. **العمل الجماعي**: كيف تترجم المتطلبات الوظيفية من أصحاب المصلحة إلى حلول تقنية عملية وقابلة للتطبيق؟"
                )
            else:
                return (
                    f"### 🎯 Targeted Technical Interview Questions for **{top_name}** ({top_score} Match):\n\n"
                    f"1. **Core Competency Validation**: In your previous projects, how did you utilize {', '.join(top_matched[:2]) or 'your core skills'} to solve scalability bottlenecks?\n"
                    f"2. **Gap Assessment ({missing_str})**: We noticed limited explicit experience in {missing_str}. Have you worked with related alternatives or how quickly have you onboarded onto similar tools?\n"
                    f"3. **Architecture & Reliability**: Describe how you handle error recovery, monitoring, and automated testing across your deployment pipeline.\n"
                    f"4. **Cross-Functional Collaboration**: How do you translate high-level business requirements into resilient technical deliverables?"
                )
        else:
            if is_ar:
                return (
                    "### 🎯 أهم أسئلة المقابلات التقنية لمهندسي البرمجيات والبيانات\n\n"
                    "1. **تصميم الأنظمة (System Design)**: كيف تبني بنية تحتية قابلة للتوسع (Scalable) وتتعامل مع تدفق البيانات العالي دون توقف؟\n"
                    "2. **تحسين الأداء (Optimization)**: ما هي استراتيجياتك لتحسين استعلامات SQL ومعالجة اختناقات الذاكرة والمعالجة الموزعة؟\n"
                    "3. **إدارة الأخطاء والموثوقية**: كيف تضمن عدم فقدان البيانات (Data Integrity) أثناء انقطاع الاتصال أو فشل أحد الخدمات؟\n"
                    "4. **الحوسبة السحابية وDevOps**: كيف تقوم بنشر وتأمين الحاويات (Docker/Kubernetes) وتفعيل خطوط الأتمتة CI/CD؟\n\n"
                    "💡 *اختر وظيفة ومرشحين من الشاشة الرئيسية لتوليد أسئلة مخصصة لكل مرشح بناءً على نواقصه بدقة!*"
                )
            else:
                return (
                    "### 🎯 Top Technical Interview Questions for Engineering Candidates\n\n"
                    "1. **System Scalability**: How do you architect distributed pipelines to handle sudden throughput spikes with minimal latency?\n"
                    "2. **Performance Optimization**: What strategies do you implement to optimize slow database queries and resolve execution bottlenecks?\n"
                    "3. **Fault Tolerance**: How do you maintain data consistency and idempotency during service outages and network partitions?\n"
                    "4. **Cloud & CI/CD**: How do you manage containerized workloads (Docker/Kubernetes) and automate deployment verification?\n\n"
                    "💡 *Select a job preset or screen candidates to generate candidate-specific questions automatically!*"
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
                    f"### ⚖️ مقارنة شاملة بين المتصدرين: {top_name} مقابل {sec_name}\n\n"
                    f"- **المركز الأول: {top_name} ({top_score})**\n"
                    f"  - **نقاط القوة**: تغطية مهارات أساسية ({', '.join(top_matched[:4]) or 'المهارات المطلوبة'}).\n"
                    f"  - **نقاط للتحقق**: يفتقر إلى ({', '.join(top_missing[:3]) or 'لا يوجد'}).\n\n"
                    f"- **المركز الثاني: {sec_name} ({sec_score})**\n"
                    f"  - **نقاط القوة**: توفر مهارات ({', '.join(sec_matched[:4]) or 'مهارات فرعية'}).\n"
                    f"  - **سبب الترتيب الأدنى**: نسبة تغطية تقنية أقل ونواقص في ({', '.join(sec_missing[:3]) or 'متطلبات أساسية'}).\n\n"
                    f"🏆 **التوصية**: المرشح **{top_name}** هو الأنسب للوظيفة الحالية لتطابقه الأقوى مع المتطلبات التقنية."
                )
            else:
                return (
                    f"### ⚖️ Comparative Evaluation: {top_name} vs. {sec_name}\n\n"
                    f"- **Rank #1: {top_name} ({top_score})**\n"
                    f"  - **Key Strengths**: Verified competencies in {', '.join(top_matched[:4]) or 'core requirements'}.\n"
                    f"  - **Areas to Probe**: Missing {', '.join(top_missing[:3]) or 'none'}.\n\n"
                    f"- **Rank #2: {sec_name} ({sec_score})**\n"
                    f"  - **Key Strengths**: Demonstrated skills in {', '.join(sec_matched[:4]) or 'related tools'}.\n"
                    f"  - **Reason for Lower Rank**: Lower competency coverage and missing {', '.join(sec_missing[:3]) or 'core stack'}.\n\n"
                    f"🏆 **Recommendation**: **{top_name}** demonstrates stronger overall alignment and is recommended for initial interviews."
                )
        elif candidates:
            return f"يوجد مرشح واحد حالياً في القائمة ({candidates[0].get('name', 'المرشح الأول')}). أضف مرشحين آخرين لإجراء مقارنة تفصيلية."

    # 8. Friendly Greeting / General Overview
    if is_ar:
        return (
            "### 🤖 مرحباً بك في المساعد الذكي لمراجعة السير الذاتية والتوظيف!\n\n"
            "أنا هنا لمساعدتك في كل ما يتعلق بالسير الذاتية والتوظيف ومطابقة الوظائف:\n\n"
            "- 🔍 **تحليل النواقص والمطلوب**: أرفق أي سيرة ذاتية وسأحدد لك المهارات الناقصة وهيكل الـ CV وما هو المطلوب للتأهل.\n"
            "- 🎯 **نصائح الـ ATS وتنسيق الـ CV**: اسألني عن كيفية كتابة أي قسم (الخبرات، المشاريع، المهارات، الملخص المهني).\n"
            "- 🎙️ **الاستماع الصوتي**: يمكنك الاستماع لأي رد بالضغط على أيقونة السماعة 🔉 بجانب الرسالة.\n"
            "- 📊 **توليد أسئلة المقابلات والمقارنات**: فحص وتحليل مرشحي الوظيفة وترتيبهم وتوليد أسئلة مقابلة مخصصة.\n\n"
            "💡 *كيف يمكنني مساعدتك اليوم؟ يمكنك إرفاق سيرة ذاتية عبر المشبك 📎 أو كتابة سؤالك مباشرة!*"
        )
    else:
        return (
            "### 🤖 Welcome to your AI Recruiter & Resume Consultant!\n\n"
            "I am ready to assist you with everything related to CV analysis, candidate screening, and hiring:\n\n"
            "- 🔍 **Gap & Requirements Analysis**: Attach any CV to identify missing skills, structural gaps, and required fixes.\n"
            "- 🎯 **ATS Optimization & Formatting**: Ask how to structure work experience, projects, summary, and skills.\n"
            "- 🎙️ **Voice Readout**: Click the speaker icon 🔉 on any response to hear it read aloud.\n"
            "- 📊 **Interview Questions & Comparison**: Generate targeted interview questions and candidate comparisons.\n\n"
            "💡 *How can I help you today? Feel free to attach a CV via the paperclip 📎 or type your question!*"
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
                    f"🎉 **تم إنشاء السيرة الذاتية الاحترافية بنجاح بناءً على تسجيلك الصوتي/طلبك!**\n\n"
                    f"• **المرشح:** {cv_result.get('full_name')}\n"
                    f"• **المسمى الوظيفي المستهدف:** {cv_result.get('target_role')}\n"
                    f"• **المستوى الوظيفي:** {cv_result.get('seniority')}\n"
                    f"• **المهارات الأساسية المستخرجة:** {cv_result.get('sections', {}).get('skills', '')}\n\n"
                    f"📄 **الملخص المهني المتوافق مع الـ ATS:**\n> {cv_result.get('sections', {}).get('summary', '')}\n\n"
                    f"💡 صُممت السيرة الذاتية وفق نموذج Google XYZ ومطابقة خوارزميات الـ ATS العالمية.\n"
                    f"يمكنك فحص السيرة فوراً في الخطوة 2 أو تحميلها كملف Word (.docx) أو نسخها عبر الأزرار التفاعلية أدناه:"
                )
                spoken_summary = f"تم إنشاء سيرتك الذاتية بنجاح لدور {cv_result.get('target_role')}. السيرة مطابقة تماماً لمعايير الـ ATS وجاهزة للفحص أو التحميل."
            else:
                reply_text = (
                    f"🎉 **ATS-Optimized Resume Generated Successfully!**\n\n"
                    f"• **Candidate:** {cv_result.get('full_name')}\n"
                    f"• **Target Role:** {cv_result.get('target_role')}\n"
                    f"• **Seniority:** {cv_result.get('seniority')}\n"
                    f"• **Core Skills Extracted:** {cv_result.get('sections', {}).get('skills', '')}\n\n"
                    f"📄 **ATS Executive Summary:**\n> {cv_result.get('sections', {}).get('summary', '')}\n\n"
                    f"💡 Formulated utilizing Google's XYZ action-verb model with integrated target competencies.\n"
                    f"You can instantly screen it against the job in Step 2 or download as a Word document (.docx) using the buttons below:"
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
            "3. If asked about information not found in the context, explicitly state that it is not present in the document rather than guessing.\n\n"
            "Output Guidelines:\n"
            "- When analyzing any CV or candidate, provide a clear 3-part structured breakdown:\n"
            "  1. 🎯 Matched vs. Missing Job Competencies (strictly citing verified skills).\n"
            "  2. 🏗️ CV Structure & ATS Audit (summary, experience formatting, measurable KPIs, missing sections).\n"
            "  3. 🚀 Concrete Actionable Steps (truthful, realistic steps required to reach 100% match).\n"
            "- Answer any general CV or recruitment questions (e.g. ATS optimization, writing experience/projects, interview tips) with high-value, professional advice.\n"
            "- Always respond in the EXACT same language as the user (Arabic if the user writes Arabic, English if English).\n"
            "- Format with clean Markdown headers and bullet points."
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
        return jsonify({
            "success": True,
            "reply": fallback_reply,
            "model": f"{model} (Rule-Based Fallback)",
            "source": "fallback"
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  Resume Screening Web App starting on http://127.0.0.1:5000")
    print("=" * 60 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
