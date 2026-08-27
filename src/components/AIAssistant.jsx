import React, { useState } from 'react';
import { Sparkles, X, Send, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const suggestedQuestions = [
  'Why did placement fall in Maharashtra?',
  'Which programmes need attention?',
  'What skills are in highest demand?',
  'How is the Cloud Computing programme performing?',
];

const sampleResponse = {
  question: 'Why did placement fall in Maharashtra?',
  answer: 'Placement in Maharashtra decreased by 12% in Q3, primarily because training coverage in two high-demand skill categories — cloud architecture and data engineering — is below industry demand at Maharashtra centres.',
  actions: [
    { label: 'View skill gaps', to: '/skill-gaps' },
    { label: 'View Maharashtra programmes', to: '/programmes' },
  ],
};

export default function AIAssistant() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const navigate = useNavigate();

  const handleSend = () => {
    if (!input.trim()) return;
    setMessages([...messages,
      { type: 'user', text: input },
      { type: 'ai', text: sampleResponse.answer, actions: sampleResponse.actions }
    ]);
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <>
      {/* Floating button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed bottom-6 right-6 z-50 flex items-center gap-2 px-5 py-3 bg-violet text-white font-bold font-dm text-sm border-3 border-ink rounded-2xl cursor-pointer hover:translate-x-[2px] hover:translate-y-[2px] transition-all"
        style={{ boxShadow: '5px 5px 0 #17140D' }}
      >
        {isOpen ? <X size={18} /> : <Sparkles size={18} />}
        {isOpen ? 'Close' : 'Ask KaushalSetu'}
      </button>

      {/* Side panel */}
      {isOpen && (
        <div
          className="fixed top-0 right-0 h-full w-[380px] bg-white border-l-3 border-ink z-40 flex flex-col animate-fade-in"
          style={{ boxShadow: '-8px 0 0 #17140D' }}
        >
          {/* Header */}
          <div className="p-4 border-b-3 border-ink flex items-center justify-between" style={{ backgroundColor: '#F5EFE2' }}>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-violet rounded-lg flex items-center justify-center border-2 border-ink">
                <Sparkles size={16} className="text-white" />
              </div>
              <div>
                <div className="font-bricolage font-extrabold text-sm text-ink">Ask KaushalSetu</div>
                <div className="text-[10px] font-dm text-ink/40">AI Intelligence Assistant</div>
              </div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              className="w-8 h-8 bg-white border-2 border-ink rounded-lg flex items-center justify-center cursor-pointer hover:translate-x-[1px] hover:translate-y-[1px] transition-transform"
            >
              <X size={16} />
            </button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 ? (
              <div className="text-center py-8">
                <div className="w-16 h-16 mx-auto mb-4 bg-violet/10 rounded-2xl border-2 border-violet flex items-center justify-center">
                  <Sparkles size={28} className="text-violet" />
                </div>
                <h4 className="font-bricolage font-extrabold text-lg text-ink mb-2">
                  Ask anything about KaushalSetu
                </h4>
                <p className="text-sm text-ink/50 font-dm mb-6">
                  AI-powered insights about programmes, trainees, and employment outcomes.
                </p>
                <div className="space-y-2">
                  {suggestedQuestions.map((q) => (
                    <button
                      key={q}
                      onClick={() => { setInput(q); }}
                      className="w-full text-left p-3 bg-cream border-2 border-ink rounded-xl text-sm font-dm text-ink hover:translate-x-[1px] hover:translate-y-[1px] transition-all cursor-pointer"
                      style={{ boxShadow: '3px 3px 0 #17140D' }}
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg, i) => (
                <div key={i} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[90%] p-3 rounded-xl border-2 border-ink text-sm font-dm ${
                      msg.type === 'user'
                        ? 'bg-teal text-white'
                        : 'bg-cream text-ink'
                    }`}
                    style={{ boxShadow: '3px 3px 0 #17140D' }}
                  >
                    <p className="leading-relaxed">{msg.text}</p>
                    {msg.actions && (
                      <div className="mt-3 pt-3 border-t border-ink/10 space-y-2">
                        {msg.actions.map((action) => (
                          <button
                            key={action.label}
                            onClick={() => { navigate(action.to); setIsOpen(false); }}
                            className="memphis-chip bg-white text-ink cursor-pointer hover:translate-x-[1px] hover:translate-y-[1px] transition-transform text-xs"
                          >
                            {action.label} <ArrowRight size={12} />
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          {/* Input */}
          <div className="p-4 border-t-3 border-ink" style={{ backgroundColor: '#F5EFE2' }}>
            <div className="flex gap-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask about programmes, skills, outcomes..."
                className="flex-1 h-10 px-4 text-sm font-dm bg-white border-2 border-ink rounded-lg outline-none focus:shadow-[2px_2px_0_#17140D] transition-shadow"
              />
              <button
                onClick={handleSend}
                className="w-10 h-10 bg-coral text-white border-2 border-ink rounded-lg flex items-center justify-center cursor-pointer hover:translate-x-[1px] hover:translate-y-[1px] transition-transform"
                style={{ boxShadow: '3px 3px 0 #17140D' }}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
