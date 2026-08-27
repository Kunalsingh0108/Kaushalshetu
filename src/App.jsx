import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Programmes from './pages/Programmes';
import ProgrammeDetails from './pages/ProgrammeDetails';
import Trainees from './pages/Trainees';
import TraineeDetails from './pages/TraineeDetails';
import Employment from './pages/Employment';
import SkillGaps from './pages/SkillGaps';
import AIInsights from './pages/AIInsights';
import Alerts from './pages/Alerts';
import Reports from './pages/Reports';
import SettingsPage from './pages/SettingsPage';
import HelpPage from './pages/HelpPage';
import TrainerFeedbackRequests from './pages/TrainerFeedbackRequests';
import TrainerAddTrainee from './pages/TrainerAddTrainee';
import EmployerFeedbackRequests from './pages/EmployerFeedbackRequests';
import EmployerFeedbackForm from './pages/EmployerFeedbackForm';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/state/dashboard" replace />} />

            {/* State Admin / Super Admin routes */}
            <Route path="state/dashboard" element={<Dashboard />} />

            {/* District Admin routes */}
            <Route path="district/dashboard" element={<Dashboard />} />

            {/* Trainer routes */}
            <Route path="trainer/dashboard" element={<Dashboard />} />

            {/* Employer routes */}
            <Route path="employer/dashboard" element={<Dashboard />} />

            {/* Shared routes */}
            <Route path="programmes" element={<Programmes />} />
            <Route path="programmes/:id" element={<ProgrammeDetails />} />
            <Route path="trainees" element={<Trainees />} />
            <Route path="trainees/:id" element={<TraineeDetails />} />
            <Route path="employment" element={<Employment />} />
            <Route path="skill-gaps" element={<SkillGaps />} />
            <Route path="ai-insights" element={<AIInsights />} />
            <Route path="alerts" element={<Alerts />} />
            <Route path="reports" element={<Reports />} />
            <Route path="trainer/feedback-requests" element={<TrainerFeedbackRequests />} />
            <Route path="trainer/add-trainee" element={<TrainerAddTrainee />} />
            <Route path="employer/feedback-requests" element={<EmployerFeedbackRequests />} />
            <Route path="employer/feedback/:requestId" element={<EmployerFeedbackForm />} />
            <Route path="settings" element={<SettingsPage />} />
            <Route path="help" element={<HelpPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
