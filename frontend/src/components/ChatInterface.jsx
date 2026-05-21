import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles, User, Database } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

const ChatInterface = ({ sessionId, onQuery }) => {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const data = await onQuery(input);
      const assistantMessage = {
        role: 'assistant',
        content: data.answer,
        citations: data.citations,
        route: data.route_used,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Error: Could not reach the server.' },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto w-full transition-colors duration-300">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-8">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center space-y-4 opacity-40 dark:opacity-20 py-20">
            <Sparkles className="w-12 h-12 text-[#1a73e8]" />
            <div>
              <h2 className="text-2xl font-semibold text-[#202124] dark:text-white">How can I help you today?</h2>
              <p className="text-sm dark:text-[#c4c7c5]">Ask anything about your ingested documents.</p>
            </div>
          </div>
        )}
        
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex w-full animate-in fade-in slide-in-from-bottom-2 duration-300 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`flex gap-4 max-w-[85%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 mt-1 shadow-sm ${
                msg.role === 'user' ? 'bg-[#e8f0fe] dark:bg-[#004a77]/30 text-[#1a73e8]' : 'bg-gradient-to-tr from-[#1a73e8] to-[#a142f4] text-white'
              }`}>
                {msg.role === 'user' ? <User size={16} /> : <Sparkles size={16} />}
              </div>
              
              <div className={`p-4 rounded-2xl shadow-sm ${
                msg.role === 'user' 
                  ? 'bg-[#1a73e8] text-white rounded-tr-none' 
                  : 'bg-[#f8f9fa] dark:bg-[#1e1f20] border border-[#dadce0] dark:border-[#444746] rounded-tl-none text-[#3c4043] dark:text-[#e3e3e3]'
              }`}>
                <ReactMarkdown className={`prose prose-sm max-w-none ${msg.role === 'user' ? 'prose-invert' : 'dark:prose-invert'}`}>
                  {msg.content}
                </ReactMarkdown>
                
                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-gray-100 dark:border-[#444746] space-y-2">
                    <p className="text-[10px] font-bold text-[#5f6368] dark:text-[#9aa0a6] uppercase tracking-widest flex items-center gap-1">
                      <Database size={10} /> Sources
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {msg.citations.map((c, i) => (
                        <div key={i} className="text-[10px] px-2 py-1 rounded bg-[#f1f3f4] dark:bg-[#3c4043] border border-[#dadce0] dark:border-[#444746] text-[#5f6368] dark:text-[#c4c7c5] hover:bg-[#e8eaed] dark:hover:bg-[#444746] cursor-help transition-colors" title={c.chunk_text}>
                          {c.source_filename} (p. {c.page_number})
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                
                {msg.route && (
                   <div className={`mt-2 text-[10px] font-medium opacity-50 uppercase tracking-tighter ${msg.role === 'user' ? 'text-blue-100' : 'text-[#5f6368] dark:text-[#9aa0a6]'}`}>
                     Route: {msg.route}
                   </div>
                )}
              </div>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="flex gap-4 animate-pulse">
               <div className="w-8 h-8 rounded-full bg-white dark:bg-[#1e1f20] border dark:border-[#444746] shadow-sm shrink-0" />
               <div className="h-12 w-48 bg-[#f1f3f4] dark:bg-[#3c4043] rounded-2xl rounded-tl-none" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-6">
        <form 
          onSubmit={handleSubmit} 
          className="relative bg-white dark:bg-[#1e1f20] rounded-3xl shadow-xl border border-[#dadce0] dark:border-[#444746] overflow-hidden flex items-end p-2 transition-all focus-within:ring-4 focus-within:ring-[#e8f0fe] dark:focus-within:ring-[#004a77]/30 focus-within:border-[#1a73e8]"
        >
          <textarea
            rows="1"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            placeholder="Ask a question about your sources..."
            className="flex-1 max-h-40 bg-transparent border-none focus:ring-0 text-sm py-3 px-4 resize-none outline-none text-[#3c4043] dark:text-[#e3e3e3]"
            disabled={isLoading}
          />
          <button
            type="submit"
            className="mb-1 mr-1 bg-gradient-to-tr from-[#1a73e8] to-[#a142f4] text-white p-2.5 rounded-full hover:shadow-lg disabled:opacity-30 disabled:grayscale transition-all shadow-md active:scale-95"
            disabled={isLoading || !input.trim()}
          >
            {isLoading ? <Loader2 className="animate-spin h-5 w-5" /> : <Send size={20} />}
          </button>
        </form>
        <p className="mt-3 text-center text-[10px] text-[#5f6368] dark:text-[#9aa0a6] font-medium tracking-tight">
          Enterprise Document Intelligence
        </p>
      </div>
    </div>
  );
};

export default ChatInterface;
