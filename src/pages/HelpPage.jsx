import React from 'react';
import { DashboardDecorations } from '../components/MemphisShapes';
import { HelpCircle } from 'lucide-react';

export default function HelpPage() {
  return (
    <div className="">
      <div className="relative mb-8">
        <DashboardDecorations />
        <div className="relative" style={{ zIndex: 1 }}>
          <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
            Help
          </h1>
        </div>
      </div>
      <div className="memphis-card-static p-8 text-center">
        <HelpCircle size={48} className="text-ink/20 mx-auto mb-4" />
        <h3 className="font-bricolage font-extrabold text-xl text-ink mb-2">Need Help?</h3>
        <p className="text-sm text-ink/50 font-dm mb-4">
          Use the AI assistant (bottom-right button) to ask questions, or check the documentation.
        </p>
        <button className="memphis-btn btn-ai">
          Ask SkillLink AI
        </button>
      </div>
    </div>
  );
}
