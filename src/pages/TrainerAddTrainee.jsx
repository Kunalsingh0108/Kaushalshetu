import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { trainerAPI, programmesAPI } from '../services/api';
import { ArrowLeft, UserPlus, Loader2, AlertCircle, CheckCircle } from 'lucide-react';

export default function TrainerAddTrainee() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [programmes, setProgrammes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    trainee_code: '',
    programme_id: '',
    district_id: '',
    education_level: 'Graduate',
    age_group: '23-27',
    gender: 'Male',
    cohort: '',
  });

  useEffect(() => {
    programmesAPI.list({ limit: 50 }).then(res => {
      setProgrammes(res.data.items || []);
    }).catch(() => {});
  }, []);

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!form.trainee_code || !form.programme_id || !form.district_id) {
      setError('Trainee code, programme, and district are required');
      return;
    }
    setLoading(true);
    try {
      const res = await trainerAPI.createTrainee(form);
      setSuccess(true);
      setTimeout(() => navigate('/trainees'), 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create trainee');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="text-center py-20">
        <div className="w-20 h-20 mx-auto mb-4 bg-teal/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <CheckCircle size={36} className="text-teal" />
        </div>
        <h2 className="font-bricolage font-extrabold text-2xl text-ink mb-2">Trainee Created</h2>
        <p className="text-sm text-ink/50 font-dm mb-6">Redirecting to trainee list...</p>
      </div>
    );
  }

  return (
    <div>
      <button onClick={() => navigate(-1)} className="memphis-btn btn-secondary mb-6 text-xs">
        <ArrowLeft size={14} /> Back
      </button>

      <div className="mb-8">
        <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl text-ink mb-2">
          Add New Trainee
        </h1>
        <p className="text-sm text-ink/50 font-dm">Register a new trainee into your programme</p>
      </div>

      {error && (
        <div className="flex items-center gap-2 p-3 bg-coral/10 border-2 border-coral rounded-xl mb-6">
          <AlertCircle size={16} className="text-coral flex-shrink-0" />
          <span className="text-sm font-dm text-coral">{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="memphis-card-static p-6 mb-6">
          <h3 className="font-bricolage font-extrabold text-lg text-ink mb-5">Trainee Information</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Trainee Code *</label>
              <input
                type="text"
                value={form.trainee_code}
                onChange={e => handleChange('trainee_code', e.target.value)}
                placeholder="e.g. C009999"
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D]"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Programme *</label>
              <select
                value={form.programme_id}
                onChange={e => handleChange('programme_id', e.target.value)}
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
                required
              >
                <option value="">Select programme</option>
                {programmes.map(p => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">District ID *</label>
              <input
                type="number"
                value={form.district_id}
                onChange={e => handleChange('district_id', e.target.value)}
                placeholder="District ID"
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D]"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Education Level</label>
              <select
                value={form.education_level}
                onChange={e => handleChange('education_level', e.target.value)}
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
              >
                {['10th', '12th', 'Diploma', 'Graduate', 'Post Graduate'].map(l => (
                  <option key={l} value={l}>{l}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Age Group</label>
              <select
                value={form.age_group}
                onChange={e => handleChange('age_group', e.target.value)}
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
              >
                {['18-22', '23-27', '28-32', '33-37', '38+'].map(a => (
                  <option key={a} value={a}>{a}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Gender</label>
              <select
                value={form.gender}
                onChange={e => handleChange('gender', e.target.value)}
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none"
              >
                {['Male', 'Female', 'Other'].map(g => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">Cohort</label>
              <input
                type="text"
                value={form.cohort}
                onChange={e => handleChange('cohort', e.target.value)}
                placeholder="Auto-generated if empty"
                className="w-full h-11 px-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D]"
              />
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-3">
          <button type="button" onClick={() => navigate(-1)} className="memphis-btn btn-secondary text-sm">Cancel</button>
          <button type="submit" disabled={loading} className="memphis-btn btn-primary text-sm">
            {loading ? <><Loader2 size={16} className="animate-spin" /> Creating...</> : <><UserPlus size={16} /> Add Trainee</>}
          </button>
        </div>
      </form>
    </div>
  );
}
