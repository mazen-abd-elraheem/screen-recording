// Automated Resume Screening - Client App Logic with Interactive Voice AI & Scrolltide Engine

let currentTab = 'text';
let uploadedFiles = [];
let presetsData = [];
let currentRankedResults = [];
let currentUiLang = 'en';

// Voice Recording State
let isRecording = false;
let audioContext = null;
let mediaStream = null;
let scriptProcessor = null;
let recordedBuffers = [];
let recordingStartTime = null;
let recordingTimerInterval = null;
let speechRecognitionInstance = null;
let liveSpeechTranscript = '';

const I18N = {
  en: {
    brand_name: 'TalentRank ATS',
    brand_sub: 'NLP Screening & Voice Engine',
    nav_workspace: 'Workspace',
    nav_builder: 'Resume Builder',
    nav_tutorial: 'Voice Guide',
    nav_chat: 'AI Recruiter',
    hero_eyebrow: 'NLP ENGINE · TF-IDF + PORTER STEMMER · VOICE AI',
    hero_title: 'Screen resumes with <em class="hero-serif">calibrated</em> precision.',
    hero_desc: 'Rank candidates by verified technical skills and semantic context, audit resume structure, and generate ATS-ready profiles from one workspace.',
    hero_cta_screen: 'Start Screening',
    hero_cta_builder: 'Build ATS Resume',
    metric_weights: 'Skill to Context Weight',
    metric_voice: 'Bilingual Voice & ATS',
    metric_formats: 'Validated Parsing',
    pipeline_header: 'CALIBRATED SCORING PIPELINE',
    pipe_1_title: 'Job Specification',
    pipe_1_sub: 'Extract competencies, weights, and stack requirements',
    pipe_2_title: 'Parse & Negation Check',
    pipe_2_sub: 'Porter stemming with automatic disclaimer detection',
    pipe_3_title: 'Calibrated Leaderboard',
    pipe_3_sub: 'Ranked match tiers and targeted interview kits',
    pipe_4_title: 'ATS Resume Studio',
    pipe_4_sub: 'Build and export clean DOCX resumes from scratch',
    pipe_scroll_hint: 'SCROLL TO ENTER WORKSPACE',
    presets_label: 'Job Presets',
    preset_de: 'Data Engineer (Spark/ETL)',
    preset_ml: 'Python & Machine Learning',
    preset_react: 'Frontend React Developer',
    preset_finance: 'Finance & Accounting',
    preset_civil: 'Civil Engineering',
    preset_nurse: 'Healthcare & Nursing',
    preset_mkt: 'Digital Marketing',
    preset_clear: 'Clear All',
    preset_builder: 'Step 4: Resume Builder',
    voice_title: 'Voice Screener & Audio Assistant',
    voice_subtitle: 'Speak commands or upload audio to screen candidates',
    voice_record: 'Start Recording',
    voice_upload: 'Upload Audio',
    voice_options: 'Options & Commands',
    voice_options_hide: 'Hide Options',
    voice_guide_btn: 'Voice Guide',
    voice_lang_label: 'Language',
    voice_autoplay: 'Auto-Play Reply',
    voice_quick_title: 'Quick Commands',
    voice_user_label: 'User Audio Input',
    voice_ai_label: 'System Audio Response',
    voice_play_reply: 'Play Audio Response',
    voice_replay: 'Replay',
    step1_title: 'Job Description',
    btn_dictate_req: 'Dictate',
    step1_label: 'Target Competencies & Requirements',
    step1_placeholder: 'Paste or write target job requirements for any major (e.g., Python/SQL, AutoCAD/Revit, IFRS/Excel, Patient Care/EHR, SEO/GA4)...',
    step2_title: 'Candidate Resumes',
    tab_text: 'Text Input',
    tab_upload: 'Upload Files',
    btn_add_candidate: 'Add Another Candidate',
    dropzone_text: '<strong>Click to browse</strong> or drag and drop resume files',
    dropzone_hint: 'Supported: PDF (.pdf), Word (.docx), Text (.txt)',
    btn_screen: 'Screen & Rank Resumes',
    step3_title: 'Screening Results & Leaderboard',
    loading_text: 'Evaluating candidates with Sublinear TF-IDF & Porter Stemming...',
    empty_title: 'No Screening Results Yet',
    empty_desc: 'Select a job preset, add candidate resumes, or use a voice command, then run screening to inspect calibrated match scores and competency gaps.',
    winner_label: 'Top Ranked Candidate',
    btn_speak_review: 'Speak Review',
    rejected_header: 'Excluded Files (Invalid Resume Structure)',
    step4_title: 'AI Resume Builder',
    step4_desc: 'Build an ATS-compliant resume targeted to any role in one pass',
    btn_autofill: 'Autofill from Step 1',
    b_fullname: 'Full Name',
    b_major: 'Major / Career Field',
    b_template: 'ATS Role Template (45 Roles)',
    b_role: 'Target Role',
    b_email: 'Email',
    b_phone: 'Phone',
    b_seniority: 'Seniority Level',
    b_location: 'Location',
    b_skills: 'Skills & Domain Tools',
    b_education: 'Education & Major',
    b_expertise: 'Work Experience / Expertise (Dynamic)',
    b_add_expertise: 'Add Expertise',
    b_expertise_hint: 'Add your real roles, companies, and achievements above, or leave blank to auto-generate tailored to your selected major.',
    b_notes: 'Achievements & Project Highlights (Optional)',
    btn_generate_cv: 'Generate ATS Resume',
    builder_empty_title: 'No Resume Generated Yet',
    builder_empty_desc: 'Complete the form or click Autofill from Step 1 to generate an ATS-ready resume.',
    btn_screen_direct: 'Screen in Step 2',
    btn_copy: 'Copy Text',
    tut_title: 'Voice Tutorial & System Walkthrough',
    tut_sub: 'Spoken guide for candidate screening and NLP ranking',
    tut_play: 'Play Guide',
    tut_stop: 'Stop',
    chat_sub: 'Powered by Ollama Local LLM',
    chat_welcome_1: 'I am your AI Recruitment Consultant. I have access to your active job requirements and screening leaderboard.',
    chat_welcome_2: 'Attach a CV, record a voice prompt, or ask a question below.',
    chat_suggestions_title: 'Quick Actions & Audits',
    chip_voice_cv: 'Build CV via Voice or Chat',
    chip_gap_audit: 'Audit CV Gaps & Missing Skills',
    chip_ats_tips: 'ATS Formatting Guidelines',
    chip_interview_q: 'Interview Questions for Leader',
    chip_compare: 'Compare Top 2 Candidates',
    chat_placeholder: 'Ask about CVs, interview questions, or attach a file...'
  },
  ar: {
    brand_name: 'TalentRank ATS',
    brand_sub: 'محرك فرز السير الذاتية والصوت الذكي',
    nav_workspace: 'مساحة العمل',
    nav_builder: 'صانع السيرة الذاتية',
    nav_tutorial: 'الدليل الصوتي',
    nav_chat: 'مساعد التوظيف',
    hero_eyebrow: 'محرك المعالجة اللغوية · TF-IDF · المساعد الصوتي',
    hero_title: 'افرز السير الذاتية بدقة <em class="hero-serif">معايرة</em> وموضوعية.',
    hero_desc: 'رتب المرشحين حسب المهارات التقنية والسياق الدلالي، وافحص توافق السيرة الذاتية، وأنشئ سيرة متوافقة مع أنظمة التوظيف.',
    hero_cta_screen: 'ابدأ الفرز الآن',
    hero_cta_builder: 'أنشئ سيرة ذاتية',
    metric_weights: 'وزن المهارات والسياق',
    metric_voice: 'دعم ثنائي اللغة',
    metric_formats: 'تحقق ذكي من الملفات',
    pipeline_header: 'مراحل الفرز والتقييم',
    pipe_1_title: 'توصيف الوظيفة',
    pipe_1_sub: 'استخراج المهارات والمتطلبات التقنية الأساسية',
    pipe_2_title: 'التحليل وفحص النفي',
    pipe_2_sub: 'تحليل الجذور اللغوية واكتشاف المهارات المنفية',
    pipe_3_title: 'ترتيب المرشحين',
    pipe_3_sub: 'لوحة صدارة بالنسب المئوية وأسئلة المقابلات',
    pipe_4_title: 'صانع السيرة الذاتية',
    pipe_4_sub: 'بناء وتصدير سيرة ذاتية متوافقة مع ATS',
    pipe_scroll_hint: 'مرر للأسفل لدخول مساحة العمل',
    presets_label: 'نماذج الوظائف',
    preset_de: 'مهندس بيانات (Spark/ETL)',
    preset_ml: 'بايثون وتعلم الآلة',
    preset_react: 'مطور واجهات React',
    preset_finance: 'المالية والمحاسبة',
    preset_civil: 'الهندسة المدنية',
    preset_nurse: 'التمريض والرعاية الصحية',
    preset_mkt: 'التسويق الرقمي',
    preset_clear: 'مسح الكل',
    preset_builder: 'الخطوة 4: صانع السيرة',
    voice_title: 'المساعد الصوتي والفرز بالصوت',
    voice_subtitle: 'تحدث بالأوامر أو ارفع ملفاً صوتياً لفرز المرشحين',
    voice_record: 'بدء التسجيل',
    voice_upload: 'رفع ملف صوتي',
    voice_options: 'الخيارات والأوامر',
    voice_options_hide: 'إخفاء الخيارات',
    voice_guide_btn: 'الدليل الصوتي',
    voice_lang_label: 'اللغة',
    voice_autoplay: 'تشغيل الرد تلقائياً',
    voice_quick_title: 'أوامر سريعة',
    voice_user_label: 'تسجيل المستخدم',
    voice_ai_label: 'الرد الصوتي للنظام',
    voice_play_reply: 'تشغيل الرد الصوتي',
    voice_replay: 'إعادة',
    step1_title: 'الوصف الوظيفي',
    btn_dictate_req: 'إملاء صوتي',
    step1_label: 'المهارات والمتطلبات المستهدفة',
    step1_placeholder: 'اكتب أو الصق متطلبات الوظيفة لأي تخصص (مثل Python/SQL أو AutoCAD أو IFRS/Excel أو Patient Care أو SEO)...',
    step2_title: 'سير المرشحين الذاتية',
    tab_text: 'إدخال نصي',
    tab_upload: 'رفع ملفات',
    btn_add_candidate: 'إضافة مرشح آخر',
    dropzone_text: '<strong>اضغط للاختيار</strong> أو اسحب ملفات السير الذاتية وأفلتها هنا',
    dropzone_hint: 'الصيغ المدعومة: PDF (.pdf), Word (.docx), Text (.txt)',
    btn_screen: 'فرز وترتيب المرشحين',
    step3_title: 'نتائج الفرز ولوحة الصدارة',
    loading_text: 'جاري تقييم المرشحين وتحليل المهارات والسياق...',
    empty_title: 'لا توجد نتائج فرز بعد',
    empty_desc: 'اختر نموذج وظيفة أو أضف سير المرشحين ثم اضغط على زر الفرز لعرض الترتيب وتحليل الفجوات.',
    winner_label: 'المرشح المتصدر',
    btn_speak_review: 'استماع للتقييم',
    rejected_header: 'الملفات المستبعدة (هيكل غير مطابق للسيرة الذاتية)',
    step4_title: 'صانع السيرة الذاتية الذكي',
    step4_desc: 'أنشئ سيرة ذاتية احترافية متوافقة مع أنظمة الفرز ATS بضغطة واحدة',
    btn_autofill: 'استيراد مهارات الخطوة 1',
    b_fullname: 'الاسم الكامل',
    b_major: 'التخصص / المجال المهني',
    b_template: 'قالب الوظيفة ATS (45 وظيفة)',
    b_role: 'المسمى الوظيفي المستهدف',
    b_email: 'البريد الإلكتروني',
    b_phone: 'رقم الهاتف',
    b_seniority: 'المستوى الوظيفي',
    b_location: 'المدينة / الدولة',
    b_skills: 'المهارات والأدوات التخصصية',
    b_education: 'التعليم والتخصص الأكاديمي',
    b_expertise: 'الخبرات المهنية (إدخال ديناميكي)',
    b_add_expertise: 'إضافة خبرة',
    b_expertise_hint: 'أضف خبراتك الفعلية ومسؤولياتك أعلاه، أو اتركها فارغة للتوليد التلقائي حسب التخصص.',
    b_notes: 'الإنجازات وأبرز المشاريع (اختياري)',
    btn_generate_cv: 'إنشاء السيرة الذاتية',
    builder_empty_title: 'لم يتم إنشاء سيرة ذاتية بعد',
    builder_empty_desc: 'أكمل البيانات أو اضغط استيراد مهارات الخطوة 1 لإنشاء سيرة ذاتية جاهزة.',
    btn_screen_direct: 'فحص في الخطوة 2',
    btn_copy: 'نسخ النص',
    tut_title: 'الدليل الصوتي وشرح النظام',
    tut_sub: 'شرح تفاعلي لآلية فرز المرشحين وتقييم المهارات',
    tut_play: 'تشغيل الدليل',
    tut_stop: 'إيقاف',
    chat_sub: 'مدعوم بنماذج Ollama المحلية',
    chat_welcome_1: 'أنا مستشار التوظيف الذكي. لدي اطلاع على متطلبات الوظيفة ونتائج فرز المرشحين.',
    chat_welcome_2: 'أرفق سيرة ذاتية أو سجل رسالة صوتية أو اكتب سؤالك أدناه.',
    chat_suggestions_title: 'إجراءات سريعة ومراجعة',
    chip_voice_cv: 'إنشاء سيرة ذاتية بالصوت أو الشات',
    chip_gap_audit: 'تحليل ما ينقص السيرة الذاتية',
    chip_ats_tips: 'إرشادات اجتياز أنظمة ATS',
    chip_interview_q: 'توليد أسئلة مقابلة للمتصدر',
    chip_compare: 'مقارنة أفضل مرشحين',
    chat_placeholder: 'اسأل عن السير الذاتية أو المقابلات أو أرفق ملفاً...'
  }
};

function getUiLang() {
  return currentUiLang;
}

function setUiLanguage(lang) {
  currentUiLang = lang === 'ar' ? 'ar' : 'en';
  const dict = I18N[currentUiLang];
  document.documentElement.lang = currentUiLang;
  document.documentElement.dir = currentUiLang === 'ar' ? 'rtl' : 'ltr';

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) el.textContent = dict[key];
  });

  document.querySelectorAll('[data-i18n-html]').forEach((el) => {
    const key = el.getAttribute('data-i18n-html');
    if (dict[key]) el.innerHTML = dict[key];
  });

  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    const key = el.getAttribute('data-i18n-placeholder');
    if (dict[key]) el.setAttribute('placeholder', dict[key]);
  });

  ['uiLangEnBtn', 'uiLangEnBtnMob'].forEach((id) => {
    const btn = document.getElementById(id);
    if (btn) btn.classList.toggle('active', currentUiLang === 'en');
  });
  ['uiLangArBtn', 'uiLangArBtnMob'].forEach((id) => {
    const btn = document.getElementById(id);
    if (btn) btn.classList.toggle('active', currentUiLang === 'ar');
  });

  const drawerBody = document.getElementById('voiceDrawerBody');
  const toggleLabel = document.getElementById('voiceDrawerToggleLabel');
  if (drawerBody && toggleLabel) {
    const isExpanded = !drawerBody.classList.contains('is-collapsed');
    toggleLabel.textContent = isExpanded ? dict.voice_options_hide : dict.voice_options;
  }
}

function scrollToAnchor(selector, event) {
  if (event) event.preventDefault();
  const target = document.querySelector(selector);
  if (target) {
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function toggleMobileDrawer() {
  const drawer = document.getElementById('mobileNavDrawer');
  const btn = document.getElementById('mobileNavBtn');
  if (!drawer || !btn) return;
  const isOpen = !drawer.hasAttribute('hidden');
  if (isOpen) {
    drawer.setAttribute('hidden', '');
    btn.setAttribute('aria-expanded', 'false');
  } else {
    drawer.removeAttribute('hidden');
    btn.setAttribute('aria-expanded', 'true');
  }
}

function closeMobileDrawer() {
  const drawer = document.getElementById('mobileNavDrawer');
  const btn = document.getElementById('mobileNavBtn');
  if (drawer) drawer.setAttribute('hidden', '');
  if (btn) btn.setAttribute('aria-expanded', 'false');
}

function openVoiceDrawer() {
  const body = document.getElementById('voiceDrawerBody');
  const btn = document.getElementById('btnToggleVoiceDrawer');
  const label = document.getElementById('voiceDrawerToggleLabel');
  if (!body) return;
  body.classList.remove('is-collapsed');
  if (btn) btn.setAttribute('aria-expanded', 'true');
  if (label) label.textContent = I18N[currentUiLang].voice_options_hide;
}

function toggleVoiceDrawer() {
  const body = document.getElementById('voiceDrawerBody');
  const btn = document.getElementById('btnToggleVoiceDrawer');
  const label = document.getElementById('voiceDrawerToggleLabel');
  if (!body) return;
  const isCollapsed = body.classList.toggle('is-collapsed');
  if (btn) btn.setAttribute('aria-expanded', String(!isCollapsed));
  if (label) {
    label.textContent = isCollapsed ? I18N[currentUiLang].voice_options : I18N[currentUiLang].voice_options_hide;
  }
}

function initScrollEngine() {
  const heroStage = document.getElementById('heroStage');
  const heroInner = document.getElementById('heroInner');
  const pipelineFill = document.getElementById('heroPipelineFill');
  const pipelinePct = document.getElementById('heroPipelinePct');
  const nodes = Array.from(document.querySelectorAll('.pipeline-node'));
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let lastProgress = -1;
  let lastStep = -1;
  let rafId = 0;

  const updateHeroOnScroll = () => {
    rafId = 0;
    if (!heroStage || !heroInner) return;
    const rect = heroStage.getBoundingClientRect();
    const total = Math.max(1, rect.height * 0.72);
    const raw = Math.min(1, Math.max(0, -rect.top / total));

    if (Math.abs(raw - lastProgress) < 0.002) return;
    lastProgress = raw;

    if (!reduced) {
      const translateY = raw * -24;
      const scale = 1 - raw * 0.025;
      const opacity = 1 - Math.min(0.45, raw * 0.5);
      heroInner.style.transform = `translate3d(0, ${translateY.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`;
      heroInner.style.opacity = opacity.toFixed(3);
    }

    if (pipelineFill) {
      const pct = Math.min(100, Math.max(25, 25 + raw * 75));
      pipelineFill.style.height = `${pct.toFixed(1)}%`;
    }

    const activeStep = Math.min(nodes.length - 1, Math.floor(raw * nodes.length));
    if (activeStep !== lastStep && nodes.length > 0) {
      lastStep = activeStep;
      nodes.forEach((node, idx) => {
        node.classList.toggle('is-active', idx <= activeStep);
      });
      if (pipelinePct) {
        pipelinePct.textContent = `0${activeStep + 1} / 0${nodes.length}`;
      }
    }
  };

  const onScroll = () => {
    if (!rafId) rafId = requestAnimationFrame(updateHeroOnScroll);
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  updateHeroOnScroll();
}

function initScrollReveals() {
  const targets = () => document.querySelectorAll('[data-reveal]:not(.is-in)');
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    targets().forEach((el) => el.classList.add('is-in'));
    return;
  }

  const io = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add('is-in');
        io.unobserve(entry.target);
      }
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.04 }
  );

  targets().forEach((el) => io.observe(el));

  // Safety net so no content remains invisible
  setTimeout(() => {
    targets().forEach((el) => el.classList.add('is-in'));
  }, 1800);
}

document.addEventListener('DOMContentLoaded', async () => {
  initScrollEngine();
  initScrollReveals();

  try {
    const res = await fetch('/api/presets');
    if (res.ok) {
      presetsData = await res.json();
      loadPreset('data-engineer');
    }
  } catch (e) {
    console.error('Failed to load presets:', e);
    addCandidateRow('Candidate 1', '');
    addCandidateRow('Candidate 2', '');
  }

  setupDropzone();
  setupAudioPlayerEvents();
  setupTutorialPlayerEvents();
  fetchOllamaModels();
  initBuilderTemplates();
});

function switchCandidateTab(tab) {
  currentTab = tab;
  document.getElementById('tabTextBtn').classList.toggle('active', tab === 'text');
  document.getElementById('tabUploadBtn').classList.toggle('active', tab === 'upload');
  document.getElementById('tabTextContent').classList.toggle('active', tab === 'text');
  document.getElementById('tabUploadContent').classList.toggle('active', tab === 'upload');
}

function addCandidateRow(name = '', text = '') {
  const container = document.getElementById('candidatesList');
  const index = container.children.length + 1;
  const row = document.createElement('div');
  row.className = 'candidate-row';
  row.innerHTML = `
    <div class="candidate-row-header">
      <input type="text" class="candidate-name-input" placeholder="Candidate Name (e.g. Sarah)" value="${escapeHtml(name || `Candidate ${index}`)}">
      <div style="display:flex; align-items:center; gap:6px;">
        <button type="button" class="btn-dictate-mini" onclick="dictateCandidateRow(this)" title="Dictate Resume Text">
          <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>
          <span>Dictate</span>
        </button>
        <button type="button" class="btn-remove-row" title="Remove Candidate" onclick="this.closest('.candidate-row').remove()">
          <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>
    </div>
    <textarea class="candidate-text-area" rows="3" placeholder="Paste resume text or skills profile...">${escapeHtml(text)}</textarea>
  `;
  container.appendChild(row);
}

function clearAll() {
  document.getElementById('jobDescription').value = '';
  document.getElementById('candidatesList').innerHTML = '';
  uploadedFiles = [];
  renderFilesList();
  addCandidateRow('Candidate 1', '');
  addCandidateRow('Candidate 2', '');
  document.getElementById('resultsContainer').style.display = 'none';
  const rejSection = document.getElementById('rejectedSection');
  if (rejSection) rejSection.style.display = 'none';
  document.getElementById('emptyState').style.display = 'block';
  currentRankedResults = [];
}

function loadPreset(presetId) {
  const preset = presetsData.find(p => p.id === presetId);
  if (!preset) return;

  document.getElementById('jobDescription').value = preset.job_desc;
  const container = document.getElementById('candidatesList');
  container.innerHTML = '';

  preset.candidates.forEach(c => {
    addCandidateRow(c.name, c.text);
  });

  switchCandidateTab('text');
}

// ============================================================================
// File Dropzone Logic (.pdf, .docx, .txt)
// ============================================================================
function setupDropzone() {
  const dropzone = document.getElementById('dropzone');
  if (!dropzone) return;

  ['dragenter', 'dragover'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
    });
  });

  dropzone.addEventListener('drop', (e) => {
    const files = e.dataTransfer.files;
    handleFiles(files);
  });
}

function handleFileSelect(e) {
  handleFiles(e.target.files);
}

// Floating Toast Notification Utility
function showToast(message, type = 'info', duration = 4500) {
  let container = document.getElementById('toastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast-item ${type}`;
  toast.innerHTML = `<span>${escapeHtml(message)}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

async function handleFiles(files) {
  if (!files || files.length === 0) return;

  const dropzoneText = document.querySelector('.dropzone-text');
  const originalHtml = dropzoneText ? dropzoneText.innerHTML : '';
  if (dropzoneText) {
    dropzoneText.innerHTML = '<span class="red-pulse-dot" style="display:inline-block; margin-inline-end:6px;"></span> Validating resume structure...';
  }

  for (let i = 0; i < files.length; i++) {
    const file = files[i];
    if (uploadedFiles.some(f => f.name === file.name)) continue;

    // Verify file via /api/validate-resume endpoint
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/validate-resume', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      const valResult = (data.results && data.results[0]) ? data.results[0] : null;

      if (valResult && valResult.is_valid) {
        uploadedFiles.push(file);
        showToast(
          currentUiLang === 'ar'
            ? `تم قبول "${file.name}" كسيرة ذاتية صالحة للفرز.`
            : `Accepted "${file.name}" as a valid resume.`,
          'success',
          3500
        );
      } else {
        const reason = valResult ? valResult.reason : 'File does not match resume structure.';
        showToast(
          currentUiLang === 'ar'
            ? `تم استبعاد "${file.name}": ${reason}`
            : `Excluded "${file.name}": ${reason}`,
          'error',
          6500
        );
      }
    } catch (e) {
      console.warn('Validation network note:', e);
      uploadedFiles.push(file);
    }
  }

  if (dropzoneText) {
    dropzoneText.innerHTML = originalHtml;
  }

  renderFilesList();
}

function renderFilesList() {
  const container = document.getElementById('selectedFilesList');
  if (!container) return;

  if (uploadedFiles.length === 0) {
    container.innerHTML = '';
    return;
  }

  container.innerHTML = uploadedFiles.map((file, idx) => `
    <div class="file-item">
      <div class="file-name-wrap">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
        <span class="file-name">${escapeHtml(file.name)} (${(file.size / 1024).toFixed(1)} KB)</span>
      </div>
      <button type="button" class="btn-remove-row" onclick="removeFile(${idx})" title="Remove file">
        <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
      </button>
    </div>
  `).join('');
}

function removeFile(index) {
  uploadedFiles.splice(index, 1);
  renderFilesList();
}

// ============================================================================
// Screening Execution
// ============================================================================
async function runScreening() {
  const jobDesc = document.getElementById('jobDescription').value.trim();
  if (!jobDesc) {
    alert('Please enter a Job Description.');
    return;
  }

  const loading = document.getElementById('loadingState');
  const empty = document.getElementById('emptyState');
  const container = document.getElementById('resultsContainer');

  loading.style.display = 'block';
  empty.style.display = 'none';
  container.style.display = 'none';

  try {
    let response;

    if (currentTab === 'upload' && uploadedFiles.length > 0) {
      const formData = new FormData();
      formData.append('job_description', jobDesc);
      uploadedFiles.forEach(file => {
        formData.append('files[]', file);
      });
      response = await fetch('/api/screen', {
        method: 'POST',
        body: formData
      });
    } else {
      const candidateRows = document.querySelectorAll('.candidate-row');
      const candidates = [];
      candidateRows.forEach(row => {
        const nameInput = row.querySelector('.candidate-name-input');
        const textInput = row.querySelector('.candidate-text-area');
        const name = nameInput ? nameInput.value.trim() : '';
        const text = textInput ? textInput.value.trim() : '';
        if (name && text) {
          candidates.push({ name, text });
        }
      });

      if (candidates.length === 0) {
        alert('Please enter at least one candidate with a name and resume text.');
        loading.style.display = 'none';
        empty.style.display = 'block';
        return;
      }

      response = await fetch('/api/screen', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_description: jobDesc,
          candidates: candidates
        })
      });
    }

    const data = await response.json();
    loading.style.display = 'none';

    if (!response.ok) {
      if (data.rejected && data.rejected.length > 0) {
        data.rejected.forEach(r => {
          showToast(`Excluded "${r.filename || r.name}": ${r.reason}`, 'error', 7000);
        });
      }
      alert(data.error || 'Failed to screen resumes.');
      empty.style.display = 'block';
      return;
    }

    displayResults(data);

  } catch (err) {
    loading.style.display = 'none';
    empty.style.display = 'block';
    alert('Network error: ' + err.message);
  }
}

function displayResults(data) {
  const empty = document.getElementById('emptyState');
  const container = document.getElementById('resultsContainer');
  const rankList = document.getElementById('rankList');

  empty.style.display = 'none';
  container.style.display = 'block';

  currentRankedResults = data.ranked || [];

  // Winner banner
  const top = currentRankedResults[0];
  if (top) {
    document.getElementById('winnerName').textContent = top.name;
    document.getElementById('winnerScore').textContent = `${top.score_percent} Match Score`;
  }

  // Render cards
  rankList.innerHTML = currentRankedResults.map((c, i) => {
    const isFirst = i === 0;
    const progressWidth = Math.min(100, Math.max(5, c.score * 100));

    const matchedChips = (c.matched_keywords && c.matched_keywords.length)
      ? c.matched_keywords.map(k => `<span class="chip matched"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>${escapeHtml(k)}</span>`).join('')
      : '<span class="chip chip-empty">None detected</span>';

    const missingChips = (c.missing_keywords && c.missing_keywords.length)
      ? c.missing_keywords.map(k => `<span class="chip missing"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>${escapeHtml(k)}</span>`).join('')
      : '<span class="chip chip-empty">None missing</span>';

    const negatedChips = (c.negated_keywords && c.negated_keywords.length)
      ? c.negated_keywords.map(k => `<span class="chip negated"><svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>Negated: ${escapeHtml(k)}</span>`).join('')
      : '';

    return `
      <div class="rank-card ${isFirst ? 'rank-1' : ''}">
        <div class="rank-card-header">
          <div class="rank-badge-wrap">
            <span class="rank-position">#${c.rank}</span>
            <span class="rank-name">${escapeHtml(c.name)}</span>
          </div>
          <span class="tier-badge ${c.tier}">${c.badge}</span>
        </div>

        <div class="score-progress-wrap">
          <div class="score-header">
            <span>Overall Recruitment Match Score</span>
            <span class="score-percentage">${c.score_percent}</span>
          </div>
          <div class="progress-bar-bg">
            <div class="progress-bar-fill" style="width: ${progressWidth}%"></div>
          </div>
          <div class="sub-scores-row">
            <span class="sub-score-item">
              <span class="sub-score-label">Skills Match (80%):</span>
              <strong class="sub-score-val">${c.skill_match_percent || c.score_percent}</strong>
              <span class="sub-score-detail">(${c.skills_ratio || ''})</span>
            </span>
            <span class="sub-score-item">
              <span class="sub-score-label">Context Relevance (20%):</span>
              <strong class="sub-score-val">${c.context_match_percent || c.score_percent}</strong>
            </span>
          </div>
        </div>

        <div class="keywords-section">
          ${c.negated_keywords && c.negated_keywords.length ? `
          <div class="chip-row">
            <span class="chip-label" style="color: #dc2626;">Penalized:</span>
            ${negatedChips}
          </div>` : ''}
          <div class="chip-row">
            <span class="chip-label">Matched:</span>
            ${matchedChips}
          </div>
          <div class="chip-row">
            <span class="chip-label">Missing:</span>
            ${missingChips}
          </div>
        </div>

        <div class="card-action-bar" style="margin-top: 10px;">
          <button type="button" class="btn-interview-kit" onclick="openInterviewKit('${escapeHtml(c.name)}', ${i})">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"></circle>
              <circle cx="12" cy="12" r="6"></circle>
              <circle cx="12" cy="12" r="2"></circle>
            </svg>
            <span>${currentUiLang === 'ar' ? 'محاكاة المقابلة التقنية' : 'Technical Interview Simulator'}</span>
          </button>
        </div>
      </div>
    `;
  }).join('');

  // Render Excluded / Rejected Non-CV Files Section
  const rejSection = document.getElementById('rejectedSection');
  const rejList = document.getElementById('rejectedList');
  if (rejSection && rejList) {
    if (data.rejected && data.rejected.length > 0) {
      rejSection.style.display = 'block';
      rejList.innerHTML = data.rejected.map(r => `
        <div class="rejected-card">
          <div class="rejected-card-header">
            <div class="rejected-title-wrap">
              <span class="rejected-badge">${currentUiLang === 'ar' ? 'مستبعد - ليس سيرة ذاتية' : 'Excluded - Not a Resume'}</span>
              <strong class="rejected-name">${escapeHtml(r.filename || r.name)}</strong>
            </div>
          </div>
          <p class="rejected-reason">${escapeHtml(r.reason)}</p>
        </div>
      `).join('');
    } else {
      rejSection.style.display = 'none';
      rejList.innerHTML = '';
    }
  }
}

// ============================================================================
// Interactive Voice Recording & Voice AI Pipeline
// ============================================================================

async function toggleVoiceRecording() {
  if (!isRecording) {
    await startVoiceRecording();
  } else {
    await stopVoiceRecordingAndSend();
  }
}

async function startVoiceRecording() {
  openVoiceDrawer();
  try {
    // Request microphone access
    mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    
    // Setup Web Audio API for PCM WAV capture
    audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
    const sourceNode = audioContext.createMediaStreamSource(mediaStream);
    
    // ScriptProcessor for raw Float32 mono samples
    scriptProcessor = audioContext.createScriptProcessor(4096, 1, 1);
    recordedBuffers = [];

    scriptProcessor.onaudioprocess = (e) => {
      if (!isRecording) return;
      const inputData = e.inputBuffer.getChannelData(0);
      recordedBuffers.push(new Float32Array(inputData));
    };

    sourceNode.connect(scriptProcessor);
    scriptProcessor.connect(audioContext.destination);

    // Optional: Start Web Speech API transcription in parallel for instant client feedback
    liveSpeechTranscript = '';
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRec) {
      try {
        speechRecognitionInstance = new SpeechRec();
        const selectedLang = document.getElementById('voiceLangSelect').value;
        speechRecognitionInstance.lang = selectedLang === 'ar' ? 'ar-EG' : (selectedLang === 'en' ? 'en-US' : 'en-US');
        speechRecognitionInstance.continuous = true;
        speechRecognitionInstance.interimResults = true;
        speechRecognitionInstance.onresult = (evt) => {
          let text = '';
          for (let i = 0; i < evt.results.length; ++i) {
            text += evt.results[i][0].transcript;
          }
          liveSpeechTranscript = text;
          if (text) {
            document.getElementById('recordingStatusText').textContent = `Hearing: "${text}"`;
          }
        };
        speechRecognitionInstance.start();
      } catch (err) {
        console.warn('SpeechRecognition initialization note:', err);
      }
    }

    // UI Updates
    isRecording = true;
    recordingStartTime = Date.now();
    
    const recordBtn = document.getElementById('btnVoiceRecord');
    recordBtn.classList.add('recording');
    document.getElementById('voiceMicIcon').innerHTML = `
      <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
        <rect x="6" y="6" width="12" height="12" rx="2"></rect>
      </svg>
    `;
    document.getElementById('voiceRecordText').textContent = 'Stop & Send Recording';
    document.getElementById('voiceTimer').style.display = 'inline-block';
    document.getElementById('recordingVisualizer').style.display = 'flex';
    document.getElementById('recordingStatusText').textContent = 'Recording your voice... Speak now!';

    // Timer interval
    clearInterval(recordingTimerInterval);
    recordingTimerInterval = setInterval(() => {
      const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
      const mins = String(Math.floor(elapsed / 60)).padStart(2, '0');
      const secs = String(elapsed % 60).padStart(2, '0');
      document.getElementById('voiceTimer').textContent = `${mins}:${secs}`;
    }, 500);

  } catch (err) {
    console.error('Microphone access failed:', err);
    alert('Microphone access denied or unavailable: ' + err.message + '\nYou can also upload an audio file using the "Upload Audio File" button.');
  }
}

async function stopVoiceRecordingAndSend() {
  if (!isRecording) return;
  isRecording = false;

  // Clear timer
  clearInterval(recordingTimerInterval);

  // Stop Web Speech if active
  if (speechRecognitionInstance) {
    try { speechRecognitionInstance.stop(); } catch (e) {}
  }

  // Disconnect Audio Nodes
  if (scriptProcessor) scriptProcessor.disconnect();
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop());
  }

  // Reset Record Button UI
  const recordBtn = document.getElementById('btnVoiceRecord');
  recordBtn.classList.remove('recording');
  document.getElementById('voiceMicIcon').innerHTML = `
    <svg class="icon-record-mic" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
      <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
      <line x1="12" y1="19" x2="12" y2="23"></line>
      <line x1="8" y1="23" x2="16" y2="23"></line>
    </svg>
  `;
  document.getElementById('voiceRecordText').textContent = 'Start Voice Recording';
  document.getElementById('voiceTimer').style.display = 'none';
  document.getElementById('recordingVisualizer').style.display = 'none';

  // Merge audio buffers into a single PCM Float32Array
  let totalLength = 0;
  for (const b of recordedBuffers) totalLength += b.length;
  const mergedSamples = new Float32Array(totalLength);
  let offset = 0;
  for (const b of recordedBuffers) {
    mergedSamples.set(b, offset);
    offset += b.length;
  }

  const sampleRate = (audioContext && audioContext.sampleRate) ? audioContext.sampleRate : 16000;
  if (audioContext) {
    try { audioContext.close(); } catch (e) {}
  }

  // Encode to Standard 16-bit PCM WAV Blob
  const wavBlob = encodeWAV(mergedSamples, sampleRate);

  // Send to backend Voice Interaction endpoint
  await sendVoiceInteraction(wavBlob, liveSpeechTranscript);
}

// Standard 16-bit mono PCM WAV Encoder
function encodeWAV(samples, sampleRate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);

  // RIFF identifier
  writeString(view, 0, 'RIFF');
  view.setUint32(4, 36 + samples.length * 2, true);
  writeString(view, 8, 'WAVE');
  
  // Format chunk identifier
  writeString(view, 12, 'fmt ');
  view.setUint32(16, 16, true);          // SubChunk1Size (16 for PCM)
  view.setUint16(20, 1, true);           // AudioFormat (1 = PCM)
  view.setUint16(22, 1, true);           // NumChannels (1 = Mono)
  view.setUint32(24, sampleRate, true);  // SampleRate
  view.setUint32(28, sampleRate * 2, true); // ByteRate (SampleRate * NumChannels * BitsPerSample/8)
  view.setUint16(32, 2, true);           // BlockAlign (NumChannels * BitsPerSample/8)
  view.setUint16(34, 16, true);          // BitsPerSample (16 bits)

  // Data chunk identifier
  writeString(view, 36, 'data');
  view.setUint32(40, samples.length * 2, true);

  // Float32 to 16-bit PCM
  let index = 44;
  for (let i = 0; i < samples.length; i++, index += 2) {
    let s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(index, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
  }

  return new Blob([view], { type: 'audio/wav' });
}

function writeString(view, offset, string) {
  for (let i = 0; i < string.length; i++) {
    view.setUint8(offset + i, string.charCodeAt(i));
  }
}

// Handle Uploading an Audio File
async function handleAudioUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  await sendVoiceInteraction(file, '');
  event.target.value = ''; // Reset input
}

// Send Voice Interaction to Backend
async function sendVoiceInteraction(audioBlobOrFile, fallbackText = '') {
  openVoiceDrawer();
  const convBox = document.getElementById('voiceConversationBox');
  const userText = document.getElementById('userTranscriptText');
  const aiText = document.getElementById('aiTranscriptText');
  const userPlayer = document.getElementById('userAudioPlayer');
  const actionTag = document.getElementById('voiceActionTag');

  convBox.style.display = 'flex';
  userText.textContent = fallbackText || 'Processing and transcribing your voice record...';
  aiText.textContent = 'Analyzing voice input and generating audio response...';
  actionTag.textContent = 'Processing...';

  // If user provided a local audio blob, show player
  if (audioBlobOrFile instanceof Blob) {
    userPlayer.src = URL.createObjectURL(audioBlobOrFile);
    userPlayer.style.display = 'block';
  } else {
    userPlayer.style.display = 'none';
  }

  // Gather current job description and candidates
  const jobDesc = document.getElementById('jobDescription').value.trim();
  const candidateRows = document.querySelectorAll('.candidate-row');
  const candidateNames = [];
  const candidateTexts = [];
  candidateRows.forEach(row => {
    const n = row.querySelector('.candidate-name-input')?.value.trim();
    const t = row.querySelector('.candidate-text-area')?.value.trim();
    if (n && t) {
      candidateNames.push(n);
      candidateTexts.push(t);
    }
  });

  const selectedLang = document.getElementById('voiceLangSelect').value;

  const formData = new FormData();
  if (audioBlobOrFile) {
    formData.append('audio', audioBlobOrFile, 'recording.wav');
  }
  if (fallbackText) {
    formData.append('fallback_text', fallbackText);
  }
  formData.append('language', selectedLang);
  formData.append('job_description', jobDesc);
  candidateNames.forEach(n => formData.append('candidate_names[]', n));
  candidateTexts.forEach(t => formData.append('candidate_texts[]', t));

  try {
    const res = await fetch('/api/voice/interact', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();

    if (!res.ok) {
      userText.textContent = fallbackText || 'Audio record processed.';
      aiText.textContent = data.error || 'Voice processing failed.';
      actionTag.textContent = 'Error';
      return;
    }

    // Update User Transcript Bubble
    userText.textContent = data.transcribed_text || fallbackText || '(Unrecognized speech)';

    // Update AI Voice Response Bubble
    aiText.textContent = data.response_text;
    actionTag.textContent = data.action ? data.action.toUpperCase() : 'VOICE REPLY';

    // Play Voice Response Audio
    if (data.audio_base64) {
      openVoiceDrawer();
      loadAiVoiceAudio(data.audio_base64);
    }

    // Execute Client-side Actions triggered by voice
    if (data.action === 'screen' && data.ranked) {
      displayResults(data);
    } else if (data.action === 'load_preset' && data.action_data?.preset_id) {
      loadPreset(data.action_data.preset_id);
    } else if (data.action === 'update_job' && data.action_data?.job_description) {
      document.getElementById('jobDescription').value = data.action_data.job_description;
    }

  } catch (err) {
    console.error('Voice interaction error:', err);
    aiText.textContent = 'Network error communicating with voice server: ' + err.message;
    actionTag.textContent = 'Connection Error';
  }
}

// Simulate Voice Query (Quick voice prompts)
async function simulateVoiceQuery(queryText) {
  const convBox = document.getElementById('voiceConversationBox');
  const userText = document.getElementById('userTranscriptText');
  const aiText = document.getElementById('aiTranscriptText');
  const userPlayer = document.getElementById('userAudioPlayer');

  convBox.style.display = 'flex';
  userPlayer.style.display = 'none';
  userText.textContent = `"${queryText}"`;
  aiText.textContent = 'Processing request and formulating voice reply...';

  await sendVoiceInteraction(null, queryText);
}

// Load and optionally Auto-play the AI Voice Audio Response
function loadAiVoiceAudio(audioDataUri) {
  const player = document.getElementById('aiAudioPlayer');
  player.src = audioDataUri;

  const autoPlay = document.getElementById('autoPlayVoiceToggle').checked;
  if (autoPlay) {
    player.play().catch(e => {
      console.log('Auto-play was prevented by browser policy (user gesture required):', e);
    });
  }
}

function setupAudioPlayerEvents() {
  const player = document.getElementById('aiAudioPlayer');
  const waveAnim = document.getElementById('aiWaveAnim');
  const playIcon = document.getElementById('playPauseIcon');
  const timeLabel = document.getElementById('aiAudioTime');

  if (!player) return;

  const svgPlay = `
    <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
      <polygon points="5 3 19 12 5 21 5 3"></polygon>
    </svg>
  `;
  const svgPause = `
    <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
      <rect x="6" y="4" width="4" height="16"></rect>
      <rect x="14" y="4" width="4" height="16"></rect>
    </svg>
  `;

  player.addEventListener('play', () => {
    waveAnim.classList.add('playing');
    playIcon.innerHTML = svgPause;
  });

  player.addEventListener('pause', () => {
    waveAnim.classList.remove('playing');
    playIcon.innerHTML = svgPlay;
  });

  player.addEventListener('ended', () => {
    waveAnim.classList.remove('playing');
    playIcon.innerHTML = svgPlay;
  });

  player.addEventListener('timeupdate', () => {
    if (player.duration) {
      const cur = Math.floor(player.currentTime);
      const total = Math.floor(player.duration);
      timeLabel.textContent = `${cur}s / ${total}s`;
    }
  });
}

function togglePlayAiAudio() {
  const player = document.getElementById('aiAudioPlayer');
  if (!player.src) return;

  if (player.paused) {
    player.play();
  } else {
    player.pause();
  }
}

function replayAiAudio() {
  const player = document.getElementById('aiAudioPlayer');
  if (!player.src) return;
  player.currentTime = 0;
  player.play();
}

// ============================================================================
// Mini Dictation on Specific Text Fields
// ============================================================================
let activeDictationTarget = null;
let dictationRecognition = null;

function dictateField(targetId) {
  const textarea = document.getElementById(targetId);
  const btn = document.getElementById('btnDictateJob');
  handleFieldDictation(textarea, btn);
}

function dictateCandidateRow(buttonElement) {
  const row = buttonElement.closest('.candidate-row');
  const textarea = row.querySelector('.candidate-text-area');
  handleFieldDictation(textarea, buttonElement);
}

function handleFieldDictation(textareaElement, buttonElement) {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    alert('Voice recognition in field requires a modern browser supporting Web Speech API (Chrome/Edge/Safari), or use the main Voice Screener at the top.');
    return;
  }

  const setDictateBtnState = (btn, isListening) => {
    if (isListening) {
      btn.classList.add('dictating');
      btn.innerHTML = `
        <span class="red-pulse-dot" style="width:7px; height:7px; display:inline-block;"></span>
        <span>Listening...</span>
      `;
    } else {
      btn.classList.remove('dictating');
      btn.innerHTML = `
        <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
          <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
          <line x1="12" y1="19" x2="12" y2="23"></line>
          <line x1="8" y1="23" x2="16" y2="23"></line>
        </svg>
        <span>Dictate</span>
      `;
    }
  };

  if (activeDictationTarget === textareaElement && dictationRecognition) {
    // Stop dictation
    dictationRecognition.stop();
    activeDictationTarget = null;
    setDictateBtnState(buttonElement, false);
    return;
  }

  try {
    dictationRecognition = new SpeechRec();
    const selectedLang = document.getElementById('voiceLangSelect').value;
    dictationRecognition.lang = selectedLang === 'ar' ? 'ar-EG' : (selectedLang === 'en' ? 'en-US' : 'en-US');
    dictationRecognition.continuous = false;
    dictationRecognition.interimResults = false;

    setDictateBtnState(buttonElement, true);
    activeDictationTarget = textareaElement;

    dictationRecognition.onresult = (e) => {
      const transcript = e.results[0][0].transcript;
      const current = textareaElement.value.trim();
      textareaElement.value = current ? `${current} ${transcript}` : transcript;
    };

    dictationRecognition.onend = () => {
      setDictateBtnState(buttonElement, false);
      activeDictationTarget = null;
    };

    dictationRecognition.onerror = (e) => {
      console.warn('Dictation error:', e);
      setDictateBtnState(buttonElement, false);
      activeDictationTarget = null;
    };

    dictationRecognition.start();

  } catch (err) {
    console.error('Dictation setup failed:', err);
    setDictateBtnState(buttonElement, false);
  }
}

// Speak the winner candidate review using TTS
async function speakCurrentWinner() {
  if (!currentRankedResults || currentRankedResults.length === 0) {
    alert('Please screen resumes first to review the top candidate.');
    return;
  }

  const top = currentRankedResults[0];
  const skills = (top.matched_keywords && top.matched_keywords.length)
    ? top.matched_keywords.slice(0, 4).join(', ')
    : 'core job requirements';

  const selectedLang = document.getElementById('voiceLangSelect').value;
  const isAr = selectedLang === 'ar';

  const textToSpeak = isAr
    ? `أفضل مرشح هو ${top.name} بنسبة توافق ${top.score_percent}. من أهم مهاراته المطابقة: ${skills}.`
    : `The top ranked candidate is ${top.name} with an overall match score of ${top.score_percent}. Top matching skills include: ${skills}.`;

  try {
    const res = await fetch('/api/voice/speak', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: textToSpeak,
        language: isAr ? 'ar' : 'en'
      })
    });
    const data = await res.json();
    if (data.audio_base64) {
      openVoiceDrawer();
      loadAiVoiceAudio(data.audio_base64);
      // Show in AI bubble
      const convBox = document.getElementById('voiceConversationBox');
      const aiText = document.getElementById('aiTranscriptText');
      const actionTag = document.getElementById('voiceActionTag');
      convBox.style.display = 'flex';
      aiText.textContent = textToSpeak;
      actionTag.textContent = 'TOP CANDIDATE REVIEW';
    }
  } catch (err) {
    alert('Failed to generate speech for top candidate: ' + err.message);
  }
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// ============================================================================
// Voice Tutorial Speaker & Guide Logic
// ============================================================================
let tutorialAudioData = null;
let tutorialSteps = [];
const tutorialClientCache = {};
let isTutorialLoading = false;

async function openVoiceTutorial(requestedLang) {
  const modal = document.getElementById('voiceTutorialBackdrop');
  if (!modal) return;
  modal.style.display = 'flex';

  const select = document.getElementById('tutorialLangSelect');
  const lang = requestedLang || (select ? select.value : 'en') || 'en';
  if (select) select.value = lang;

  // Use cached tutorial audio and steps if already fetched
  if (tutorialClientCache[lang]) {
    applyTutorialData(tutorialClientCache[lang]);
    return;
  }

  // Prevent duplicate concurrent requests
  if (isTutorialLoading) return;
  isTutorialLoading = true;

  const stepsContainer = document.getElementById('tutorialStepsContainer');
  if (stepsContainer) {
    stepsContainer.innerHTML = '<p style="color:var(--text-muted); font-size:0.85rem; grid-column:span 2; text-align:center;">Loading interactive spoken guide...</p>';
  }

  try {
    const res = await fetch(`/api/tutorial/voice?language=${lang}`);
    const data = await res.json();

    if (data.success) {
      tutorialClientCache[lang] = data;
      applyTutorialData(data);
    }
  } catch (err) {
    console.error('Failed to load voice tutorial:', err);
    if (stepsContainer) {
      stepsContainer.innerHTML = '<p style="color:var(--rose-text); font-size:0.85rem;">Failed to load voice tutorial audio.</p>';
    }
  } finally {
    isTutorialLoading = false;
  }
}

function applyTutorialData(data) {
  tutorialAudioData = data;
  tutorialSteps = data.steps || [];
  renderTutorialSteps(tutorialSteps);

  const player = document.getElementById('tutorialAudioPlayer');
  if (player && data.audio_base64) {
    // Pause other audio players to prevent sound conflict
    const aiPlayer = document.getElementById('aiAudioPlayer');
    if (aiPlayer && !aiPlayer.paused) aiPlayer.pause();

    player.loop = false;
    player.src = data.audio_base64;
    player.currentTime = 0;
    player.play().catch(e => console.log('Tutorial auto-play note:', e));
  }
}

function renderTutorialSteps(steps) {
  const container = document.getElementById('tutorialStepsContainer');
  if (!container) return;

  container.innerHTML = steps.map((s, idx) => `
    <div class="tutorial-step-card ${idx === 0 ? 'active-step' : ''}" id="tutorialStepCard_${idx}">
      <span class="step-card-num">${s.step}</span>
      <div class="step-card-content">
        <h5>${escapeHtml(s.title)}</h5>
        <p>${escapeHtml(s.description)}</p>
      </div>
    </div>
  `).join('');
}

function stopTutorialAudio() {
  const player = document.getElementById('tutorialAudioPlayer');
  if (!player) return;
  player.pause();
  player.currentTime = 0;

  const waveAnim = document.getElementById('tutorialWaveAnim');
  const playIcon = document.getElementById('tutorialPlayIcon');
  const playLabel = document.getElementById('tutorialPlayLabel');
  if (waveAnim) waveAnim.classList.remove('playing');
  if (playIcon) {
    playIcon.innerHTML = `
      <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
        <polygon points="5 3 19 12 5 21 5 3"></polygon>
      </svg>
    `;
  }
  if (playLabel) playLabel.textContent = 'Play Voice Tutorial';

  document.querySelectorAll('.tutorial-step-card').forEach((card, idx) => {
    card.classList.toggle('active-step', idx === 0);
  });
}

function closeVoiceTutorial(e) {
  if (e && e.target && e.target !== document.getElementById('voiceTutorialBackdrop') && !e.target.closest('.btn-close-modal')) {
    return;
  }
  const modal = document.getElementById('voiceTutorialBackdrop');
  if (modal) modal.style.display = 'none';

  stopTutorialAudio();
}

function switchTutorialLanguage(lang) {
  openVoiceTutorial(lang);
}

function togglePlayTutorialAudio() {
  const player = document.getElementById('tutorialAudioPlayer');
  if (!player || !player.src) return;

  if (player.paused) {
    player.play();
  } else {
    player.pause();
  }
}

function replayTutorialAudio() {
  const player = document.getElementById('tutorialAudioPlayer');
  if (!player || !player.src) return;
  player.currentTime = 0;
  player.play();
}

function setupTutorialPlayerEvents() {
  const player = document.getElementById('tutorialAudioPlayer');
  const waveAnim = document.getElementById('tutorialWaveAnim');
  const playIcon = document.getElementById('tutorialPlayIcon');
  const playLabel = document.getElementById('tutorialPlayLabel');
  const timeLabel = document.getElementById('tutorialAudioTime');

  if (!player) return;
  player.loop = false; // Strictly prevent looping

  const svgPlay = `
    <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
      <polygon points="5 3 19 12 5 21 5 3"></polygon>
    </svg>
  `;
  const svgPause = `
    <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
      <rect x="6" y="4" width="4" height="16"></rect>
      <rect x="14" y="4" width="4" height="16"></rect>
    </svg>
  `;

  player.addEventListener('play', () => {
    if (waveAnim) waveAnim.classList.add('playing');
    if (playIcon) playIcon.innerHTML = svgPause;
    if (playLabel) playLabel.textContent = 'Pause Guide';
  });

  player.addEventListener('pause', () => {
    if (waveAnim) waveAnim.classList.remove('playing');
    if (playIcon) playIcon.innerHTML = svgPlay;
    if (playLabel) playLabel.textContent = 'Play Guide';
  });

  player.addEventListener('ended', () => {
    if (waveAnim) waveAnim.classList.remove('playing');
    if (playIcon) playIcon.innerHTML = svgPlay;
    if (playLabel) playLabel.textContent = 'Play Guide';
    player.currentTime = 0;
    // Clean stop without looping or re-triggering
    document.querySelectorAll('.tutorial-step-card').forEach((card, idx) => {
      card.classList.toggle('active-step', idx === 0);
    });
  });

  player.addEventListener('timeupdate', () => {
    if (player.duration) {
      const cur = Math.floor(player.currentTime);
      const total = Math.floor(player.duration);
      if (timeLabel) timeLabel.textContent = `${cur}s / ${total}s`;

      const progress = player.currentTime / player.duration;
      const stepIndex = Math.min(3, Math.floor(progress * 4));
      document.querySelectorAll('.tutorial-step-card').forEach((card, idx) => {
        card.classList.toggle('active-step', idx === stepIndex);
      });
    }
  });

  // Close tutorial modal on Escape key press
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const modal = document.getElementById('voiceTutorialBackdrop');
      if (modal && modal.style.display !== 'none') {
        closeVoiceTutorial();
      }
    }
  });
}

// ============================================================================
// Ollama AI Recruitment Assistant Chatbot with Interactive Voice Recording
// ============================================================================
let chatHistory = [];
let isChatRecording = false;
let chatAudioContext = null;
let chatMediaStream = null;
let chatScriptProcessor = null;
let chatRecordedBuffers = [];
let chatRecordingStartTime = null;
let chatRecordingTimerInterval = null;
let chatSpeechRecInstance = null;
let chatLiveSpeechTranscript = '';

async function toggleChatVoiceRecording() {
  if (!isChatRecording) {
    await startChatVoiceRecording();
  } else {
    await stopChatVoiceRecordingAndSend();
  }
}

async function startChatVoiceRecording() {
  // Stop other playing audio
  stopTutorialAudio();
  const aiPlayer = document.getElementById('aiAudioPlayer');
  if (aiPlayer && !aiPlayer.paused) aiPlayer.pause();

  try {
    chatMediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    chatAudioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
    const sourceNode = chatAudioContext.createMediaStreamSource(chatMediaStream);

    chatScriptProcessor = chatAudioContext.createScriptProcessor(4096, 1, 1);
    chatRecordedBuffers = [];

    chatScriptProcessor.onaudioprocess = (e) => {
      if (!isChatRecording) return;
      const inputData = e.inputBuffer.getChannelData(0);
      chatRecordedBuffers.push(new Float32Array(inputData));
    };

    sourceNode.connect(chatScriptProcessor);
    chatScriptProcessor.connect(chatAudioContext.destination);

    // Parallel Speech Recognition for real-time visual feedback
    chatLiveSpeechTranscript = '';
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRec) {
      try {
        chatSpeechRecInstance = new SpeechRec();
        const selectedLang = document.getElementById('voiceLangSelect') ? document.getElementById('voiceLangSelect').value : 'auto';
        chatSpeechRecInstance.lang = selectedLang === 'ar' ? 'ar-EG' : 'en-US';
        chatSpeechRecInstance.continuous = true;
        chatSpeechRecInstance.interimResults = true;
        chatSpeechRecInstance.onresult = (evt) => {
          let text = '';
          for (let i = 0; i < evt.results.length; ++i) {
            text += evt.results[i][0].transcript;
          }
          chatLiveSpeechTranscript = text;
          if (text) {
            const statusEl = document.getElementById('chatRecStatusText');
            if (statusEl) statusEl.textContent = `Hearing: "${text.slice(-30)}"`;
          }
        };
        chatSpeechRecInstance.start();
      } catch (err) {
        console.warn('Chat SpeechRecognition init note:', err);
      }
    }

    // UI Updates
    isChatRecording = true;
    chatRecordingStartTime = Date.now();

    const banner = document.getElementById('chatRecordingBanner');
    if (banner) banner.style.display = 'flex';

    const micBtn = document.getElementById('btnChatMic');
    if (micBtn) {
      micBtn.classList.add('recording');
      micBtn.title = 'Stop Voice Recording & Send (إنهاء وإرسال التسجيل)';
    }

    const statusEl = document.getElementById('chatRecStatusText');
    if (statusEl) statusEl.textContent = 'Recording Voice Message... Speak clearly';

    // Start Recording Timer
    clearInterval(chatRecordingTimerInterval);
    chatRecordingTimerInterval = setInterval(() => {
      const elapsed = Math.floor((Date.now() - chatRecordingStartTime) / 1000);
      const mins = String(Math.floor(elapsed / 60)).padStart(2, '0');
      const secs = String(elapsed % 60).padStart(2, '0');
      const timerEl = document.getElementById('chatRecTimer');
      if (timerEl) timerEl.textContent = `${mins}:${secs}`;
    }, 500);

  } catch (err) {
    console.error('Chat microphone access failed:', err);
    alert(
      'Microphone Access Error: ' +
      (err.name === 'NotAllowedError'
        ? 'Microphone permission was denied. Allow microphone access in your browser address bar.'
        : err.message)
    );
  }
}

async function stopChatVoiceRecordingAndSend() {
  if (!isChatRecording) return;
  isChatRecording = false;

  clearInterval(chatRecordingTimerInterval);

  if (chatSpeechRecInstance) {
    try { chatSpeechRecInstance.stop(); } catch (e) {}
  }

  if (chatScriptProcessor) chatScriptProcessor.disconnect();
  if (chatMediaStream) {
    chatMediaStream.getTracks().forEach(track => track.stop());
  }

  const micBtn = document.getElementById('btnChatMic');
  if (micBtn) {
    micBtn.classList.remove('recording');
    micBtn.title = 'Record Voice Message (تسجيل صوتي)';
  }

  const statusEl = document.getElementById('chatRecStatusText');
  if (statusEl) statusEl.textContent = 'Transcribing voice record...';

  // Merge Float32Array PCM samples
  let totalLength = 0;
  for (const b of chatRecordedBuffers) totalLength += b.length;
  const mergedSamples = new Float32Array(totalLength);
  let offset = 0;
  for (const b of chatRecordedBuffers) {
    mergedSamples.set(b, offset);
    offset += b.length;
  }

  const sampleRate = (chatAudioContext && chatAudioContext.sampleRate) ? chatAudioContext.sampleRate : 16000;
  if (chatAudioContext) {
    try { chatAudioContext.close(); } catch (e) {}
  }

  const banner = document.getElementById('chatRecordingBanner');
  if (banner) banner.style.display = 'none';

  // Ignore ultra short clicks (< 0.25s) unless live speech captured
  if (mergedSamples.length < sampleRate * 0.25) {
    if (chatLiveSpeechTranscript) {
      document.getElementById('chatInputText').value = chatLiveSpeechTranscript;
      submitChatMessage(true);
    }
    return;
  }

  // Encode to Standard 16-bit PCM WAV Blob
  const wavBlob = encodeWAV(mergedSamples, sampleRate);

  // Send to backend transcription endpoint
  const selectedLang = document.getElementById('voiceLangSelect') ? document.getElementById('voiceLangSelect').value : 'auto';
  const formData = new FormData();
  formData.append('audio', wavBlob, 'chat_voice.wav');
  formData.append('language', selectedLang);

  try {
    const res = await fetch('/api/voice/transcribe', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();

    let finalTranscribedText = (data && data.success && data.text) ? data.text.trim() : '';

    // Fallback to client speech recognition if backend was empty
    if (!finalTranscribedText && chatLiveSpeechTranscript) {
      finalTranscribedText = chatLiveSpeechTranscript.trim();
    }

    if (finalTranscribedText) {
      const input = document.getElementById('chatInputText');
      if (input) input.value = finalTranscribedText;
      // Auto-submit voice recorded message
      submitChatMessage(true);
    } else {
      alert('لم يتم التعرف على الصوت بوضوح، يرجى التحدث بوضوح وإعادة المحاولة.\nCould not detect clear speech in the voice recording. Please speak clearly into your microphone and try again.');
    }

  } catch (err) {
    console.error('Chat voice transcription error:', err);
    if (chatLiveSpeechTranscript) {
      const input = document.getElementById('chatInputText');
      if (input) input.value = chatLiveSpeechTranscript;
      submitChatMessage(true);
    } else {
      alert('Voice transcription error: ' + err.message);
    }
  }
}

function cancelChatVoiceRecording() {
  if (!isChatRecording) return;
  isChatRecording = false;

  clearInterval(chatRecordingTimerInterval);

  if (chatSpeechRecInstance) {
    try { chatSpeechRecInstance.stop(); } catch (e) {}
  }

  if (chatScriptProcessor) chatScriptProcessor.disconnect();
  if (chatMediaStream) {
    chatMediaStream.getTracks().forEach(track => track.stop());
  }

  if (chatAudioContext) {
    try { chatAudioContext.close(); } catch (e) {}
  }

  const banner = document.getElementById('chatRecordingBanner');
  if (banner) banner.style.display = 'none';

  const micBtn = document.getElementById('btnChatMic');
  if (micBtn) {
    micBtn.classList.remove('recording');
    micBtn.title = 'Record Voice Message (تسجيل صوتي)';
  }
}

async function fetchOllamaModels() {
  const select = document.getElementById('chatModelSelect');
  const dot = document.getElementById('ollamaStatusDot');
  if (!select) return;

  try {
    const res = await fetch('/api/ollama/models');
    const data = await res.json();

    if (data.status === 'online' && data.models && data.models.length > 0) {
      select.innerHTML = data.models.map(m => `
        <option value="${escapeHtml(m)}" ${m === data.default_model ? 'selected' : ''}>${escapeHtml(m)}</option>
      `).join('');
      if (dot) {
        dot.classList.remove('offline');
        dot.title = `Ollama Online (${data.models.length} models available)`;
      }
    } else {
      if (dot) {
        dot.classList.add('offline');
        dot.title = 'Ollama Standby / Fallback Enabled';
      }
    }
  } catch (e) {
    if (dot) dot.classList.add('offline');
  }
}

function toggleOllamaChat() {
  const panel = document.getElementById('chatPanel');
  const openIcon = document.getElementById('iconChatOpen');
  const closeIcon = document.getElementById('iconChatClose');
  if (!panel) return;

  const isHidden = panel.style.display === 'none' || !panel.style.display;
  panel.style.display = isHidden ? 'flex' : 'none';

  if (openIcon && closeIcon) {
    openIcon.style.display = isHidden ? 'none' : 'block';
    closeIcon.style.display = isHidden ? 'block' : 'none';
  }

  if (isHidden) {
    const textarea = document.getElementById('chatInputText');
    if (textarea) textarea.focus();
  }
}

function handleChatKeyDown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    submitChatMessage();
  }
}

function sendChatPrompt(promptText) {
  const input = document.getElementById('chatInputText');
  if (input) {
    input.value = promptText;
    submitChatMessage();
  }
}

let chatAttachedCV = { text: '', filename: '' };

async function handleChatFileSelected(event) {
  const fileInput = event.target;
  if (!fileInput || !fileInput.files || fileInput.files.length === 0) return;
  const file = fileInput.files[0];

  const badge = document.getElementById('chatAttachedBadge');
  const nameEl = document.getElementById('chatAttachedFileName');
  const statusEl = document.getElementById('chatAttachedStatus');

  if (nameEl) nameEl.textContent = file.name;
  if (statusEl) statusEl.textContent = '(Extracting text...)';
  if (badge) badge.style.display = 'flex';

  const formData = new FormData();
  formData.append('file', file);

  try {
    const res = await fetch('/api/chat/upload-cv', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();
    if (data.success && data.text) {
      chatAttachedCV = {
        text: data.text,
        filename: data.filename
      };
      if (statusEl) statusEl.textContent = `(${data.word_count} words - Ready to audit)`;
      const textarea = document.getElementById('chatInputText');
      if (textarea && !textarea.value.trim()) {
        textarea.value = 'يرجى فحص السيرة الذاتية وتحديد ما ينقصها وما هو المطلوب للتأهل للوظيفة.';
      }
    } else {
      alert(data.error || 'Failed to extract text from file.');
      removeChatAttachedFile();
    }
  } catch (err) {
    console.error('Chat file upload failed:', err);
    alert('Error uploading file: ' + err.message);
    removeChatAttachedFile();
  }
}

function removeChatAttachedFile() {
  chatAttachedCV = { text: '', filename: '' };
  const badge = document.getElementById('chatAttachedBadge');
  if (badge) badge.style.display = 'none';
  const fileInput = document.getElementById('chatFileInput');
  if (fileInput) fileInput.value = '';
}

async function submitChatMessage(isVoiceNote = false) {
  const input = document.getElementById('chatInputText');
  const body = document.getElementById('chatMessagesBody');
  const select = document.getElementById('chatModelSelect');
  if (!input || !body) return;

  let message = input.value.trim();
  const cvTextToSend = chatAttachedCV.text;
  const attachedFileName = chatAttachedCV.filename;

  if (!message && !cvTextToSend) return;

  if (!message && cvTextToSend) {
    message = 'يرجى فحص السيرة الذاتية وتحديد ما ينقصها وما هو المطلوب للتأهل للوظيفة.';
  }

  input.value = '';

  // Append user bubble with voice note badge or file attachment badge
  let displayUserText = message;
  if (attachedFileName) {
    displayUserText = `[File: ${attachedFileName}]\n${message}`;
  }
  appendChatBubble('user', displayUserText, '', isVoiceNote);
  chatHistory.push({ role: 'user', content: displayUserText });

  // Clear attached CV state after submission
  removeChatAttachedFile();

  // Add temporary loading typing indicator
  const typingId = 'typingIndicator_' + Date.now();
  const typingBubble = document.createElement('div');
  typingBubble.className = 'chat-message assistant-msg';
  typingBubble.id = typingId;
  typingBubble.innerHTML = `
    <div class="msg-bubble" style="color:var(--text-muted); font-style:italic;">
      <span class="status-pulse-dot" style="width:6px; height:6px; display:inline-block; margin-right:4px;"></span>
      AI Recruiter is analyzing...
    </div>
  `;
  body.appendChild(typingBubble);
  body.scrollTop = body.scrollHeight;

  // Gather current screening context
  const jobDesc = document.getElementById('jobDescription') ? document.getElementById('jobDescription').value.trim() : '';
  const context = {
    job_description: jobDesc,
    ranked: currentRankedResults || []
  };

  const model = select ? select.value : 'mistral:latest';

  try {
    const res = await fetch('/api/ollama/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: message,
        cv_text: cvTextToSend,
        history: chatHistory,
        model: model,
        context: context
      })
    });

    const data = await res.json();
    const typingNode = document.getElementById(typingId);
    if (typingNode) typingNode.remove();

    if (data.success && data.reply) {
      appendChatBubble('assistant', data.reply, data.model, false, data.cv_data, data.audio_base64);
      chatHistory.push({ role: 'assistant', content: data.reply });

      // If voice reply returned and auto-play enabled, play it automatically
      const autoPlayToggle = document.getElementById('autoPlayVoiceToggle');
      if (data.audio_base64 && autoPlayToggle && autoPlayToggle.checked) {
        try {
          const snd = new Audio('data:audio/wav;base64,' + data.audio_base64);
          snd.play().catch(e => console.log('Audio autoplay prevented:', e));
        } catch (e) {
          console.log('Audio error:', e);
        }
      }
    } else {
      appendChatBubble('assistant', data.error || 'Failed to generate response. Please verify Ollama is active.');
    }

  } catch (err) {
    const typingNode = document.getElementById(typingId);
    if (typingNode) typingNode.remove();
    appendChatBubble('assistant', 'Network error connecting to AI Chat server: ' + err.message);
  }
}

function appendChatBubble(role, text, modelName = '', isVoiceNote = false, cvData = null, audioBase64 = null) {
  const body = document.getElementById('chatMessagesBody');
  if (!body) return;

  const msgDiv = document.createElement('div');
  msgDiv.className = `chat-message ${role === 'user' ? 'user-msg' : 'assistant-msg'}`;

  const formatted = formatChatText(text);

  if (role === 'assistant') {
    let cvCardHtml = '';
    if (cvData) {
      const isAr = (cvData.language === 'ar');
      const skillsList = cvData.sections && cvData.sections.skills ? cvData.sections.skills : [];
      const skillsArr = Array.isArray(skillsList) ? skillsList : String(skillsList).split(/[,;\n]+/).filter(s => s.trim().length > 0);
      const skillChips = skillsArr.slice(0, 7).map(s => `<span class="chat-cv-chip">${escapeHtml(s.trim())}</span>`).join('');

      cvCardHtml = `
        <div class="chat-cv-card">
          <div class="chat-cv-header">
            <div class="chat-cv-icon-wrap">
              <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
                <line x1="16" y1="13" x2="8" y2="13"></line>
                <line x1="16" y1="17" x2="8" y2="17"></line>
                <polyline points="10 9 9 9 8 9"></polyline>
              </svg>
            </div>
            <div class="chat-cv-meta">
              <h4 class="chat-cv-name">${escapeHtml(cvData.full_name || 'Candidate')}</h4>
              <div class="chat-cv-role">${escapeHtml(cvData.target_role || 'Target Role')} <span class="chat-cv-badge">${escapeHtml(cvData.seniority || 'Senior')}</span></div>
            </div>
          </div>

          <div class="chat-cv-contact-bar">
            <span>${escapeHtml(cvData.email || '')}</span>
            <span>${escapeHtml(cvData.phone || '')}</span>
            <span>${escapeHtml(cvData.location || '')}</span>
          </div>

          <div class="chat-cv-skills-row">
            ${skillChips}
          </div>

          <div class="chat-cv-actions-bar">
            <button type="button" class="btn-chat-cv-action btn-chat-cv-docx">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
              </svg>
              <span>Word (.docx)</span>
            </button>
            <button type="button" class="btn-chat-cv-action btn-chat-cv-screen">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5">
                <polygon points="5 3 19 12 5 21 5 3"></polygon>
              </svg>
              <span>${isAr ? 'فحص في الخطوة 2' : 'Screen in Step 2'}</span>
            </button>
            <button type="button" class="btn-chat-cv-action btn-chat-cv-copy">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
              </svg>
              <span>${isAr ? 'نسخ النص' : 'Copy Text'}</span>
            </button>
          </div>
        </div>
      `;
    }

    msgDiv.innerHTML = `
      <div class="msg-bubble">
        ${formatted}
        ${cvCardHtml}
        <div class="msg-footer">
          <button type="button" class="btn-speak-msg" title="Read Aloud (استماع صوتي)">
            <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
              <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
            </svg>
          </button>
        </div>
      </div>
    `;

    const speakBtn = msgDiv.querySelector('.btn-speak-msg');
    if (speakBtn) {
      speakBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (audioBase64) {
          try {
            const snd = new Audio('data:audio/wav;base64,' + audioBase64);
            snd.play();
            return;
          } catch (e) {}
        }
        speakMessageText(speakBtn, text);
      });
    }

    // Attach event listeners for CV actions
    if (cvData) {
      const docxBtn = msgDiv.querySelector('.btn-chat-cv-docx');
      if (docxBtn) {
        docxBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          exportGeneratedCvDocx(cvData);
        });
      }

      const screenBtn = msgDiv.querySelector('.btn-chat-cv-screen');
      if (screenBtn) {
        screenBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          injectAndScreenGeneratedCv(cvData);
        });
      }

      const copyBtn = msgDiv.querySelector('.btn-chat-cv-copy');
      if (copyBtn) {
        copyBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          copyGeneratedCvText(cvData);
        });
      }
    }
  } else {
    const voiceBadgeHtml = isVoiceNote ? `
      <div class="voice-note-badge">
        <svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2">
          <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
          <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
          <line x1="12" y1="19" x2="12" y2="23"></line>
        </svg>
        <span>Voice Recording</span>
      </div>
    ` : '';
    msgDiv.innerHTML = `<div class="msg-bubble">${voiceBadgeHtml}${formatted}</div>`;
  }

  body.appendChild(msgDiv);
  body.scrollTop = body.scrollHeight;
}

function formatChatText(text) {
  if (!text) return '';
  let str = escapeHtml(text);

  // Headers ###
  str = str.replace(/^### (.*$)/gim, '<h4>$1</h4>');
  str = str.replace(/^## (.*$)/gim, '<h3>$1</h3>');

  // Bold **text**
  str = str.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

  // Bullet items
  str = str.replace(/^\s*[-•]\s+(.*$)/gim, '<li>$1</li>');
  str = str.replace(/(<li>.*<\/li>)/gms, '<ul>$1</ul>');

  // Paragraphs
  str = str.replace(/\n\n+/g, '</p><p>');
  str = `<p>${str}</p>`;
  str = str.replace(/<p><\/p>/g, '');

  return str;
}

function cleanTextForSpeech(str) {
  if (!str) return '';
  return str
    .replace(/^#+\s+/gm, '') // Remove markdown headers
    .replace(/\*\*(.*?)\*\*/g, '$1') // Remove bold
    .replace(/\*(.*?)\*/g, '$1') // Remove italics
    .replace(/[`~_]/g, '') // Remove formatting chars
    .replace(/[-•]\s+/g, '') // Remove bullet points
    .replace(/[\u{1F300}-\u{1F6FF}\u{1F900}-\u{1F9FF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/gu, '') // Remove emojis
    .trim();
}

let currentChatAudio = null;
let currentSpeakingBtn = null;

function fallbackWebSpeech(text, isAr, onEndCallback) {
  if (!window.speechSynthesis) {
    if (onEndCallback) onEndCallback();
    return;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = isAr ? 'ar-SA' : 'en-US';
  utterance.rate = 1.0;
  utterance.onend = () => { if (onEndCallback) onEndCallback(); };
  utterance.onerror = () => { if (onEndCallback) onEndCallback(); };
  window.speechSynthesis.speak(utterance);
}

// Speak Chat Response via TTS
async function speakMessageText(btn, text) {
  if (!text) return;

  const originalSvg = `
    <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
      <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
    </svg>
  `;
  const playingSvg = `
    <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="#2563eb" stroke-width="2">
      <rect x="6" y="4" width="4" height="16"></rect>
      <rect x="14" y="4" width="4" height="16"></rect>
    </svg>
  `;

  // If this button is already playing, stop playback
  if (currentSpeakingBtn === btn && ((currentChatAudio && !currentChatAudio.paused) || (window.speechSynthesis && window.speechSynthesis.speaking))) {
    if (currentChatAudio) {
      currentChatAudio.pause();
      currentChatAudio = null;
    }
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    btn.innerHTML = originalSvg;
    btn.classList.remove('playing');
    currentSpeakingBtn = null;
    return;
  }

  // Stop any other active voice playback
  if (currentChatAudio) {
    currentChatAudio.pause();
    currentChatAudio = null;
  }
  if (window.speechSynthesis) window.speechSynthesis.cancel();
  if (currentSpeakingBtn) {
    currentSpeakingBtn.innerHTML = originalSvg;
    currentSpeakingBtn.classList.remove('playing');
  }

  // Loading animation on button
  btn.innerHTML = `
    <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="12" cy="12" r="10"></circle>
      <polyline points="12 6 12 12 16 14"></polyline>
    </svg>
  `;

  const cleanSpeechText = cleanTextForSpeech(text).slice(0, 500);
  const isAr = /[\u0600-\u06FF]/.test(cleanSpeechText);

  try {
    const res = await fetch('/api/voice/speak', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: cleanSpeechText,
        language: isAr ? 'ar' : 'en'
      })
    });
    const data = await res.json();

    if (data && data.audio_base64) {
      currentSpeakingBtn = btn;
      btn.innerHTML = playingSvg;
      btn.classList.add('playing');

      currentChatAudio = new Audio(data.audio_base64);
      currentChatAudio.onended = () => {
        btn.innerHTML = originalSvg;
        btn.classList.remove('playing');
        currentChatAudio = null;
        currentSpeakingBtn = null;
      };
      currentChatAudio.onerror = () => {
        fallbackWebSpeech(cleanSpeechText, isAr, () => {
          btn.innerHTML = originalSvg;
          btn.classList.remove('playing');
          currentSpeakingBtn = null;
        });
      };
      await currentChatAudio.play().catch(playErr => {
        console.warn('Audio play failed, falling back to Web Speech Synthesis:', playErr);
        fallbackWebSpeech(cleanSpeechText, isAr, () => {
          btn.innerHTML = originalSvg;
          btn.classList.remove('playing');
          currentSpeakingBtn = null;
        });
      });
    } else {
      currentSpeakingBtn = btn;
      btn.innerHTML = playingSvg;
      btn.classList.add('playing');
      fallbackWebSpeech(cleanSpeechText, isAr, () => {
        btn.innerHTML = originalSvg;
        btn.classList.remove('playing');
        currentSpeakingBtn = null;
      });
    }
  } catch (err) {
    console.warn('TTS request failed, using browser speech fallback:', err);
    currentSpeakingBtn = btn;
    btn.innerHTML = playingSvg;
    btn.classList.add('playing');
    fallbackWebSpeech(cleanSpeechText, isAr, () => {
      btn.innerHTML = originalSvg;
      btn.classList.remove('playing');
      currentSpeakingBtn = null;
    });
  }
}

// ============================================================================
// AI Technical Interview Simulator Modal Controller
// ============================================================================
let activeInterviewKitData = null;
let currentInterviewLang = 'ar';

async function openInterviewKit(candidateName, candidateIndex) {
  const modal = document.getElementById('interviewModal');
  const nameEl = document.getElementById('interviewCandidateName');
  const subEl = document.getElementById('interviewCandidateSubtitle');
  const loading = document.getElementById('interviewLoading');
  const content = document.getElementById('interviewContentWrap');

  if (!modal) return;
  modal.style.display = 'flex';
  nameEl.textContent = `Technical Interview Kit: ${candidateName}`;
  subEl.textContent = 'Generating targeted questions based on candidate profile and resume gaps...';
  loading.style.display = 'block';
  content.style.display = 'none';

  const jobDesc = document.getElementById('jobDescription') ? document.getElementById('jobDescription').value.trim() : '';

  // Get candidate resume text if available
  let resumeText = '';
  if (currentRankedResults && currentRankedResults[candidateIndex]) {
    const c = currentRankedResults[candidateIndex];
    resumeText = c.text || c.raw_text || '';
  }

  try {
    const res = await fetch('/api/interview/generate-kit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        candidate_name: candidateName,
        job_description: jobDesc,
        resume_text: resumeText,
        language: currentInterviewLang
      })
    });

    const data = await res.json();
    loading.style.display = 'none';

    if (data.success && data.kit) {
      activeInterviewKitData = data.kit;
      content.style.display = 'block';
      renderInterviewKitContent();
    } else {
      alert(data.error || 'Failed to generate interview kit.');
      closeInterviewModal();
    }
  } catch (err) {
    loading.style.display = 'none';
    console.error('Interview kit error:', err);
    alert('Error generating interview kit: ' + err.message);
    closeInterviewModal();
  }
}

function closeInterviewModal(e) {
  if (e && e.target && e.target !== document.getElementById('interviewModal') && !e.target.closest('.btn-close-modal')) {
    return;
  }
  const modal = document.getElementById('interviewModal');
  if (modal) modal.style.display = 'none';
  if (currentChatAudio) {
    currentChatAudio.pause();
    currentChatAudio = null;
  }
  if (window.speechSynthesis) window.speechSynthesis.cancel();
}

function switchInterviewLang(lang) {
  currentInterviewLang = lang;
  const btnAr = document.getElementById('btnInterviewLangAr');
  const btnEn = document.getElementById('btnInterviewLangEn');

  if (btnAr && btnEn) {
    if (lang === 'ar') {
      btnAr.classList.add('active');
      btnEn.classList.remove('active');
    } else {
      btnEn.classList.add('active');
      btnAr.classList.remove('active');
    }
  }

  renderInterviewKitContent();
}

function renderInterviewKitContent() {
  if (!activeInterviewKitData) return;

  const summaryEl = document.getElementById('interviewSummaryCard');
  const listEl = document.getElementById('interviewQuestionsList');
  const isAr = currentInterviewLang === 'ar';

  if (summaryEl) {
    summaryEl.textContent = isAr ? activeInterviewKitData.summary_ar : activeInterviewKitData.summary_en;
  }

  if (listEl) {
    listEl.innerHTML = (activeInterviewKitData.questions || []).map(q => {
      const qText = isAr ? q.question_ar : q.question_en;
      const catText = isAr ? q.category_ar : q.category_en;
      const modelAnswer = isAr ? q.model_answer_ar : q.model_answer_en;
      const rubric = isAr ? q.rubric_ar : q.rubric_en;

      return `
        <div class="interview-q-card">
          <div class="q-card-header">
            <div class="q-badge-group">
              <span class="q-cat-badge">${escapeHtml(catText)}</span>
              <span class="q-target-badge">${escapeHtml(q.target_competency || 'Core')}</span>
            </div>
            <button type="button" class="btn-listen-q" onclick="speakInterviewQuestion(this, ${q.id})">
              <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
                <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
              </svg>
              <span>${isAr ? 'استماع' : 'Listen'}</span>
            </button>
          </div>

          <div class="q-text">${escapeHtml(qText)}</div>

          <button type="button" class="q-accordion-btn" onclick="toggleModelAnswer('ans_${q.id}')">
            <span>${isAr ? 'عرض الإجابة النموذجية ومعايير التقييم' : 'Show Model Answer & Grading Rubric'}</span>
          </button>

          <div id="ans_${q.id}" class="q-model-answer" style="display: none;">
            <strong>${isAr ? 'الإجابة المتوقعة:' : 'Expected Answer:'}</strong>
            <p style="margin: 4px 0 8px;">${escapeHtml(modelAnswer)}</p>
            <div class="q-rubric-box">
              <strong>${isAr ? 'معيار التقييم:' : 'Grading Rubric:'}</strong>
              <p style="margin: 4px 0 0;">${escapeHtml(rubric)}</p>
            </div>
          </div>
        </div>
      `;
    }).join('');
  }
}

function toggleModelAnswer(id) {
  const el = document.getElementById(id);
  if (el) {
    el.style.display = (el.style.display === 'none' || !el.style.display) ? 'block' : 'none';
  }
}

async function speakInterviewQuestion(btn, questionId) {
  if (!activeInterviewKitData) return;
  const q = activeInterviewKitData.questions.find(item => item.id === questionId);
  if (!q) return;

  const isAr = currentInterviewLang === 'ar';
  const text = isAr ? q.question_ar : q.question_en;
  speakMessageText(btn, text);
}

// ============================================================================
// Step 4: AI Resume Builder from Scratch Controller
// ============================================================================
let currentGeneratedCvData = null;

const BUILDER_MAJOR_DEFAULTS = {
  tech: {
    role_en: 'Data Engineer',
    role_ar: 'مهندس بيانات (Data Engineer)',
    skills: 'Python, SQL, PySpark, Apache Airflow, Kafka, PostgreSQL, AWS, Docker, Git',
    edu_en: 'B.Sc. in Computer Science & Information Systems - State University',
    edu_ar: 'بكالوريوس في علوم الحاسب والمعلومات - جامعة القاهرة'
  },
  engineering: {
    role_en: 'Civil & Structural Engineer',
    role_ar: 'مهندس مدني وإنشائي',
    skills: 'AutoCAD, Revit, BIM, SAP2000, ETABS, Structural Analysis, Site Supervision, Project Management, OSHA',
    edu_en: 'B.Sc. in Civil Engineering - State University',
    edu_ar: 'بكالوريوس في الهندسة المدنية - جامعة القاهرة'
  },
  healthcare: {
    role_en: 'Registered Nurse',
    role_ar: 'أخصائي تمريض ورعاية سريرية',
    skills: 'Patient Care, EHR / EMR, Triage, Clinical Assessment, BLS, ACLS, Infection Control, Pharmacology',
    edu_en: 'B.Sc. in Nursing & Clinical Sciences - State University',
    edu_ar: 'بكالوريوس في التمريض والعلوم الطبية - جامعة القاهرة'
  },
  finance: {
    role_en: 'Financial Analyst & Senior Accountant',
    role_ar: 'محلل مالي ومحاسب أول',
    skills: 'Financial Modeling, IFRS, GAAP, Excel, Budgeting, Forecasting, Valuation, SAP ERP, Auditing',
    edu_en: 'B.Sc. in Finance & Accounting - State University',
    edu_ar: 'بكالوريوس في التجارة والمحاسبة والمالية - جامعة القاهرة'
  },
  marketing: {
    role_en: 'Digital Marketing Specialist',
    role_ar: 'أخصائي تسويق رقمي ونمو',
    skills: 'SEO, SEM, Google Ads, PPC, GA4, Google Analytics, Content Strategy, CRM, HubSpot, Brand Management',
    edu_en: 'B.A. in Marketing & Business Administration - State University',
    edu_ar: 'بكالوريوس في إدارة الأعمال والتسويق - جامعة القاهرة'
  },
  law: {
    role_en: 'Legal Counsel & Compliance Specialist',
    role_ar: 'مستشار قانوني وأخصائي امتثال',
    skills: 'Contract Drafting, Legal Research, Regulatory Compliance, Due Diligence, Corporate Law, Negotiation',
    edu_en: 'LL.B. Bachelor of Laws - State University',
    edu_ar: 'ليسانس في الحقوق والقانون - جامعة القاهرة'
  },
  education: {
    role_en: 'Curriculum & Teaching Specialist',
    role_ar: 'معلم وأخصائي تطوير مناهج',
    skills: 'Curriculum Development, Lesson Planning, Classroom Management, Student Assessment, EdTech',
    edu_en: 'B.Ed. in Education & Curriculum Studies - State University',
    edu_ar: 'بكالوريوس في التربية والمناهج - جامعة القاهرة'
  },
  design: {
    role_en: 'UI/UX & Graphic Designer',
    role_ar: 'مصمم واجهات وتجربة مستخدم (UI/UX)',
    skills: 'Figma, Adobe Creative Suite, UI/UX, Wireframing, Prototyping, User Research, Brand Identity',
    edu_en: 'B.F.A. in Graphic & Interactive Design - State University',
    edu_ar: 'بكالوريوس في الفنون الجميلة والتصميم - جامعة القاهرة'
  }
};

let builderTemplatesData = [];

const MAJOR_LABELS = {
  tech: { en: 'Computer Science & IT', ar: 'علوم الحاسب وتقنية المعلومات' },
  engineering: { en: 'Engineering & Architecture', ar: 'الهندسة والعمارة' },
  healthcare: { en: 'Healthcare & Nursing', ar: 'الطب والتمريض والرعاية الصحية' },
  finance: { en: 'Finance & Accounting', ar: 'المالية والمحاسبة' },
  marketing: { en: 'Digital Marketing & Sales', ar: 'التسويق الرقمي والمبيعات' },
  law: { en: 'Law & Regulatory Compliance', ar: 'القانون والامتثال' },
  education: { en: 'Education & Teaching', ar: 'التعليم والتدريب' },
  design: { en: 'Graphic & UI/UX Design', ar: 'التصميم الجرافيكي وUI/UX' }
};

async function initBuilderTemplates() {
  try {
    const res = await fetch('/api/cv/templates');
    if (res.ok) {
      const data = await res.json();
      if (data && Array.isArray(data.templates)) {
        builderTemplatesData = data.templates;
        populateBuilderTemplateSelect();
      }
    }
  } catch (e) {
    console.warn('Could not fetch ATS role templates:', e);
  }
}

function populateBuilderTemplateSelect(filterMajor = 'auto') {
  const sel = document.getElementById('builderTemplateSelect');
  if (!sel || !builderTemplatesData.length) return;
  const isAr = getUiLang() === 'ar';
  const prevVal = sel.value;

  sel.innerHTML = `<option value="">${isAr ? '-- اختر قالب وظيفة ATS (45 تخصصاً) --' : '-- Select an ATS Role Template (45 Roles) --'}</option>`;

  const majorsOrder = ['tech', 'engineering', 'healthcare', 'finance', 'marketing', 'law', 'education', 'design'];
  majorsOrder.forEach(maj => {
    if (filterMajor !== 'auto' && filterMajor !== maj) return;
    const items = builderTemplatesData.filter(t => t.major === maj);
    if (!items.length) return;
    const grp = document.createElement('optgroup');
    grp.label = isAr ? MAJOR_LABELS[maj].ar : MAJOR_LABELS[maj].en;
    items.forEach(t => {
      const opt = document.createElement('option');
      opt.value = t.id;
      opt.textContent = isAr ? `${t.role_ar} (${t.role_en})` : `${t.role_en} — ${t.role_ar}`;
      grp.appendChild(opt);
    });
    sel.appendChild(grp);
  });

  if (prevVal && Array.from(sel.options).some(o => o.value === prevVal)) {
    sel.value = prevVal;
  }
}

function onBuilderTemplateChange() {
  const sel = document.getElementById('builderTemplateSelect');
  if (!sel || !sel.value) return;
  const tpl = builderTemplatesData.find(t => t.id === sel.value);
  if (!tpl) return;

  const langSelect = document.getElementById('builderLangSelect');
  const isAr = (langSelect && langSelect.value === 'ar') || getUiLang() === 'ar';

  const majorSelect = document.getElementById('builderMajor');
  const roleInput = document.getElementById('builderTargetRole');
  const skillsInput = document.getElementById('builderSkills');
  const eduInput = document.getElementById('builderEducation');

  if (majorSelect) majorSelect.value = tpl.major;
  if (roleInput) roleInput.value = isAr ? tpl.role_ar : tpl.role_en;
  if (skillsInput) skillsInput.value = tpl.skills;
  if (eduInput) eduInput.value = isAr ? tpl.edu_ar : tpl.edu_en;
}

function addBuilderExpertiseRow(title = '', company = '', period = '', bullets = '') {
  const list = document.getElementById('builderExpertiseList');
  if (!list) return;
  const isAr = getUiLang() === 'ar';
  const idx = list.children.length + 1;

  const card = document.createElement('div');
  card.className = 'builder-exp-card';
  card.innerHTML = `
    <div class="builder-exp-card-top">
      <span class="builder-exp-card-badge">${isAr ? `خبرة مهنية #${idx}` : `Expertise #${idx}`}</span>
      <button type="button" class="btn-remove-exp" onclick="removeBuilderExpertiseRow(this)">${isAr ? 'حذف' : 'Remove'}</button>
    </div>
    <div class="builder-exp-grid">
      <input type="text" class="builder-input exp-title-input" placeholder="${isAr ? 'المسمى الوظيفي (مثال: محاسب أول)' : 'Job Title (e.g. Senior Accountant)'}" value="${escapeHtml(title)}">
      <input type="text" class="builder-input exp-company-input" placeholder="${isAr ? 'الشركة / المؤسسة' : 'Company / Organization'}" value="${escapeHtml(company)}">
      <input type="text" class="builder-input exp-period-input" placeholder="${isAr ? 'الفترة (2022 - الآن)' : 'Period (2022 - Present)'}" value="${escapeHtml(period)}">
    </div>
    <textarea class="builder-textarea exp-bullets-input" rows="2" placeholder="${isAr ? 'اكتب كل مسؤولية أو إنجاز في سطر منفصل...' : 'Enter key responsibilities & achievements (one per line)...'}">${escapeHtml(bullets)}</textarea>
  `;
  list.appendChild(card);
}

function removeBuilderExpertiseRow(btn) {
  const card = btn.closest('.builder-exp-card');
  if (card) card.remove();
}

function collectBuilderExpertise() {
  const list = document.getElementById('builderExpertiseList');
  if (!list) return [];
  const items = [];
  list.querySelectorAll('.builder-exp-card').forEach(card => {
    const title = (card.querySelector('.exp-title-input')?.value || '').trim();
    const company = (card.querySelector('.exp-company-input')?.value || '').trim();
    const period = (card.querySelector('.exp-period-input')?.value || '').trim();
    const bulletsRaw = (card.querySelector('.exp-bullets-input')?.value || '').trim();
    const bullets = bulletsRaw ? bulletsRaw.split(/\n+/).map(s => s.replace(/^[•\-*]\s*/, '').trim()).filter(Boolean) : [];
    if (title || company || bullets.length > 0) {
      items.push({ title, company, period, bullets });
    }
  });
  return items;
}

function onBuilderMajorChange() {
  const majorSelect = document.getElementById('builderMajor');
  if (!majorSelect) return;
  const major = majorSelect.value || 'auto';
  populateBuilderTemplateSelect(major);
  if (major === 'auto') return;
  const preset = BUILDER_MAJOR_DEFAULTS[major] || BUILDER_MAJOR_DEFAULTS.tech;
  const langSelect = document.getElementById('builderLangSelect');
  const isAr = (langSelect && langSelect.value === 'ar') || getUiLang() === 'ar';

  const roleInput = document.getElementById('builderTargetRole');
  const skillsInput = document.getElementById('builderSkills');
  const eduInput = document.getElementById('builderEducation');

  if (roleInput) roleInput.value = isAr ? preset.role_ar : preset.role_en;
  if (skillsInput) skillsInput.value = preset.skills;
  if (eduInput) eduInput.value = isAr ? preset.edu_ar : preset.edu_en;
}

function autofillBuilderFromJob() {
  const jobDesc = document.getElementById('jobDescription') ? document.getElementById('jobDescription').value.trim() : '';
  if (!jobDesc) {
    alert('يرجى كتابة أو اختيار وصف وظيفي في الخطوة 1 أولاً لاستيراد مهاراته.');
    return;
  }

  const roleInput = document.getElementById('builderTargetRole');
  const skillsInput = document.getElementById('builderSkills');

  const jLower = jobDesc.toLowerCase();
  const eduInput = document.getElementById('builderEducation');
  const majorSelect = document.getElementById('builderMajor');
  if (jLower.includes('data engineer')) {
    if (majorSelect) majorSelect.value = 'tech';
    if (roleInput) roleInput.value = 'Data Engineer';
    if (eduInput) eduInput.value = 'B.Sc. in Computer Science & Information Systems';
  } else if (jLower.includes('machine learning') || jLower.includes('data scientist')) {
    if (majorSelect) majorSelect.value = 'tech';
    if (roleInput) roleInput.value = 'Machine Learning Engineer';
    if (eduInput) eduInput.value = 'B.Sc. in Computer Science / Data Science';
  } else if (jLower.includes('frontend') || jLower.includes('react')) {
    if (majorSelect) majorSelect.value = 'tech';
    if (roleInput) roleInput.value = 'Frontend React Developer';
    if (eduInput) eduInput.value = 'B.Sc. in Computer Science / Software Engineering';
  } else if (jLower.includes('devops') || jLower.includes('cloud')) {
    if (majorSelect) majorSelect.value = 'tech';
    if (roleInput) roleInput.value = 'Cloud & DevOps Engineer';
    if (eduInput) eduInput.value = 'B.Sc. in Computer Engineering';
  } else if (jLower.includes('financial') || jLower.includes('accountant') || jLower.includes('ifrs')) {
    if (majorSelect) majorSelect.value = 'finance';
    if (roleInput) roleInput.value = 'Financial Analyst & Senior Accountant';
    if (eduInput) eduInput.value = 'B.Sc. in Finance & Accounting';
  } else if (jLower.includes('civil') || jLower.includes('structural') || jLower.includes('autocad')) {
    if (majorSelect) majorSelect.value = 'engineering';
    if (roleInput) roleInput.value = 'Civil & Structural Engineer';
    if (eduInput) eduInput.value = 'B.Sc. in Civil Engineering';
  } else if (jLower.includes('nurse') || jLower.includes('patient care') || jLower.includes('clinical')) {
    if (majorSelect) majorSelect.value = 'healthcare';
    if (roleInput) roleInput.value = 'Registered Nurse';
    if (eduInput) eduInput.value = 'B.Sc. in Nursing & Clinical Sciences';
  } else if (jLower.includes('marketing') || jLower.includes('seo') || jLower.includes('ga4')) {
    if (majorSelect) majorSelect.value = 'marketing';
    if (roleInput) roleInput.value = 'Digital Marketing Specialist';
    if (eduInput) eduInput.value = 'B.A. in Marketing & Business Administration';
  }

  // Extract common competencies across all majors
  const techTerms = [
    'Python', 'SQL', 'PostgreSQL', 'PySpark', 'Spark', 'Apache Spark', 'Kafka', 'Apache Kafka',
    'Airflow', 'Apache Airflow', 'AWS', 'GCP', 'Azure', 'Docker', 'Kubernetes', 'Snowflake',
    'BigQuery', 'dbt', 'Databricks', 'Git', 'Linux', 'ETL', 'React', 'TypeScript', 'Next.js',
    'Node.js', 'scikit-learn', 'TensorFlow', 'pandas', 'NumPy', 'Flask', 'FastAPI',
    'IFRS', 'GAAP', 'Excel', 'Financial Modeling', 'Valuation', 'Budgeting', 'Forecasting', 'SAP', 'Oracle', 'CFA', 'CPA',
    'AutoCAD', 'Revit', 'BIM', 'SAP2000', 'ETABS', 'Structural Analysis', 'Site Supervision', 'Project Management', 'OSHA', 'Six Sigma',
    'Patient Care', 'EHR', 'EMR', 'Triage', 'Clinical Assessment', 'BLS', 'ACLS', 'Infection Control', 'Pharmacology',
    'SEO', 'SEM', 'Google Ads', 'PPC', 'GA4', 'Google Analytics', 'Content Strategy', 'CRM', 'HubSpot', 'Salesforce', 'Brand Management',
    'Contract Drafting', 'Legal Research', 'Compliance', 'Curriculum Development', 'Figma', 'UI/UX'
  ];

  const matched = [];
  techTerms.forEach(t => {
    const regex = new RegExp('\\b' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i');
    if (regex.test(jobDesc) && !matched.includes(t)) {
      matched.push(t);
    }
  });

  if (matched.length > 0 && skillsInput) {
    skillsInput.value = matched.join(', ');
  }

  alert(`تم استيراد مهارات الوظيفة المستهدفة بنجاح (${matched.length} مهارة مطابقة)!`);
}

async function handleGenerateCvSubmit() {
  const btn = document.getElementById('btnGenerateCvMain');
  const fullName = document.getElementById('builderFullName').value.trim();
  const targetRole = document.getElementById('builderTargetRole').value.trim();
  const email = document.getElementById('builderEmail').value.trim();
  const phone = document.getElementById('builderPhone').value.trim();
  const seniority = document.getElementById('builderSeniority').value;
  const location = document.getElementById('builderLocation').value.trim();
  const skills = document.getElementById('builderSkills').value.trim();
  const education = document.getElementById('builderEducation').value.trim();
  const rawNotes = document.getElementById('builderRawNotes').value.trim();
  const lang = document.getElementById('builderLangSelect').value;
  const major = document.getElementById('builderMajor') ? document.getElementById('builderMajor').value : 'auto';
  const targetJob = document.getElementById('jobDescription') ? document.getElementById('jobDescription').value.trim() : '';
  const customExperiences = collectBuilderExpertise();

  if (!fullName) {
    alert('يرجى إدخال الاسم الكامل.');
    return;
  }

  const originalBtnHtml = btn.innerHTML;
  btn.innerHTML = `
    <span class="status-pulse-dot" style="width:8px; height:8px; display:inline-block; margin-right:6px;"></span>
    <span>جاري صياغة السيرة الذاتية وتطبيق معايير الـ ATS...</span>
  `;
  btn.disabled = true;

  try {
    const res = await fetch('/api/cv/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        full_name: fullName,
        major: major,
        target_role: targetRole,
        email: email,
        phone: phone,
        seniority: seniority,
        location: location,
        skills: skills,
        education: education,
        raw_notes: rawNotes,
        experiences: customExperiences,
        target_job: targetJob,
        include_job_skills: false,
        language: lang
      })
    });

    const data = await res.json();
    btn.innerHTML = originalBtnHtml;
    btn.disabled = false;

    if (data.success) {
      currentGeneratedCvData = data;
      document.getElementById('builderEmptyPreview').style.display = 'none';
      document.getElementById('builderActivePreview').style.display = 'block';
      renderCvPaperPreview(data.preview_sections, data.language);

      // Scroll smoothly to preview
      document.getElementById('builderPreviewPanel').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } else {
      alert(data.error || 'Failed to generate CV.');
    }
  } catch (err) {
    btn.innerHTML = originalBtnHtml;
    btn.disabled = false;
    alert('Error generating CV: ' + err.message);
  }
}

function renderCvPaperPreview(sec, lang) {
  const container = document.getElementById('cvPaperPreview');
  if (!container || !sec) return;
  const isAr = (lang || '').startsWith('ar');

  const skillsHtml = (sec.skills || []).map(s => `<span class="cv-paper-skill-chip">${escapeHtml(s)}</span>`).join('');

  const expHtml = (sec.experiences || []).map(exp => `
    <div class="cv-paper-exp-item">
      <div class="cv-paper-exp-header">
        <span>${escapeHtml(exp.title)} — ${escapeHtml(exp.company)}</span>
        <span class="cv-paper-exp-period">${escapeHtml(exp.period)}</span>
      </div>
      <ul class="cv-paper-bullets">
        ${(exp.bullets || []).map(b => `<li>${escapeHtml(b)}</li>`).join('')}
      </ul>
    </div>
  `).join('');

  const prjHtml = (sec.projects || []).map(p => `
    <div class="cv-paper-exp-item">
      <div class="cv-paper-exp-header">
        <span>${escapeHtml(p.name)}</span>
        <span class="cv-paper-exp-period" style="color:#2563eb;">[${escapeHtml(p.stack)}]</span>
      </div>
      <p style="margin: 2px 0 0 16px; font-size: 0.82rem; color: #334155;">${escapeHtml(p.description)}</p>
    </div>
  `).join('');

  container.innerHTML = `
    <h3 class="cv-paper-name">${escapeHtml(sec.full_name)}</h3>
    <div class="cv-paper-contact">${escapeHtml(sec.contact_line)}<br>${escapeHtml(sec.links_line)}</div>

    <div class="cv-paper-section-title">${isAr ? 'الملخص المهني' : 'Professional Summary'}</div>
    <div class="cv-paper-summary">${escapeHtml(sec.summary)}</div>

    <div class="cv-paper-section-title">${isAr ? 'المهارات والكفاءات الأساسية' : 'Core Skills &amp; Competencies'}</div>
    <div class="cv-paper-skills-wrap">${skillsHtml}</div>

    <div class="cv-paper-section-title">${isAr ? 'الخبرات المهنية' : 'Professional Work Experience'}</div>
    <div>${expHtml}</div>

    <div class="cv-paper-section-title">${isAr ? 'المشاريع والإنجازات العملية' : 'Key Projects &amp; Achievements'}</div>
    <div>${prjHtml}</div>

    <div class="cv-paper-section-title">${isAr ? 'التعليم والمؤهلات' : 'Education & Credentials'}</div>
    <div style="font-size: 0.84rem; color: #334155; margin-left: 16px;">• ${escapeHtml(sec.education)}</div>
  `;
}

function injectAndScreenGeneratedCv(targetCvData = null) {
  const cvObj = targetCvData || currentGeneratedCvData;
  if (!cvObj || !cvObj.raw_text) {
    alert('يرجى إنشاء السيرة الذاتية أولاً.');
    return;
  }

  // Switch to Text Candidates tab in Step 2
  switchCandidateTab('text');

  // Add a new candidate row with generated CV text
  const candName = cvObj.full_name || 'Generated Candidate';
  addCandidateRow(candName, cvObj.raw_text);

  // If chat panel is open, close it so user can view the leaderboard immediately
  const chatPanel = document.getElementById('chatPanel');
  if (chatPanel && chatPanel.style.display !== 'none') {
    toggleOllamaChat();
  }

  // Trigger automated screening directly
  runScreening();

  // Scroll up to results section
  setTimeout(() => {
    const resultsSec = document.getElementById('resultsSection');
    if (resultsSec) {
      resultsSec.scrollIntoView({ behavior: 'smooth' });
    }
  }, 300);
}

async function exportGeneratedCvDocx(targetCvData = null) {
  const cvObj = targetCvData || currentGeneratedCvData;
  if (!cvObj) {
    alert('يرجى إنشاء السيرة الذاتية أولاً.');
    return;
  }

  try {
    const res = await fetch('/api/cv/export-docx', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(cvObj)
    });

    if (!res.ok) throw new Error('Export request failed');
    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    const cleanName = (cvObj.full_name || 'Candidate').replace(/[^\w\-]/g, '_');
    a.download = `${cleanName}_Resume.docx`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    a.remove();
  } catch (err) {
    alert('Failed to export Word document: ' + err.message);
  }
}

function copyGeneratedCvText(targetCvData = null) {
  const cvObj = targetCvData || currentGeneratedCvData;
  if (!cvObj || !cvObj.raw_text) {
    alert('يرجى إنشاء السيرة الذاتية أولاً.');
    return;
  }

  navigator.clipboard.writeText(cvObj.raw_text).then(() => {
    alert('تم نسخ السيرة الذاتية بنجاح إلى الحافظة! (CV text copied to clipboard)');
  }).catch(() => {
    const ta = document.createElement('textarea');
    ta.value = cvObj.raw_text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    alert('تم نسخ السيرة الذاتية بنجاح! (Copied)');
  });
}

function triggerChatVoiceCvCreation() {
  const input = document.getElementById('chatInputText');
  const msg = currentUiLang === 'ar'
    ? '**جاهز لتسجيل متطلبات سيرتك الذاتية صوتياً.**\n\nاضغط على أيقونة الميكروفون بالأسفل وتحدث عن:\n• اسمك والمسمى الوظيفي المستهدف.\n• المهارات التقنية وأدوات العمل.\n• سنوات الخبرة والتعليم والمشاريع.\n\nعند إنهاء التسجيل، سيتم إنشاء سيرة ذاتية متوافقة مع ATS مع إمكانية التصدير بصيغة Word.'
    : '**Ready to record your resume requirements.**\n\nSpeak using the microphone below and cover:\n• Your name and target role.\n• Core technical skills and tools.\n• Experience, education, and key projects.\n\nOnce finished, an ATS-formatted resume will be generated for immediate screening or Word export.';
  appendChatBubble('assistant', msg);

  if (input) {
    input.placeholder = currentUiLang === 'ar'
      ? 'تحدث بالمايك أو اكتب متطلبات السيرة الذاتية...'
      : 'Speak or type your resume requirements...';
    input.focus();
  }

  // Trigger voice recording automatically after brief moment
  setTimeout(() => {
    startChatVoiceRecording();
  }, 450);
}

function scrollToCvBuilder() {
  const section = document.getElementById('cvBuilderSection');
  if (section) {
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
    section.classList.add('builder-highlight-pulse');
    setTimeout(() => {
      section.classList.remove('builder-highlight-pulse');
    }, 2800);
  }
}

