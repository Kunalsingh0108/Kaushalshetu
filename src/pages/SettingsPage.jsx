import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { healthAPI } from '../services/api';
import { CheckCircle, XCircle, Loader2 } from 'lucide-react';

export default function SettingsPage() {
  const { user } = useAuth();
  const [healthStatus, setHealthStatus] = useState(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await healthAPI.check();
        setHealthStatus(res.data);
      } catch {
        setHealthStatus({ status: 'error' });
      } finally {
        setChecking(false);
      }
    };
    checkHealth();
  }, []);

  return (
    <div className="">
      <div className="mb-6 sm:mb-8">
        <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl lg:text-[40px] leading-[1.1] text-ink mb-3">
          Settings
        </h1>
      </div>

      {/* User Info */}
      <div className="memphis-card-static p-4 sm:p-6 mb-4 sm:mb-6">
        <h3 className="font-bricolage font-extrabold text-base sm:text-lg text-ink mb-3 sm:mb-4">Account</h3>
        <div className="space-y-2 sm:space-y-3">
          <div className="flex justify-between items-center py-2 border-b-2 border-ink/10">
            <span className="text-xs sm:text-sm font-dm text-ink/50">Name</span>
            <span className="text-xs sm:text-sm font-dm font-bold text-ink">{user?.full_name}</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b-2 border-ink/10">
            <span className="text-xs sm:text-sm font-dm text-ink/50">Email</span>
            <span className="text-xs sm:text-sm font-dm font-bold text-ink truncate ml-4">{user?.email}</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b-2 border-ink/10">
            <span className="text-xs sm:text-sm font-dm text-ink/50">Role</span>
            <span className="memphis-chip text-[10px] sm:text-[11px]">{user?.role}</span>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="memphis-card-static p-4 sm:p-6">
        <h3 className="font-bricolage font-extrabold text-base sm:text-lg text-ink mb-3 sm:mb-4">System Status</h3>
        <div className="flex items-center gap-3 p-3 sm:p-4 bg-white border-2 border-ink rounded-xl" style={{ boxShadow: '3px 3px 0 #17140D' }}>
          {checking ? (
            <Loader2 size={20} className="text-ink/30 animate-spin" />
          ) : healthStatus?.status === 'ok' ? (
            <CheckCircle size={20} className="text-teal" />
          ) : (
            <XCircle size={20} className="text-coral" />
          )}
          <div>
            <div className="text-xs sm:text-sm font-dm font-bold text-ink">
              API: {checking ? 'Checking...' : healthStatus?.status === 'ok' ? 'Connected' : 'Unavailable'}
            </div>
            <div className="text-[10px] sm:text-[11px] font-dm text-ink/40">
              {healthStatus?.service} v{healthStatus?.version || 'N/A'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
