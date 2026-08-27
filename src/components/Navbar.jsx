import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Search, Bell, User, LogOut, Menu } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { notificationsAPI } from '../services/api';

const pageTitles = {
  '/state/dashboard': 'Dashboard',
  '/district/dashboard': 'Dashboard',
  '/trainer/dashboard': 'Dashboard',
  '/employer/dashboard': 'Dashboard',
  '/programmes': 'Programmes',
  '/trainees': 'Trainees',
  '/employment': 'Employment',
  '/skill-gaps': 'Skill Gaps',
  '/ai-insights': 'Recommendations',
  '/alerts': 'Alerts',
  '/reports': 'Reports',
  '/settings': 'Settings',
  '/help': 'Help',
};

export default function Navbar({ onMenuToggle }) {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout, isAuthenticated } = useAuth();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (isAuthenticated) {
      notificationsAPI.list({ unread_only: true }).then(res => {
        setUnreadCount(res.data?.unread_count || 0);
      }).catch(() => {});
    }
  }, [isAuthenticated]);

  const title = pageTitles[location.pathname] || 'Dashboard';

  const roleBadgeColors = {
    SUPER_ADMIN: { bg: '#FF5B57', text: 'white' },
    STATE_ADMIN: { bg: '#6B5BE6', text: 'white' },
    DISTRICT_ADMIN: { bg: '#3AA0FF', text: 'white' },
    TRAINER: { bg: '#12B3A4', text: 'white' },
    EMPLOYER: { bg: '#FFC531', text: '#17140D' },
  };

  const badgeColor = roleBadgeColors[user?.role] || roleBadgeColors.STATE_ADMIN;

  return (
    <header
      className="h-14 sm:h-16 border-b-3 border-ink flex items-center justify-between px-3 sm:px-6"
      style={{ backgroundColor: '#F5EFE2' }}
    >
      <div className="flex items-center gap-3">
        {/* Mobile hamburger */}
        <button
          onClick={onMenuToggle}
          className="lg:hidden w-9 h-9 bg-white border-2 border-ink rounded-lg flex items-center justify-center hover:translate-x-[1px] hover:translate-y-[1px] transition-transform cursor-pointer"
        >
          <Menu size={18} className="text-ink" />
        </button>
        <h1 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink truncate">
          {title}
        </h1>
      </div>

      <div className="flex items-center gap-2 sm:gap-3">
        {/* Search - hidden on mobile */}
        <div className="relative hidden lg:block">
          <input
            type="text"
            placeholder="Search programmes, trainees, skills..."
            className="w-64 h-9 pl-9 pr-3 text-sm font-dm bg-white border-2 border-ink rounded-lg outline-none focus:shadow-[2px_2px_0_#17140D] transition-shadow"
          />
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink/30" />
        </div>

        {/* Mobile search icon */}
        <button className="lg:hidden w-9 h-9 bg-white border-2 border-ink rounded-lg flex items-center justify-center hover:translate-x-[1px] hover:translate-y-[1px] transition-transform cursor-pointer">
          <Search size={18} className="text-ink" />
        </button>

        {/* Notification bell */}
        <button
          className="w-9 h-9 bg-white border-2 border-ink rounded-lg flex items-center justify-center hover:translate-x-[1px] hover:translate-y-[1px] transition-transform cursor-pointer relative"
          onClick={() => navigate('/alerts')}
        >
          <Bell size={18} className="text-ink" />
          {unreadCount > 0 && <div className="absolute -top-1 -right-1 w-4 h-4 bg-coral border-2 border-ink rounded-full flex items-center justify-center">
            <span className="text-[8px] font-bold text-white font-dm">{unreadCount > 9 ? '9+' : unreadCount}</span>
          </div>}
        </button>

        {/* User info - name hidden on small screens */}
        <div className="flex items-center gap-2">
          <div className="text-right hidden sm:block">
            <div className="text-xs font-bold font-dm text-ink leading-tight">
              {user?.full_name || 'User'}
            </div>
            <span
              className="text-[9px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded font-dm"
              style={{ backgroundColor: badgeColor.bg, color: badgeColor.text }}
            >
              {user?.role?.replace('_', ' ') || 'USER'}
            </span>
          </div>
          <div
            className="w-9 h-9 rounded-lg border-2 border-ink flex items-center justify-center"
            style={{ backgroundColor: '#FFC531' }}
          >
            <User size={18} className="text-ink" strokeWidth={2.5} />
          </div>
          <button
            onClick={() => { logout(); navigate('/login'); }}
            className="w-9 h-9 bg-white border-2 border-ink rounded-lg flex items-center justify-center hover:translate-x-[1px] hover:translate-y-[1px] transition-transform cursor-pointer"
            title="Sign out"
          >
            <LogOut size={16} className="text-ink" />
          </button>
        </div>
      </div>
    </header>
  );
}
