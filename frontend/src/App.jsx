import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  CloudUpload,
  CheckCircle2,
  AlertTriangle,
  TrendingUp,
  Download,
  Sparkles,
  Target,
  FileText,
  Code2,
  Loader2
} from 'lucide-react';
import './App.css';
import { analyzeResumeAPI } from './utils/api'; // The Bridge to FastAPI

function App() {
  const [activeTab, setActiveTab] = useState('executive');
  
  // State for Inputs
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [dragActive, setDragActive] = useState(false);
  
  // State for API Management
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [assessmentData, setAssessmentData] = useState(null);

  const tabs = [
    { id: 'executive', label: 'Executive Assessment' },
    { id: 'skills', label: 'Skill Intelligence' },
    { id: 'interview', label: 'Interview Copilot' },
    { id: 'roadmap', label: 'Growth Roadmap' },
    { id: 'export', label: 'Export Report' }
  ];

  // Helper to safely get lengths (Defensive Programming)
  const getArrayLength = (arr) => Array.isArray(arr) ? arr.length : 0;

  // Dynamic KPIs based on real deterministic data
  const kpis = assessmentData ? [
    {
      title: 'System Match',
      value: `${assessmentData.match_score || 0}%`,
      subtitle: 'Deterministic calculation',
      borderColor: 'border-t-blue-500'
    },
    {
      title: 'AI Verdict',
      value: assessmentData.verdict?.final_verdict || 'Pending',
      subtitle: 'Recruiter simulation',
      borderColor: 'border-t-emerald-500'
    },
    {
      title: 'Skill Gaps',
      value: getArrayLength(assessmentData.analysis?.missing_skills),
      subtitle: 'Required technologies',
      borderColor: 'border-t-rose-500'
    },
    {
      title: 'Red Flags',
      value: getArrayLength(assessmentData.verdict?.red_flags),
      subtitle: 'Structural issues',
      borderColor: 'border-t-slate-500'
    }
  ] : [];

  // --- Drag and Drop Handlers ---
  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setResumeFile(e.dataTransfer.files[0]);
    }
  };

  // --- The Core API Execution Function ---
  const handleExecute = async () => {
    if (!resumeFile || !jobDescription.trim()) {
      setErrorMsg("Please upload a resume PDF and enter a Job Description.");
      return;
    }

    setIsLoading(true);
    setErrorMsg(null);
    setAssessmentData(null); 

    try {
      const data = await analyzeResumeAPI(resumeFile, jobDescription);
      
      if(data && data.status === 'success') {
          setAssessmentData(data);
      } else {
          setErrorMsg("Failed to generate intelligence report.");
      }
    } catch (error) {
      setErrorMsg("Error communicating with backend: " + error.message);
    } finally {
      setIsLoading(false);
    }
  };

  // NATIVE BROWSER PDF GENERATOR WITH FIXED FILENAME FIX
  const handlePrintPDF = () => {
    const originalTitle = document.title;
    document.title = "AI Internship Copilot - Final Report";
    window.print();
    // Restore original title after print dialog closes/opens
    setTimeout(() => {
      document.title = originalTitle;
    }, 2000);
  };

  return (
    <div className="app-container">
      {/* SECTION 1: LANDING */}
      <section className="landing-section">
        <nav className="top-nav">
          <div className="nav-brand">AI Internship Copilot</div>
          <div className="status-badge">
            <span className="status-dot"></span>
            System Online
          </div>
        </nav>

        <div className="hero-section">
          <motion.h1
            className="hero-title"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            Land more tech interviews with
            <br />
            <span className="gradient-text">Career Intelligence</span>
          </motion.h1>

          <motion.p
            className="hero-subtitle"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
          >
            Upload your resume and target job description to instantly generate a
            deterministic ATS health score, skill gap analysis, and interview roadmap.
          </motion.p>

          <motion.div
            className="input-grid"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            {/* Document Ingestion Card */}
            <div className="glass-card">
              <h3 className="card-title">
                <span className="card-number">1.</span> Document Ingestion
              </h3>
              <p className="card-subtitle">
                Upload your latest engineering resume (PDF only).
              </p>

              <div
                className={`file-dropzone ${
                  dragActive ? 'dropzone-active' : ''
                } ${resumeFile ? 'dropzone-success' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <CloudUpload className="dropzone-icon" />
                {resumeFile ? (
                  <div className="dropzone-success-text">
                    <CheckCircle2 className="inline w-5 h-5 text-emerald-600" />
                    <span className="ml-2 font-medium text-emerald-700">
                      {resumeFile.name}
                    </span>
                  </div>
                ) : (
                  <>
                    <p className="dropzone-text">Drop your resume here</p>
                    <p className="dropzone-subtext">or click to browse</p>
                    <p className="dropzone-limit">PDF only</p>
                  </>
                )}
                <input
                  type="file"
                  className="dropzone-input"
                  accept=".pdf"
                  onChange={(e) =>
                    e.target.files[0] && setResumeFile(e.target.files[0])
                  }
                />
              </div>
            </div>

            {/* Target Role Definition Card */}
            <div className="glass-card">
              <h3 className="card-title">
                <span className="card-number">2.</span> Target Role Definition
              </h3>
              <p className="card-subtitle">
                Paste the exact Job Description you are applying for.
              </p>

              <textarea
                className="job-description-textarea"
                placeholder="Paste JD here..."
                rows={12}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
              />
            </div>
          </motion.div>

          {/* Error Message Display */}
          {errorMsg && (
              <div className="mt-4 p-4 bg-red-50 text-red-700 rounded-xl border border-red-200">
                  <AlertTriangle className="inline w-5 h-5 mr-2"/>
                  {errorMsg}
              </div>
          )}

          {/* Main CTA Button */}
          <motion.button
            className="cta-button"
            onClick={handleExecute}
            disabled={isLoading}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            {isLoading ? (
                <><Loader2 className="w-5 h-5 animate-spin" /> Processing AI Intelligence...</>
            ) : (
                <><Sparkles className="w-5 h-5" /> Execute Intelligence Workflow</>
            )}
          </motion.button>
        </div>
      </section>

      <div className="section-divider"></div>

      {/* SECTION 2: EXECUTIVE DASHBOARD */}
      {assessmentData && (
        <section className="dashboard-section">
          <motion.h2
            className="dashboard-title"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
          >
            Intelligence Dashboard
          </motion.h2>

          {/* KPI Cards Grid */}
          <motion.div
            className="kpi-grid"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
          >
            {kpis.map((kpi, index) => (
              <motion.div
                key={kpi.title}
                className={`kpi-card ${kpi.borderColor}`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: 0.1 + index * 0.05 }}
                whileHover={{ y: -4, boxShadow: '0 12px 32px -4px rgba(0,0,0,0.1)' }}
              >
                <p className="kpi-title">{kpi.title}</p>
                <p className="kpi-value">{kpi.value}</p>
                <p className="kpi-subtitle">{kpi.subtitle}</p>
              </motion.div>
            ))}
          </motion.div>

          {/* Segmented Tabs */}
          <motion.div
            className="tabs-container"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.6, delay: 0.3 }}
          >
            <div className="tabs-list">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`tab-button ${
                    activeTab === tab.id ? 'tab-active' : ''
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </motion.div>

          {/* Tab Content */}
          <motion.div
            className="tab-content-wrapper"
            key={activeTab}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            {/* Executive Assessment Tab */}
            {activeTab === 'executive' && (
              <div className="assessment-grid">
                
                {/* RECRUITER IMPRESSION CARD (WITH PREMIUM BLUE ICON) */}
                <div className="glass-card">
                   <div className="flex items-center mb-6">
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      backgroundColor: '#EFF6FF',
                      border: '1px solid #DBEAFE',
                      borderRadius: '10px',
                      padding: '8px',
                      marginRight: '14px'
                    }}>
                      <CheckCircle2 style={{ width: '22px', height: '22px', color: '#2563EB' }} />
                    </div>
                    <h3 className="text-xl font-semibold text-slate-900" style={{ margin: 0 }}>
                      Recruiter Impression
                    </h3>
                  </div>
                  <p className="text-slate-600" style={{ marginTop: '10px', lineHeight: '1.6' }}>
                    {assessmentData.verdict?.overall_impression}
                  </p>
                </div>

                <div className="assessment-details">
                  {/* Strengths Section - PREMIUM GREEN THEME */}
                  <div className="glass-card strength-card mb-6">
                    <div className="assessment-section-header">
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                      <h3 className="assessment-section-title">Identified Strengths</h3>
                    </div>
                    <ul className="assessment-list">
                      {assessmentData.analysis?.strengths?.map((strength, index) => (
                        <li key={index} className="assessment-list-item">
                          <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                          <span style={{color: '#334155'}}>{strength}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Risks Section - PREMIUM RED THEME */}
                  <div className="glass-card risk-card">
                    <div className="assessment-section-header">
                      <AlertTriangle className="w-5 h-5 text-rose-600" />
                      <h3 className="assessment-section-title">Hiring Risks</h3>
                    </div>
                    <ul className="assessment-list">
                      {assessmentData.verdict?.hiring_risks?.map((risk, index) => (
                        <li key={index} className="assessment-list-item">
                          <AlertTriangle className="w-4 h-4 text-rose-500 flex-shrink-0" />
                          <span style={{color: '#334155'}}>{risk}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {/* Skill Intelligence Tab */}
            {activeTab === 'skills' && (
              <div className="glass-card">
                <div className="flex items-center mb-6">
                  <Code2 className="w-6 h-6 text-blue-600 mr-3" />
                  <h3 className="text-xl font-semibold text-slate-900">
                    Missing Key Skills
                  </h3>
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
                  {assessmentData.analysis?.missing_skills?.length > 0 ? (
                    assessmentData.analysis.missing_skills.map((skill, index) => (
                      <span key={index} style={{
                         padding: '6px 16px',
                         backgroundColor: '#FEE2E2',
                         color: '#B91C1C',
                         borderRadius: '9999px',
                         fontSize: '14px',
                         fontWeight: '500',
                         border: '1px solid #FECACA',
                         boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)'
                      }}>
                        {skill}
                      </span>
                    ))
                  ) : (
                    <p style={{ color: '#059669', fontWeight: '500' }}>No major skills missing!</p>
                  )}
                </div>
              </div>
            )}

            {/* Interview Copilot Tab */}
            {activeTab === 'interview' && (
              <div className="glass-card">
                <div className="flex items-center mb-6">
                  <Target className="w-6 h-6 text-blue-600 mr-3" />
                  <h3 className="text-xl font-semibold text-slate-900">
                    Technical Questions to Expect
                  </h3>
                </div>
                <div className="space-y-4">
                  {assessmentData.interview_prep?.technical_questions?.map((question, index) => (
                    <div key={index} className="interview-prep-item p-4 bg-slate-50 rounded-lg border border-slate-200">
                      <p className="text-slate-700 font-medium">{question}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Growth Roadmap Tab */}
            {activeTab === 'roadmap' && (
              <div className="glass-card">
                <div className="flex items-center mb-6">
                  <TrendingUp className="w-6 h-6 text-blue-600 mr-3" />
                  <h3 className="text-xl font-semibold text-slate-900">
                    30-Day Growth Roadmap
                  </h3>
                </div>
                 <p className="text-slate-600 mb-6">{assessmentData.roadmap?.overview}</p>
                <div className="roadmap-timeline space-y-6">
                  {assessmentData.roadmap?.weekly_roadmap?.map((week, index) => (
                    <div key={index} className="border-l-4 border-blue-500 pl-4 py-2">
                      <h4 className="font-semibold text-slate-900">{week.week_number}: {week.focus_area}</h4>
                      <ul className="mt-2 space-y-1">
                        {week.action_items?.map((item, i) => (
                          <li key={i} className="text-slate-600 text-sm list-disc ml-4">{item}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* THE EXPORT TAB */}
            {activeTab === 'export' && (
              <div className="glass-card text-center py-12">
                <FileText className="w-16 h-16 text-blue-500 mx-auto mb-4" />
                <h3 className="text-2xl font-bold text-slate-900 mb-2">Download Final Report</h3>
                <p className="text-slate-600 mb-8 max-w-md mx-auto">
                  Export your complete ATS health score, skill gap analysis, and 30-day interview roadmap as a professional multi-page PDF.
                </p>
                <button
                  onClick={handlePrintPDF}
                  className="cta-button"
                >
                  <Download className="w-5 h-5 mr-2" />
                  Save as PDF
                </button>
                <p className="text-xs text-slate-400 mt-4">(Tip: Ensure "Destination" is "Save as PDF" in your print window)</p>
              </div>
            )}
          </motion.div>
        </section>
      )}

      {/* =========================================================
          HIDDEN PRINTABLE REPORT (MULTI-PAGE, FIXED FILENAME)
          ========================================================= */}
      {assessmentData && (
        <div className="print-only-report">
          <div className="pdf-title">AI INTERNSHIP COPILOT - FINAL REPORT</div>
          <div className="pdf-date">
            Generated on: {new Date().toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })}
          </div>
          
          <div className="pdf-spacer"></div>

          {assessmentData.verdict && (
            <>
              <div className="pdf-section">1. EXECUTIVE ASSESSMENT</div>
              <div className="pdf-text"><span className="pdf-bold">JD Match Score:</span> {assessmentData.match_score}%</div>
              <div className="pdf-text"><span className="pdf-bold">Final Decision:</span> {assessmentData.verdict.final_verdict}</div>
              <div className="pdf-spacer"></div>
              
              <div className="pdf-text pdf-bold">Recruiter Impression:</div>
              <div className="pdf-text">{assessmentData.verdict.overall_impression}</div>
              <div className="pdf-spacer"></div>

              <div className="pdf-text pdf-bold">Core Strengths:</div>
              {assessmentData.analysis?.strengths?.map((strength, i) => <div key={i} className="pdf-text">- {strength}</div>)}
              <div className="pdf-spacer"></div>
              
              <div className="pdf-text pdf-bold">Hiring Risks:</div>
              {assessmentData.verdict.hiring_risks?.map((risk, i) => <div key={i} className="pdf-text">- {risk}</div>)}
              <div className="pdf-spacer"></div>

              <div className="pdf-text pdf-bold">Critical Resume Red Flags:</div>
              {assessmentData.verdict.red_flags?.length === 0 ? (
                <div className="pdf-text">No major red flags detected.</div>
              ) : (
                assessmentData.verdict.red_flags?.map((flag, i) => (
                  <div key={i} className="print-avoid-break" style={{marginBottom: "15px", paddingLeft: "15px", borderLeft: "2px solid #ccc"}}>
                    <div className="pdf-text"><span className="pdf-bold">[ISSUE]:</span> {flag.issue}</div>
                    <div className="pdf-text"><span className="pdf-bold">[WHY IT MATTERS]:</span> {flag.why_it_matters}</div>
                    <div className="pdf-text"><span className="pdf-bold">[SUGGESTED FIX]:</span> {flag.suggested_fix}</div>
                  </div>
                ))
              )}
            </>
          )}

          <div className="page-break"></div>

          {assessmentData.analysis && (
            <>
              <div className="pdf-section">2. TECHNICAL SKILL GAP ANALYSIS</div>

              <div className="pdf-text pdf-bold">Missing Key Skills:</div>
              {assessmentData.analysis.missing_skills?.length > 0 ? (
                assessmentData.analysis.missing_skills.map((skill, i) => <div key={i} className="pdf-text">- {skill}</div>)
              ) : (
                <div className="pdf-text">No major technical skills missing.</div>
              )}
            </>
          )}

          <div className="pdf-spacer"></div>
          <div className="pdf-spacer"></div>

          {assessmentData.interview_prep && (
            <div className="print-avoid-break">
              <div className="pdf-section">3. TARGETED INTERVIEW PREPARATION</div>
              <div className="pdf-text pdf-bold">Technical Questions to Expect:</div>
              {assessmentData.interview_prep.technical_questions?.map((q, i) => <div key={i} className="pdf-text">- {q}</div>)}
              <div className="pdf-spacer"></div>

              <div className="pdf-text pdf-bold">Preparation Tips:</div>
              {assessmentData.interview_prep.preparation_tips?.map((tip, i) => <div key={i} className="pdf-text">- {tip}</div>)}
            </div>
          )}

          <div className="page-break"></div>

          {assessmentData.roadmap && (
            <>
              <div className="pdf-section">4. 30-DAY PERSONALIZED LEARNING ROADMAP</div>
              <div className="pdf-text"><span className="pdf-bold">Overview:</span> {assessmentData.roadmap.overview}</div>
              <div className="pdf-spacer"></div>
              
              {assessmentData.roadmap.weekly_roadmap?.map((week, i) => (
                <div key={i} className="print-avoid-break" style={{marginBottom: "20px"}}>
                  <div className="pdf-text pdf-bold">[{week.week_number}]: {week.focus_area}</div>
                  {week.action_items?.map((item, j) => <div key={j} className="pdf-text">- {item}</div>)}
                </div>
              ))}
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default App;