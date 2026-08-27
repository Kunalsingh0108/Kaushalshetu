import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { employerAPI, skillsAPI } from '../services/api';
import {
  ArrowLeft, Star, Send, CheckCircle, Loader2, AlertCircle, X
} from 'lucide-react';

function StarRating({ value, onChange, label }) {
  const [hover, setHover] = useState(0);
  return (
    <div className="flex flex-col gap-1">
      <span className="text-xs font-bold uppercase tracking-wider text-ink/50 font-dm">{label}</span>
      <div className="flex gap-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            type="button"
            className="cursor-pointer p-0.5"
            onMouseEnter={() => setHover(star)}
            onMouseLeave={() => setHover(0)}
            onClick={() => onChange(star)}
          >
            <Star
              size={22}
              className={`transition-colors ${
                star <= (hover || value)
                  ? 'text-mustard fill-mustard'
                  : 'text-ink/20'
              }`}
              strokeWidth={2}
            />
          </button>
        ))}
        {value > 0 && <span className="text-xs font-bold text-ink/40 font-dm ml-1">{value}/5</span>}
      </div>
    </div>
  );
}

export default function EmployerFeedbackForm() {
  const { requestId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [request, setRequest] = useState(null);
  const [availableSkills, setAvailableSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  // Ratings
  const [ratings, setRatings] = useState({
    technical_rating: 0,
    communication_rating: 0,
    problem_solving_rating: 0,
    work_readiness_rating: 0,
    professionalism_rating: 0,
    adaptability_rating: 0,
    training_relevance_rating: 0,
    job_preparation_rating: 0,
    technical_relevance_rating: 0,
    industry_alignment_rating: 0,
  });

  // Skills
  const [skillsUsed, setSkillsUsed] = useState([]);
  const [skillsMissing, setSkillsMissing] = useState([]);
  const [comments, setComments] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await employerAPI.getFeedbackRequest(requestId);
        setRequest(res.data);
        setAvailableSkills(res.data.available_skills || []);
      } catch (err) {
        setError('Failed to load feedback request');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [requestId]);

  const toggleSkill = (skillId, type) => {
    if (type === 'used') {
      setSkillsUsed(prev =>
        prev.includes(skillId) ? prev.filter(id => id !== skillId) : [...prev, skillId]
      );
    } else {
      setSkillsMissing(prev =>
        prev.includes(skillId) ? prev.filter(id => id !== skillId) : [...prev, skillId]
      );
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    // Validate at least some ratings
    const filledRatings = Object.values(ratings).filter(v => v > 0);
    if (filledRatings.length < 3) {
      setError('Please rate at least 3 dimensions');
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      await employerAPI.submitFeedback(requestId, {
        ...ratings,
        skills_used: skillsUsed,
        missing_skills: skillsMissing,
        comments,
      });
      setSuccess(true);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit feedback');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading feedback form...</p>
      </div>
    );
  }

  if (success) {
    return (
      <div className="text-center py-20">
        <div className="w-20 h-20 mx-auto mb-4 bg-teal/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <CheckCircle size={36} className="text-teal" />
        </div>
        <h2 className="font-bricolage font-extrabold text-2xl text-ink mb-2">Feedback Submitted</h2>
        <p className="text-sm text-ink/50 font-dm mb-6">
          Your feedback for trainee {request?.trainee_code} has been recorded successfully.
        </p>
        <button className="memphis-btn btn-primary" onClick={() => navigate('/employer/dashboard')}>
          Back to Dashboard
        </button>
      </div>
    );
  }

  if (error && !request) {
    return (
      <div className="text-center py-20">
        <div className="w-16 h-16 mx-auto mb-4 bg-coral/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <AlertCircle size={28} className="text-coral" />
        </div>
        <h2 className="font-bricolage font-extrabold text-xl text-ink mb-2">{error}</h2>
        <button className="memphis-btn btn-primary" onClick={() => navigate('/employer/dashboard')}>
          Back to Dashboard
        </button>
      </div>
    );
  }

  const ratingGroups = [
    {
      title: 'Trainee Performance',
      subtitle: 'Evaluate the trainee\'s skills and readiness',
      items: [
        { key: 'technical_rating', label: 'Technical Skills' },
        { key: 'communication_rating', label: 'Communication' },
        { key: 'problem_solving_rating', label: 'Problem Solving' },
        { key: 'work_readiness_rating', label: 'Work Readiness' },
        { key: 'professionalism_rating', label: 'Professionalism' },
        { key: 'adaptability_rating', label: 'Adaptability' },
      ],
    },
    {
      title: 'Training Quality',
      subtitle: 'Rate how well the training prepared the trainee',
      items: [
        { key: 'training_relevance_rating', label: 'Training Relevance' },
        { key: 'job_preparation_rating', label: 'Job Preparation' },
        { key: 'technical_relevance_rating', label: 'Technical Skill Relevance' },
        { key: 'industry_alignment_rating', label: 'Industry Alignment' },
      ],
    },
  ];

  return (
    <div>
      <button onClick={() => navigate(-1)} className="memphis-btn btn-secondary mb-6 text-xs">
        <ArrowLeft size={14} /> Back
      </button>

      {/* Header */}
      <div className="memphis-card-static p-6 mb-8">
        <div className="flex flex-col sm:flex-row sm:items-center gap-4">
          <div className="w-14 h-14 rounded-xl border-3 border-ink bg-coral/10 flex items-center justify-center flex-shrink-0">
            <span className="font-bricolage font-extrabold text-lg text-coral">{request?.trainee_code}</span>
          </div>
          <div className="flex-1">
            <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl text-ink mb-1">
              Employer Feedback
            </h1>
            <p className="text-sm text-ink/50 font-dm">
              {request?.feedback_type?.replace('_', ' ')} feedback for {request?.trainee_code}
              {request?.job_role && ` • ${request.job_role}`}
            </p>
            {request?.due_date && (
              <p className="text-xs text-ink/40 font-dm mt-1">
                Due: {new Date(request.due_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
              </p>
            )}
          </div>
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 p-3 bg-coral/10 border-2 border-coral rounded-xl mb-6">
          <AlertCircle size={16} className="text-coral flex-shrink-0" />
          <span className="text-sm font-dm text-coral">{error}</span>
          <button onClick={() => setError(null)} className="ml-auto"><X size={14} className="text-coral" /></button>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {/* Rating Groups */}
        {ratingGroups.map((group) => (
          <div key={group.title} className="memphis-card-static p-6 mb-6">
            <h3 className="font-bricolage font-extrabold text-lg text-ink mb-1">{group.title}</h3>
            <p className="text-xs text-ink/40 font-dm mb-5">{group.subtitle}</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
              {group.items.map((item) => (
                <StarRating
                  key={item.key}
                  label={item.label}
                  value={ratings[item.key]}
                  onChange={(v) => setRatings(prev => ({ ...prev, [item.key]: v }))}
                />
              ))}
            </div>
          </div>
        ))}

        {/* Skills Used */}
        {availableSkills.length > 0 && (
          <div className="memphis-card-static p-6 mb-6">
            <h3 className="font-bricolage font-extrabold text-lg text-ink mb-1">Skills Used by Trainee</h3>
            <p className="text-xs text-ink/40 font-dm mb-4">Select skills the trainee demonstrates in their role</p>
            <div className="flex flex-wrap gap-2">
              {availableSkills.map((skill) => (
                <button
                  key={skill.id}
                  type="button"
                  onClick={() => toggleSkill(skill.id, 'used')}
                  className={`memphis-chip text-xs cursor-pointer transition-all ${
                    skillsUsed.includes(skill.id)
                      ? 'bg-teal text-white border-teal'
                      : 'bg-white text-ink hover:bg-ink/5'
                  }`}
                  style={!skillsUsed.includes(skill.id) ? { boxShadow: '2px 2px 0 #17140D' } : {}}
                >
                  {skillsUsed.includes(skill.id) && <CheckCircle size={12} className="mr-1" />}
                  {skill.name}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Missing Skills */}
        {availableSkills.length > 0 && (
          <div className="memphis-card-static p-6 mb-6">
            <h3 className="font-bricolage font-extrabold text-lg text-ink mb-1">Missing Skills</h3>
            <p className="text-xs text-ink/40 font-dm mb-4">Select skills the trainee needs to improve or that are insufficiently covered by training</p>
            <div className="flex flex-wrap gap-2">
              {availableSkills.map((skill) => (
                <button
                  key={skill.id}
                  type="button"
                  onClick={() => toggleSkill(skill.id, 'missing')}
                  className={`memphis-chip text-xs cursor-pointer transition-all ${
                    skillsMissing.includes(skill.id)
                      ? 'bg-coral text-white border-coral'
                      : 'bg-white text-ink hover:bg-ink/5'
                  }`}
                  style={!skillsMissing.includes(skill.id) ? { boxShadow: '2px 2px 0 #17140D' } : {}}
                >
                  {skillsMissing.includes(skill.id) && <X size={12} className="mr-1" />}
                  {skill.name}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Comments */}
        <div className="memphis-card-static p-6 mb-8">
          <h3 className="font-bricolage font-extrabold text-lg text-ink mb-1">Additional Comments</h3>
          <p className="text-xs text-ink/40 font-dm mb-4">Any additional observations or recommendations</p>
          <textarea
            value={comments}
            onChange={(e) => setComments(e.target.value)}
            placeholder="Enter your comments about the trainee's performance, training quality, or recommendations..."
            className="w-full h-32 p-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D] transition-shadow resize-none"
          />
        </div>

        {/* Submit */}
        <div className="flex items-center justify-between">
          <button
            type="button"
            onClick={() => navigate(-1)}
            className="memphis-btn btn-secondary text-sm"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={submitting}
            className="memphis-btn btn-primary text-sm"
          >
            {submitting ? (
              <><Loader2 size={16} className="animate-spin" /> Submitting...</>
            ) : (
              <><Send size={14} /> Submit Feedback</>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
