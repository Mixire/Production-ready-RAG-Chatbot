import React, { useState, useEffect } from 'react';
import { v4 as uuidv4 } from 'uuid';
import ChatInterface from './components/ChatInterface';
import { queryApi, listDocumentsApi, ingestApi, deleteDocumentApi } from './services/api';
import { Upload, FileText, Trash2, Shield, Plus, X, Menu, Search, Sun, Moon } from 'lucide-react';

function App() {
  const [sessionId] = useState(uuidv4());
  const [documents, setDocuments] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isDarkMode, setIsDarkMode] = useState(
    localStorage.getItem('theme') === 'dark' || 
    (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)
  );

  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkMode]);

  const fetchDocuments = async () => {
    try {
      const data = await listDocumentsApi();
      setDocuments(data.documents);
    } catch (error) {
      console.error('Failed to fetch documents', error);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setIsUploading(true);
    try {
      await ingestApi(file);
      await fetchDocuments();
    } catch (error) {
      alert('Upload failed: ' + error.message);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (filename) => {
    if (!confirm(`Delete ${filename}?`)) return;
    try {
      await deleteDocumentApi(filename);
      if (selectedDoc === filename) setSelectedDoc(null);
      await fetchDocuments();
    } catch (error) {
      alert('Delete failed');
    }
  };

  return (
    <div className="flex h-screen bg-[#f0f4f8] dark:bg-[#131314] text-[#3c4043] dark:text-[#e3e3e3] font-sans transition-colors duration-300">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-80' : 'w-0'} bg-[#ffffff] dark:bg-[#1e1f20] border-r border-[#dadce0] dark:border-[#444746] flex flex-col transition-all duration-300 overflow-hidden relative shadow-sm`}>
        <div className="p-6 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="bg-gradient-to-tr from-[#1a73e8] to-[#a142f4] p-1.5 rounded-lg">
              <Shield className="text-white w-5 h-5" />
            </div>
            <div>
              <h1 className="text-sm font-bold tracking-tight text-[#202124] dark:text-white">Doc Intelligence</h1>
              <p className="text-[10px] text-[#5f6368] dark:text-[#c4c7c5] font-medium uppercase tracking-wider">Enterprise RAG</p>
            </div>
          </div>
        </div>

        <div className="px-4 mb-4">
          <label className="flex items-center justify-center w-full gap-2 py-2.5 px-4 bg-[#e8f0fe] dark:bg-[#004a77]/30 text-[#1a73e8] dark:text-[#7fcfff] rounded-xl border border-[#d2e3fc] dark:border-[#004a77] hover:bg-[#d2e3fc] dark:hover:bg-[#004a77]/50 cursor-pointer transition-all active:scale-[0.98]">
            <Plus size={18} />
            <span className="text-xs font-semibold">Add Source</span>
            <input type="file" className="hidden" onChange={handleUpload} disabled={isUploading} />
          </label>
        </div>

        <div className="flex-1 overflow-y-auto px-4 space-y-6">
          <div>
            <div className="flex items-center justify-between mb-3 px-1">
              <h3 className="text-[11px] font-bold text-[#5f6368] dark:text-[#9aa0a6] uppercase tracking-widest">Sources</h3>
              <span className="text-[10px] bg-[#f1f3f4] dark:bg-[#3c4043] text-[#5f6368] dark:text-[#e3e3e3] px-2 py-0.5 rounded-full font-bold">{documents.length}</span>
            </div>
            
            <div className="space-y-1">
              {documents.map((doc) => (
                <div 
                  key={doc.filename} 
                  onClick={() => setSelectedDoc(doc.filename)}
                  className={`group flex items-center justify-between p-2.5 rounded-xl cursor-pointer transition-all ${
                    selectedDoc === doc.filename 
                      ? 'bg-[#e8f0fe] dark:bg-[#004a77]/40 border border-[#d2e3fc] dark:border-[#004a77]' 
                      : 'hover:bg-[#f8f9fa] dark:hover:bg-[#3c4043]/50 border border-transparent'
                  }`}
                >
                  <div className="flex items-center gap-3 overflow-hidden">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${
                      selectedDoc === doc.filename ? 'bg-white dark:bg-[#1e1f20] text-[#1a73e8] dark:text-[#7fcfff] shadow-sm' : 'bg-[#f1f3f4] dark:bg-[#3c4043] text-[#5f6368] dark:text-[#9aa0a6]'
                    }`}>
                      <FileText size={16} />
                    </div>
                    <span className={`text-[13px] truncate ${selectedDoc === doc.filename ? 'font-semibold text-[#185abc] dark:text-[#c4c7c5]' : 'text-[#3c4043] dark:text-[#e3e3e3]'}`}>
                      {doc.filename}
                    </span>
                  </div>
                  <button 
                    onClick={(e) => { e.stopPropagation(); handleDelete(doc.filename); }} 
                    className="opacity-0 group-hover:opacity-100 text-[#dadce0] dark:text-[#5f6368] hover:text-[#d93025] dark:hover:text-[#f28b82] transition-all p-1"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))}
              {documents.length === 0 && (
                <div className="py-10 text-center space-y-2">
                  <div className="bg-gray-50 dark:bg-[#3c4043] w-10 h-10 rounded-full flex items-center justify-center mx-auto">
                     <Plus className="text-gray-300 dark:text-[#5f6368]" size={20} />
                  </div>
                  <p className="text-[11px] text-gray-400 dark:text-[#9aa0a6] font-medium italic px-4">No documents ingested.</p>
                </div>
              )}
            </div>
          </div>

          {selectedDoc && (
            <div className="pt-4 border-t border-gray-100 dark:border-[#444746] animate-in fade-in slide-in-from-bottom-2 duration-300">
               <div className="flex items-center justify-between mb-3 px-1">
                  <h3 className="text-[11px] font-bold text-[#5f6368] dark:text-[#9aa0a6] uppercase tracking-widest">Document Preview</h3>
                  <button onClick={() => setSelectedDoc(null)} className="text-gray-300 dark:text-[#5f6368] hover:text-gray-500 transition-colors">
                    <X size={14} />
                  </button>
               </div>
               <div className="h-[320px] bg-gray-50 dark:bg-[#131314] rounded-2xl border border-gray-100 dark:border-[#444746] overflow-hidden shadow-inner relative group">
                  <iframe 
                    src={`${API_BASE_URL}/previews/${encodeURIComponent(selectedDoc)}#toolbar=0&navpanes=0`} 
                    className="w-full h-full border-none opacity-90 dark:opacity-80 contrast-[0.95] grayscale-[0.1] dark:invert"
                    title="Document Preview"
                  />
               </div>
            </div>
          )}
        </div>

        <div className="p-4 border-t border-[#dadce0] dark:border-[#444746] bg-gray-50/50 dark:bg-[#1e1f20]/50">
          <div className="flex items-center gap-2">
             <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
             <p className="text-[10px] text-[#5f6368] dark:text-[#9aa0a6] font-bold uppercase tracking-tight">System Ready</p>
          </div>
          <p className="text-[9px] text-[#dadce0] dark:text-[#5f6368] mt-1 truncate">Session: {sessionId}</p>
        </div>
      </div>

      {/* Toggle Sidebar Button */}
      {!sidebarOpen && (
        <button 
          onClick={() => setSidebarOpen(true)}
          className="fixed left-6 top-6 z-50 bg-white p-2.5 rounded-full shadow-lg border border-gray-100 hover:bg-gray-50 transition-all active:scale-95"
        >
          <Menu size={20} className="text-gray-600" />
        </button>
      )}

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col h-full bg-[#ffffff] dark:bg-[#131314] md:m-2 md:rounded-3xl md:shadow-xl md:border md:border-[#dadce0] dark:md:border-[#444746] overflow-hidden relative">
        <header className="h-16 border-b border-[#f1f3f4] dark:border-[#444746] flex items-center px-6 justify-between shrink-0 bg-white/80 dark:bg-[#131314]/80 backdrop-blur-md sticky top-0 z-10">
           <div className="flex items-center gap-4">
              {sidebarOpen && (
                <button onClick={() => setSidebarOpen(false)} className="text-[#5f6368] dark:text-[#9aa0a6] hover:text-[#202124] dark:hover:text-white transition-colors">
                  <Menu size={20} />
                </button>
              )}
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-[#1a73e8] shadow-[0_0_8px_rgba(26,115,232,0.4)]" />
                <h2 className="text-sm font-semibold text-[#3c4043] dark:text-[#e3e3e3]">Chat with Knowledge</h2>
              </div>
           </div>
           <div className="flex items-center gap-3">
              <button 
                onClick={() => setIsDarkMode(!isDarkMode)}
                className="p-2 rounded-full hover:bg-[#f1f3f4] dark:hover:bg-[#3c4043] text-[#5f6368] dark:text-[#9aa0a6] transition-all active:scale-95"
              >
                {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
              </button>
              <button className="text-[#5f6368] dark:text-[#9aa0a6] hover:text-[#202124] dark:hover:text-white p-2"><Search size={18} /></button>
              <div className="h-8 w-8 rounded-full bg-gradient-to-tr from-[#1a73e8] to-[#a142f4] flex items-center justify-center text-white text-xs font-bold shadow-md border-2 border-white dark:border-[#131314]">MS</div>
           </div>
        </header>
        
        <main className="flex-1 overflow-hidden">
          <ChatInterface 
            sessionId={sessionId} 
            onQuery={(query) => queryApi(query, sessionId)} 
          />
        </main>
      </div>
    </div>
  );
}

export default App;
