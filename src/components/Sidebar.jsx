import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, BookOpen, Users, Briefcase,
  Target, Bell, FileText, Settings,
  HelpCircle, ChevronLeft, ChevronRight, Zap,
  Lightbulb, X, MessageSquare
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const roleNavConfig = {
  SUPER_ADMIN: {
    navItems: [
      { to: '/state/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/programmes', label: 'Programmes', icon: BookOpen },
      { to: '/trainees', label: 'Trainees', icon: Users },
      { to: '/trainer/add-trainee', label: 'Add Trainee', icon: Users },
      { to: '/employment', label: 'Employment', icon: Briefcase },
      { to: '/skill-gaps', label: 'Skill Gaps', icon: Target },
      { to: '/alerts', label: 'Alerts', icon: Bell },
      { to: '/ai-insights', label: 'Recommendations', icon: Lightbulb },
    ],
    bottomItems: [
      { to: '/settings', label: 'Settings', icon: Settings },
      { to: '/help', label: 'Help', icon: HelpCircle },
    ],
  },
  STATE_ADMIN: {
    navItems: [
      { to: '/state/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/programmes', label: 'Programmes', icon: BookOpen },
      { to: '/employment', label: 'Employment', icon: Briefcase },
      { to: '/skill-gaps', label: 'Skill Gaps', icon: Target },
      { to: '/alerts', label: 'Alerts', icon: Bell },
      { to: '/ai-insights', label: 'Recommendations', icon: Lightbulb },
    ],
    bottomItems: [
      { to: '/settings', label: 'Settings', icon: Settings },
      { to: '/help', label: 'Help', icon: HelpCircle },
    ],
  },
  DISTRICT_ADMIN: {
    navItems: [
      { to: '/district/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/programmes', label: 'Programmes', icon: BookOpen },
      { to: '/trainees', label: 'Trainees', icon: Users },
      { to: '/trainer/add-trainee', label: 'Add Trainee', icon: Users },
      { to: '/skill-gaps', label: 'Skill Gaps', icon: Target },
      { to: '/alerts', label: 'Alerts', icon: Bell },
    ],
    bottomItems: [
      { to: '/help', label: 'Help', icon: HelpCircle },
    ],
  },
  TRAINER: {
    navItems: [
      { to: '/trainer/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/programmes', label: 'My Programmes', icon: BookOpen },
      { to: '/trainees', label: 'Trainees', icon: Users },
      { to: '/trainer/add-trainee', label: 'Add Trainee', icon: Users },
      { to: '/trainer/feedback-requests', label: 'Feedback Requests', icon: MessageSquare },
    ],
    bottomItems: [
      { to: '/help', label: 'Help', icon: HelpCircle },
    ],
  },
  EMPLOYER: {
    navItems: [
      { to: '/employer/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/employment', label: 'My Employees', icon: Briefcase },
      { to: '/employer/feedback-requests', label: 'Feedback Requests', icon: MessageSquare },
    ],
    bottomItems: [
      { to: '/help', label: 'Help', icon: HelpCircle },
    ],
  },
};

export default function Sidebar({ isOpen, onToggle, onClose }) {
  const location = useLocation();
  const { userRole } = useAuth();
  const config = roleNavConfig[userRole] || roleNavConfig.STATE_ADMIN;

  // Close sidebar on navigation (mobile)
  const handleNavClick = () => {
    if (window.innerWidth < 1024) {
      onClose();
    }
  };

  return (
    <>
      {/* Desktop sidebar - always visible */}
      <aside
        className="hidden lg:flex fixed top-0 left-0 h-screen flex-col border-r-3 border-ink z-40"
        style={{
          width: 240,
          minWidth: 240,
          backgroundColor: '#F5EFE2',
        }}
      >
        <SidebarContent config={config} location={location} onNavClick={handleNavClick} />
      </aside>

      {/* Mobile sidebar - drawer */}
      <aside
        className={`lg:hidden fixed top-0 left-0 h-screen flex flex-col border-r-3 border-ink z-50 transition-transform duration-300 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        style={{
          width: 280,
          minWidth: 280,
          backgroundColor: '#F5EFE2',
        }}
      >
        {/* Close button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 w-8 h-8 bg-white border-2 border-ink rounded-lg flex items-center justify-center cursor-pointer hover:translate-x-[1px] hover:translate-y-[1px] transition-transform z-10"
        >
          <X size={16} />
        </button>
        <SidebarContent config={config} location={location} onNavClick={handleNavClick} />
      </aside>
    </>
  );
}

function SidebarContent({ config, location, onNavClick }) {
  return (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className="p-4 flex items-center gap-3">
        <div
          className="w-10 h-10 rounded-xl flex items-center justify-center border-3 border-ink flex-shrink-0"
          style={{
            backgroundColor: '#FFC531',
            boxShadow: '4px 4px 0 #17140D',
          }}
        >
          <Zap size={22} className="text-ink" strokeWidth={2.5} />
        </div>
        <div className="overflow-hidden">
          <div className="font-bricolage font-extrabold text-base text-ink leading-tight">
            KAUSHALSETU
          </div>
          <div className="text-[10px] font-dm font-bold text-ink/40 uppercase tracking-wider">
            Skill-to-Employment Intelligence
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-2 space-y-1 overflow-y-auto">
        {config.navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.to ||
            (item.to !== '/state/dashboard' && item.to !== '/district/dashboard' &&
             item.to !== '/trainer/dashboard' && item.to !== '/employer/dashboard' &&
             location.pathname.startsWith(item.to));

          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={onNavClick}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-bold font-dm transition-all duration-150 no-underline ${
                isActive
                  ? 'bg-teal text-white border-2 border-ink'
                  : 'text-ink hover:bg-ink/5 border-2 border-transparent'
              }`}
              style={isActive ? { boxShadow: '3px 3px 0 #17140D' } : {}}
            >
              <Icon size={18} strokeWidth={2.5} className="flex-shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Bottom items */}
      <div className="px-3 py-3 border-t-2 border-ink/10 space-y-1">
        {config.bottomItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.to;

          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={onNavClick}
              className={`flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-bold font-dm transition-all duration-150 no-underline ${
                isActive
                  ? 'bg-ink/10 text-ink border-2 border-ink'
                  : 'text-ink/50 hover:text-ink hover:bg-ink/5 border-2 border-transparent'
              }`}
            >
              <Icon size={18} strokeWidth={2} className="flex-shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </div>
    </div>
  );
}
