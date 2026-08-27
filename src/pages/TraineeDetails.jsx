import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import SkillBar from '../components/SkillBar';
import { traineesAPI, mlAPI, trainerAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  ArrowLeft, User, Briefcase, MapPin, GraduationCap,
  Clock, CheckCircle, Circle, AlertCircle, Brain, Loader2, Send
} from 'lucide-react';

export default function TraineeDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [trainee, setTrainee] = useState(null);
  const [timeline, setTimeline] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const { userRole } = useAuth();
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [feedbackType, setFeedbackType] = useState('INITIAL');
  const [feedbackDueDate, setFeedbackDueDate] = useState('');
  const [requestingFeedback, setRequestingFeedback] = useState(false);
  const [feedbackSuccess, setFeedbackSuccess] = useState(false);
  const [showUpdateModal, setShowUpdateModal] = useState(false);
  const [updateForm, setUpdateForm] = useState({
    status: '',
    training_start_date: '',
    training_end_date: '',
    completion_date: '',
    certification_date: '',
  });
  const [updating, setUpdating] = useState(false);
  const [updateSuccess, setUpdateSuccess] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const response = await traineesAPI.get(id);
        setTrainee(response.data);

        const timelineRes = await traineesAPI.getTimeline(id);
        setTimeline(timelineRes.data);

        // Get ML predictions
        try {
          const [empPred, retPred] = await Promise.all([
            mlAPI.predictEmployment({ trainee_id: parseInt(id) }),
            mlAPI.predictRetention({ trainee_id: parseInt(id) }),
          ]);
          setPredictions({ employment: empPred.data, retention: retPred.data });
        } catch {}
      } catch (err) {
        setError('Trainee not found');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) {
    return (
      <div className=" text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading trainee profile...</p>
      </div>
    );
  }

  if (error || !trainee) {
    return (
      <div className=" text-center py-20">
        <div className="w-20 h-20 mx-auto mb-4 bg-coral/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <span className="text-4xl">?</span>
        </div>
        <h2 className="font-bricolage font-extrabold text-2xl text-ink mb-2">Trainee not found</h2>
        <button className="memphis-btn btn-primary" onClick={() => navigate('/trainees')}>Back to Trainees</button>
      </div>
    );
  }

  const statusColor = {
    EMPLOYED: { bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f' },
    TRAINING: { bg: '#e3f2fd', color: '#1565c0', border: '#1565c0' },
    CERTIFIED: { bg: '#f3e5f5', color: '#7b1fa2', border: '#7b1fa2' },
    COMPLETED: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00' },
    SEARCHING: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00' },
    ENROLLED: { bg: '#e3f2fd', color: '#1565c0', border: '#1565c0' },
  };

  const sc = statusColor[trainee.status] || statusColor.ENROLLED;

  return (
    <div className="">
      <button onClick={() => navigate('/trainees')} className="memphis-btn btn-secondary mb-6 text-xs">
        <ArrowLeft size={14} /> Back to Trainees
      </button>

      {/* Header */}
      <div className="memphis-card-static p-6 relative mb-10">
        <div className="flex flex-col md:flex-row md:items-center gap-4">
          <div className="w-16 h-16 rounded-xl border-3 border-ink bg-mustard/30 flex items-center justify-center">
            <User size={28} className="text-ink" strokeWidth={2.5} />
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-3 flex-wrap">
              <h1 className="font-bricolage font-extrabold text-3xl text-ink">{trainee.trainee_code}</h1>
              <span className="memphis-chip text-xs" style={{ backgroundColor: sc.bg, color: sc.color, borderColor: sc.border }}>
                {trainee.status}
              </span>
              <span className="memphis-chip text-[10px] bg-violet/10 text-violet border-violet">DEMO</span>
              {userRole === 'TRAINER' && (
                <>
                  <button
                    onClick={() => setShowUpdateModal(true)}
                    className="memphis-btn btn-secondary text-xs"
                  >
                    Update Training
                  </button>
                  {trainee.employment && (
                    <button
                      onClick={() => setShowFeedbackModal(true)}
                      className="memphis-btn btn-primary text-xs"
                    >
                      Request Employer Feedback
                    </button>
                  )}
                </>
              )}
            </div>
            <p className="text-sm text-ink/50 font-dm mt-1">
              {trainee.programme_name} • {trainee.district_name} • {trainee.education_level} • {trainee.gender}
            </p>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-5 mb-8 sm:mb-12">
        {[
          { label: 'Attendance', value: `${trainee.attendance_percentage || 0}%`, icon: GraduationCap, color: '#12B3A4' },
          { label: 'Assessment', value: `${trainee.assessment_score || 0}%`, icon: CheckCircle, color: '#6B5BE6' },
          { label: 'Time to Job', value: trainee.time_to_job ? `${trainee.time_to_job} days` : 'N/A', icon: Clock, color: '#FFC531' },
          { label: 'Employment', value: trainee.employment?.employment_status || 'N/A', icon: Briefcase, color: '#3AA0FF' },
        ].map((kpi, i) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="memphis-card p-4 animate-fade-in-up" style={{ animationDelay: `${i * 0.05}s` }}>
              <div className="flex items-center gap-2 mb-2">
                <div className="w-8 h-8 rounded-lg border-2 border-ink flex items-center justify-center" style={{ backgroundColor: `${kpi.color}20` }}>
                  <Icon size={16} style={{ color: kpi.color }} strokeWidth={2.5} />
                </div>
              </div>
              <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">{kpi.label}</div>
              <div className="font-bricolage font-extrabold text-2xl text-ink">{kpi.value}</div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-8 mb-8 sm:mb-12">
        {/* Skills */}
        <div className="memphis-card-static p-6">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Programme Skills</h3>
          <div className="space-y-1">
            {(trainee.skill_alignment?.programme_skills || []).map((s, i) => (
              <SkillBar
                key={s}
                name={s}
                value={trainee.skill_alignment?.coverage_scores?.[i] || 70}
                color={(trainee.skill_alignment?.coverage_scores?.[i] || 70) >= 80 ? '#12B3A4' : '#FFC531'}
              />
            ))}
          </div>
        </div>

        {/* Employment Journey / Timeline */}
        <div className="memphis-card-static p-6">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Employment Journey</h3>

          {trainee.employment && (
            <div className="mb-4 p-3 bg-teal/5 border-2 border-teal rounded-xl">
              <div className="flex items-center gap-2">
                <Briefcase size={16} className="text-teal" />
                <span className="font-bold font-dm text-sm text-ink">{trainee.employment.employer_name}</span>
              </div>
              <div className="text-xs text-ink/50 font-dm mt-1 ml-6">{trainee.employment.job_role} • Joined {trainee.employment.joining_date}</div>
            </div>
          )}

          <div className="space-y-0">
            {(timeline?.timeline || []).map((step, i) => (
              <div key={step.stage} className="flex items-start gap-3">
                <div className="flex flex-col items-center">
                  {step.done ? (
                    <div className="w-6 h-6 rounded-full bg-teal border-2 border-ink flex items-center justify-center">
                      <CheckCircle size={12} className="text-white" />
                    </div>
                  ) : step.date ? (
                    <div className="w-6 h-6 rounded-full bg-mustard border-2 border-ink flex items-center justify-center">
                      <AlertCircle size={12} className="text-ink" />
                    </div>
                  ) : (
                    <div className="w-6 h-6 rounded-full bg-white border-2 border-ink/30 flex items-center justify-center">
                      <Circle size={12} className="text-ink/30" />
                    </div>
                  )}
                  {i < (timeline?.timeline || []).length - 1 && (
                    <div className="w-0.5 h-8" style={{ backgroundColor: step.done ? '#12B3A4' : '#e8e2d5' }} />
                  )}
                </div>
                <div className="pb-4">
                  <div className={`font-bold font-dm text-sm ${step.done ? 'text-ink' : 'text-ink/40'}`}>
                    {step.stage}
                  </div>
                  {step.date && (
                    <div className="text-xs font-dm text-ink/40 mt-0.5">
                      {new Date(step.date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Update Training Modal */}
      {showUpdateModal && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4">
          <div className="memphis-card-static p-6 w-full max-w-md">
            {updateSuccess ? (
              <div className="text-center">
                <div className="w-16 h-16 mx-auto mb-4 bg-teal/10 rounded-2xl border-3 border-ink flex items-center justify-center">
                  <CheckCircle size={28} className="text-teal" />
                </div>
                <h3 className="font-bricolage font-extrabold text-xl text-ink mb-2">Updated</h3>
                <p className="text-sm text-ink/50 font-dm mb-4">Training information updated successfully.</p>
                <button className="memphis-btn btn-primary" onClick={() => { setShowUpdateModal(false); setUpdateSuccess(false); window.location.reload(); }}>Done</button>
              </div>
            ) : (
              <>
                <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Update Training</h3>
                <div className="space-y-3 mb-4">
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">Status</label>
                    <select value={updateForm.status} onChange={e => setUpdateForm(f => ({...f, status: e.target.value}))}
                      className="w-full h-10 px-3 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none">
                      <option value="">Keep current</option>
                      <option value="ENROLLED">Enrolled</option>
                      <option value="TRAINING">Training</option>
                      <option value="COMPLETED">Completed</option>
                      <option value="CERTIFIED">Certified</option>
                      <option value="EMPLOYED">Employed</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">Training Start Date</label>
                    <input type="date" value={updateForm.training_start_date} onChange={e => setUpdateForm(f => ({...f, training_start_date: e.target.value}))}
                      className="w-full h-10 px-3 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none" />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">Training End Date</label>
                    <input type="date" value={updateForm.training_end_date} onChange={e => setUpdateForm(f => ({...f, training_end_date: e.target.value}))}
                      className="w-full h-10 px-3 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none" />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">Completion Date</label>
                    <input type="date" value={updateForm.completion_date} onChange={e => setUpdateForm(f => ({...f, completion_date: e.target.value}))}
                      className="w-full h-10 px-3 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none" />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">Certification Date</label>
                    <input type="date" value={updateForm.certification_date} onChange={e => setUpdateForm(f => ({...f, certification_date: e.target.value}))}
                      className="w-full h-10 px-3 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none" />
                  </div>
                </div>
                <div className="flex justify-end gap-2">
                  <button className="memphis-btn btn-secondary text-xs" onClick={() => setShowUpdateModal(false)}>Cancel</button>
                  <button className="memphis-btn btn-primary text-xs" disabled={updating}
                    onClick={async () => {
                      setUpdating(true);
                      try {
                        const payload = {};
                        if (updateForm.status) payload.status = updateForm.status;
                        if (updateForm.training_start_date) payload.training_start_date = updateForm.training_start_date;
                        if (updateForm.training_end_date) payload.training_end_date = updateForm.training_end_date;
                        if (updateForm.completion_date) payload.completion_date = updateForm.completion_date;
                        if (updateForm.certification_date) payload.certification_date = updateForm.certification_date;
                        await trainerAPI.updateTraining(id, payload);
                        setUpdateSuccess(true);
                      } catch (err) {
                        alert(err.response?.data?.detail || 'Failed to update');
                      } finally {
                        setUpdating(false);
                      }
                    }}>
                    {updating ? 'Saving...' : 'Save Changes'}
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
      {/* Feedback Request Modal */}
      {showFeedbackModal && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4">
          <div className="memphis-card-static p-6 w-full max-w-md">
            {feedbackSuccess ? (
              <div className="text-center">
                <div className="w-16 h-16 mx-auto mb-4 bg-teal/10 rounded-2xl border-3 border-ink flex items-center justify-center">
                  <CheckCircle size={28} className="text-teal" />
                </div>
                <h3 className="font-bricolage font-extrabold text-xl text-ink mb-2">Request Sent</h3>
                <p className="text-sm text-ink/50 font-dm mb-4">Feedback request has been sent to the employer.</p>
                <button className="memphis-btn btn-primary" onClick={() => { setShowFeedbackModal(false); setFeedbackSuccess(false); }}>Done</button>
              </div>
            ) : (
              <>
                <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Request Employer Feedback</h3>
                <div className="mb-4">
                  <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Feedback Type</label>
                  <select
                    value={feedbackType}
                    onChange={(e) => setFeedbackType(e.target.value)}
                    className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
                  >
                    {['INITIAL', '30_DAY', '90_DAY', '180_DAY', '365_DAY'].map(t => (
                      <option key={t} value={t}>{t.replace('_', ' ')}</option>
                    ))}
                  </select>
                </div>
                <div className="mb-4">
                  <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Due Date (optional)</label>
                  <input
                    type="date"
                    value={feedbackDueDate}
                    onChange={(e) => setFeedbackDueDate(e.target.value)}
                    className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
                  />
                </div>
                {trainee.employment && (
                  <div className="p-3 bg-teal/5 border-2 border-teal rounded-xl mb-4">
                    <span className="text-xs font-bold text-teal font-dm">Employer: </span>
                    <span className="text-xs text-ink/60 font-dm">{trainee.employment.employer_name} — {trainee.employment.job_role}</span>
                  </div>
                )}
                <div className="flex justify-end gap-2">
                  <button className="memphis-btn btn-secondary text-xs" onClick={() => setShowFeedbackModal(false)}>Cancel</button>
                  <button
                    className="memphis-btn btn-primary text-xs"
                    disabled={requestingFeedback}
                    onClick={async () => {
                      setRequestingFeedback(true);
                      try {
                        await trainerAPI.createFeedbackRequest({
                          trainee_id: parseInt(id),
                          employer_id: trainee.employment?.employer_id,
                          feedback_type: feedbackType,
                          due_date: feedbackDueDate || undefined,
                        });
                        setFeedbackSuccess(true);
                      } catch (err) {
                        alert(err.response?.data?.detail || 'Failed to send request');
                      } finally {
                        setRequestingFeedback(false);
                      }
                    }}
                  >
                    {requestingFeedback ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
                    Send Request
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* Employer Feedback */}
      {trainee.employer_feedback && (
        <div className="memphis-card-static p-6 mb-12">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Employer Feedback</h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-4">
            {[
              { label: 'Technical', value: trainee.employer_feedback.technical_skill_rating },
              { label: 'Communication', value: trainee.employer_feedback.communication_rating },
              { label: 'Problem Solving', value: trainee.employer_feedback.problem_solving_rating },
              { label: 'Work Readiness', value: trainee.employer_feedback.work_readiness_rating },
            ].map(f => (
              <div key={f.label} className="text-center p-3 bg-white border-2 border-ink rounded-xl">
                <div className="font-bricolage font-extrabold text-2xl text-ink">{f.value || 'N/A'}</div>
                <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">{f.label}</div>
              </div>
            ))}
          </div>
          {trainee.employer_feedback.missing_skills && (
            <div className="mt-4 p-3 bg-coral/5 border-2 border-coral rounded-xl">
              <span className="text-xs font-bold text-coral font-dm">Missing Skills: </span>
              <span className="text-xs text-ink/60 font-dm">{trainee.employer_feedback.missing_skills}</span>
            </div>
          )}
        </div>
      )}

      {/* ML Predictions */}
      {predictions && (
        <div className="memphis-card-static p-6 mb-12">
          <div className="flex items-center gap-2 mb-4">
            <Brain size={20} className="text-violet" />
            <h3 className="font-bricolage font-extrabold text-xl text-ink">AI Predictions</h3>
            <span className="memphis-chip text-[10px] bg-violet/10 text-violet border-violet">ML</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-white border-2 border-ink rounded-xl" style={{ boxShadow: '3px 3px 0 #17140D' }}>
              <div className="text-[10px] font-bold uppercase text-ink/40 font-dm mb-1">Employment Prediction</div>
              <div className="font-bricolage font-extrabold text-xl text-ink mb-1">{predictions.employment.prediction}</div>
              <div className="text-sm font-dm text-ink/60">Probability: {Math.round(predictions.employment.probability * 100)}%</div>
              <div className="text-[10px] text-ink/40 font-dm mt-1">Confidence: {predictions.employment.confidence}</div>
            </div>
            <div className="p-4 bg-white border-2 border-ink rounded-xl" style={{ boxShadow: '3px 3px 0 #17140D' }}>
              <div className="text-[10px] font-bold uppercase text-ink/40 font-dm mb-1">Retention Prediction</div>
              <div className="font-bricolage font-extrabold text-xl text-ink mb-1">{predictions.retention.prediction}</div>
              <div className="text-sm font-dm text-ink/60">Probability: {Math.round(predictions.retention.probability * 100)}%</div>
              <div className="text-[10px] text-ink/40 font-dm mt-1">Confidence: {predictions.retention.confidence}</div>
            </div>
          </div>
          <p className="text-[10px] text-ink/30 font-dm mt-2 italic">
            {predictions.employment.disclaimer}
          </p>
        </div>
      )}
    </div>
  );
}
