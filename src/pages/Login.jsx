import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Zap, Mail, Lock, AlertCircle, Loader2 } from 'lucide-react';

const demoAccounts = [
  { email: 'superadmin@kaushalsetu.demo', label: 'Super Admin', role: 'Full Platform Access' },
  { email: 'state.admin@kaushalsetu.demo', label: 'State Admin', role: 'State-Level Analytics' },
  { email: 'district.pune@kaushalsetu.demo', label: 'District Admin', role: 'Pune District' },
  { email: 'trainer@kaushalsetu.demo', label: 'Trainer', role: 'Training Management' },
  { email: 'employer@kaushalsetu.demo', label: 'Employer', role: 'Employment & Feedback' },
];

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await login(email, password);
      const roleRoutes = {
        SUPER_ADMIN: '/state/dashboard',
        STATE_ADMIN: '/state/dashboard',
        DISTRICT_ADMIN: '/district/dashboard',
        TRAINER: '/trainer/dashboard',
        EMPLOYER: '/employer/dashboard',
      };
      navigate(roleRoutes[user.role] || '/state/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = async (demoEmail) => {
    setEmail(demoEmail);
    setPassword('demo123');
    setError('');
    setLoading(true);
    try {
      const user = await login(demoEmail, 'demo123');
      const roleRoutes = {
        SUPER_ADMIN: '/state/dashboard',
        STATE_ADMIN: '/state/dashboard',
        DISTRICT_ADMIN: '/district/dashboard',
        TRAINER: '/trainer/dashboard',
        EMPLOYER: '/employer/dashboard',
      };
      navigate(roleRoutes[user.role] || '/state/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Demo login failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-cream">
      <div className="flex items-center justify-center min-h-screen px-4 py-8 sm:px-6 sm:py-12">
      <div className="w-full max-w-lg">
        {/* Logo */}
        <div className="text-center mb-8">
          <div
            className="w-16 h-16 mx-auto mb-4 rounded-2xl flex items-center justify-center border-3 border-ink"
            style={{ backgroundColor: '#FFC531', boxShadow: '5px 5px 0 #17140D' }}
          >
            <Zap size={32} className="text-ink" strokeWidth={2.5} />
          </div>
          <h1 className="font-bricolage font-extrabold text-3xl text-ink mb-1">
            KaushalSetu
          </h1>
          <p className="text-sm text-ink/50 font-dm">
            Bridging Skills to Sustainable Employment
          </p>
        </div>

        {/* Login Card */}
        <div className="memphis-card-static p-8 mb-6">
          <h2 className="font-bricolage font-extrabold text-xl text-ink mb-6">
            Sign in to your account
          </h2>

          {error && (
            <div className="flex items-center gap-2 p-3 bg-coral/10 border-2 border-coral rounded-xl mb-4">
              <AlertCircle size={16} className="text-coral flex-shrink-0" />
              <span className="text-sm font-dm text-coral">{error}</span>
            </div>
          )}

          <form onSubmit={handleLogin}>
            <div className="mb-4">
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">
                Email
              </label>
              <div className="relative">
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@kaushalsetu.demo"
                  className="w-full h-11 pl-10 pr-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D] transition-shadow"
                  required
                />
                <Mail size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink/30" />
              </div>
            </div>

            <div className="mb-6">
              <label className="block text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-2">
                Password
              </label>
              <div className="relative">
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter password"
                  className="w-full h-11 pl-10 pr-4 text-sm font-dm bg-white border-2 border-ink rounded-xl outline-none focus:shadow-[2px_2px_0_#17140D] transition-shadow"
                  required
                />
                <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink/30" />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="memphis-btn btn-primary w-full justify-center text-sm"
            >
              {loading ? (
                <><Loader2 size={16} className="animate-spin" /> Signing in...</>
              ) : (
                'Sign In'
              )}
            </button>
          </form>
        </div>

        {/* Demo Accounts */}
        <div className="memphis-card-static p-6">
          <h3 className="font-bricolage font-extrabold text-sm text-ink mb-1">
            Quick Demo Access
          </h3>
          <p className="text-xs text-ink/40 font-dm mb-4">
            Click any account to sign in instantly (password: demo123)
          </p>
          <div className="space-y-2">
            {demoAccounts.map((demo) => (
              <button
                key={demo.email}
                onClick={() => handleDemoLogin(demo.email)}
                disabled={loading}
                className="w-full flex items-center justify-between p-3 bg-white border-2 border-ink rounded-xl hover:translate-x-[1px] hover:translate-y-[1px] transition-all cursor-pointer text-left"
                style={{ boxShadow: '3px 3px 0 #17140D' }}
              >
                <div>
                  <div className="font-bold font-dm text-sm text-ink">{demo.label}</div>
                  <div className="text-[10px] text-ink/40 font-dm">{demo.role}</div>
                </div>
                <span className="text-xs text-ink/30 font-dm">{demo.email.split('@')[0]}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Footer */}
        <p className="text-center text-xs text-ink/30 font-dm mt-6">
          KaushalSetu v1.0 — SIH 26135 • Demo Data Only
        </p>
      </div>
      </div>
    </div>
  );
}
