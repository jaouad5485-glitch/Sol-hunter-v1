import React, { useState, useEffect, useRef } from 'react';
import { 
  Zap, 
  Target, 
  ShieldCheck, 
  Wallet, 
  Settings, 
  Terminal as TerminalIcon, 
  Activity, 
  Search,
  CheckCircle2,
  AlertTriangle,
  ArrowUpRight,
  ChevronRight,
  Layers,
  Database,
  Cpu
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

// --- Types ---
interface LogEntry {
  id: string;
  timestamp: string;
  level: 'info' | 'warn' | 'success' | 'error';
  module: string;
  message: string;
}

interface NewToken {
  id: string;
  name: string;
  symbol: string;
  mint: string;
  time: string;
  score: number;
}

// --- Mock Data ---
const MODULES = [
  { id: 'rust_fast', name: 'Rust Shredstream', file: 'main.rs', status: 'blazing' },
  { id: 'core', name: 'Core Engine', file: 'main.py', status: 'online' },
  { id: 'sources_sol', name: 'Solana Listener', file: 'solana_listener.py', status: 'scanning' },
  { id: 'sources_tg', name: 'Telegram Scraper', file: 'telegram_listener.py', status: 'waiting' },
  { id: 'analysis', name: 'Analysis Engine', file: 'engine.py', status: 'idle' },
  { id: 'execution', name: 'Trade Executor', file: 'executor.py', status: 'ready' },
  { id: 'wallet', name: 'Wallet Manager', file: 'manager.py', status: 'locked' },
  { id: 'config', name: 'Config Loader', file: 'config.py', status: 'loaded' },
  { id: 'data', name: 'Data Store', file: 'store.py', status: 'connected' },
  { id: 'ai_analyst', name: 'Gemini AI Analyst', file: 'gemini_analyzer.py', status: 'ready' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [tokens, setTokens] = useState<NewToken[]>([]);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Simulation of live activity
  useEffect(() => {
    const modules = ['TG_LSTNR', 'SOL_LSTNR', 'ANLYS', 'EXEC', 'CORE'];
    const interval = setInterval(() => {
      const isTG = Math.random() > 0.6;
      const newEntry: LogEntry = {
        id: Math.random().toString(36).substr(2, 9),
        timestamp: new Date().toLocaleTimeString([], { hour12: false }),
        level: Math.random() > 0.8 ? 'warn' : 'info',
        module: modules[Math.floor(Math.random() * modules.length)],
        message: isTG 
          ? `Scraping alpha channel ${Math.floor(Math.random() * 5 + 1)}...`
          : `System checking ${Math.random().toString(36).substr(2, 6)}...`
      };
      setLogs(prev => [newEntry, ...prev].slice(0, 50));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      if (Math.random() > 0.7) {
        const newToken: NewToken = {
          id: Math.random().toString(36).substr(2, 9),
          name: 'Token_' + Math.random().toString(36).substr(2, 4).toUpperCase(),
          symbol: Math.random().toString(36).substr(2, 3).toUpperCase(),
          mint: Math.random().toString(36).substr(2, 10),
          time: 'just now',
          score: Math.floor(Math.random() * 40) + 60
        };
        setTokens(prev => [newToken, ...prev].slice(0, 5));
      }
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen bg-brand-bg select-none font-sans overflow-hidden">
      {/* Sidebar */}
      <nav className="w-64 border-r border-white/5 flex flex-col items-center py-6 gap-8 bg-brand-card/50 backdrop-blur-xl">
        <div className="flex items-center gap-3 px-6 w-full">
          <div className="p-2 bg-brand-cyan/10 rounded-lg">
            <Zap className="w-6 h-6 text-brand-cyan" />
          </div>
          <h1 className="text-xl font-bold tracking-tighter text-white">SOLO HUNTER</h1>
        </div>

        <div className="flex flex-col w-full px-3 gap-1">
          <NavItem active={activeTab === 'dashboard'} onClick={() => setActiveTab('dashboard')} icon={<Activity size={18}/>} label="Dashboard" />
          <NavItem active={activeTab === 'scaffold'} onClick={() => setActiveTab('scaffold')} icon={<Layers size={18}/>} label="Architecture" />
          <NavItem active={activeTab === 'wallet'} onClick={() => setActiveTab('wallet')} icon={<Wallet size={18}/>} label="Wallet" />
          <NavItem active={activeTab === 'settings'} onClick={() => setActiveTab('settings')} icon={<Settings size={18}/>} label="Settings" />
        </div>

        <div className="mt-auto w-full px-6 py-4 border-t border-white/5 space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-500">Status</span>
            <span className="flex items-center gap-1.5 text-xs text-emerald-400">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
              Live Connection
            </span>
          </div>
          <button className="w-full py-2 bg-brand-cyan text-black font-bold text-sm rounded hover:bg-white transition-colors">
            START SESSION
          </button>
        </div>
      </nav>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-8 relative">
        <div className="max-w-6xl mx-auto">
          {activeTab === 'dashboard' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
              <header className="flex justify-between items-end">
                <div>
                  <h2 className="text-3xl font-bold text-white tracking-tight">Main Command</h2>
                  <p className="text-gray-500">Operational monitoring and real-time execution.</p>
                </div>
                <div className="flex bg-white/5 border border-white/10 rounded-lg p-1">
                   <button className="px-4 py-1.5 text-xs font-medium text-white bg-white/10 rounded">Global View</button>
                   <button className="px-4 py-1.5 text-xs font-medium text-gray-500 hover:text-white">Active Logs</button>
                </div>
              </header>

              {/* Stats Grid */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <StatCard label="Tkn Scanned" value="12,482" change="+12% / hr" icon={<Search size={16} className="text-brand-cyan"/>} />
                <StatCard label="Active Snipes" value="4" subValue="Wait list" icon={<Target size={16} className="text-brand-purple"/>} />
                <StatCard label="Success Rate" value="94.2%" change="Optimized" icon={<CheckCircle2 size={16} className="text-emerald-400"/>} />
                <StatCard label="Est. Profit" value="3.42 SOL" change="24h" icon={<ArrowUpRight size={16} className="text-emerald-400"/>} />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Left: New Tokens List */}
                <div className="lg:col-span-2 space-y-4">
                   <div className="flex items-center gap-2 mb-2">
                     <Cpu size={16} className="text-brand-cyan" />
                     <h3 className="text-sm font-bold uppercase tracking-widest text-gray-400">Incoming Feed</h3>
                   </div>
                   <div className="bg-brand-card border border-white/5 rounded-xl overflow-hidden">
                     <table className="w-full text-left text-sm border-collapse">
                       <thead>
                         <tr className="border-b border-white/5 bg-white/[0.02] text-gray-500 font-mono text-[10px] uppercase">
                           <th className="px-6 py-3">Token</th>
                           <th className="px-6 py-3">Mint Address</th>
                           <th className="px-6 py-3">Score</th>
                           <th className="px-6 py-3 text-right">Action</th>
                         </tr>
                       </thead>
                       <tbody className="divide-y divide-white/5">
                         {tokens.map((t) => (
                           <motion.tr key={t.id} initial={{ x: -20, opacity: 0 }} animate={{ x: 0, opacity: 1 }} className="hover:bg-white/[0.02] transition-colors group">
                             <td className="px-6 py-4">
                               <div className="flex flex-col">
                                 <span className="text-white font-semibold">{t.name}</span>
                                 <span className="text-xs text-brand-cyan font-mono">{t.symbol}</span>
                               </div>
                             </td>
                             <td className="px-6 py-4 font-mono text-xs text-gray-500 group-hover:text-gray-300">
                               {t.mint.slice(0, 12)}...
                             </td>
                             <td className="px-6 py-4">
                               <div className="flex items-center gap-2">
                                 <div className="h-1.5 flex-1 bg-white/5 rounded-full overflow-hidden w-24">
                                   <div className="h-full bg-brand-cyan" style={{ width: `${t.score}%` }}></div>
                                 </div>
                                 <span className="text-xs font-mono text-brand-cyan">{t.score}</span>
                               </div>
                             </td>
                             <td className="px-6 py-4 text-right">
                               <button className="text-[10px] uppercase tracking-wider font-bold border border-brand-cyan/20 px-3 py-1 rounded text-brand-cyan hover:bg-brand-cyan hover:text-black transition-all">Snipe</button>
                             </td>
                           </motion.tr>
                         ))}
                       </tbody>
                     </table>
                   </div>
                </div>

                {/* Right: Real-time Terminal */}
                <div className="space-y-4">
                  <div className="flex items-center gap-2 mb-2">
                     <TerminalIcon size={16} className="text-gray-400" />
                     <h3 className="text-sm font-bold uppercase tracking-widest text-gray-400">Live Logs</h3>
                   </div>
                  <div className="bg-black/80 border border-white/10 rounded-xl h-[400px] overflow-hidden flex flex-col font-mono text-[11px]">
                    <div className="p-3 border-b border-white/5 bg-white/5 flex gap-1.5">
                      <div className="w-2 h-2 rounded-full bg-red-500/50"></div>
                      <div className="w-2 h-2 rounded-full bg-yellow-500/50"></div>
                      <div className="w-2 h-2 rounded-full bg-green-500/50"></div>
                    </div>
                    <div className="flex-1 overflow-y-auto p-4 space-y-1.5 scrollbar-thin scrollbar-thumb-white/10" ref={scrollRef}>
                      <AnimatePresence>
                        {logs.map((log) => (
                          <motion.div key={log.id} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} className="flex gap-2 leading-relaxed">
                            <span className="text-gray-600">[{log.timestamp}]</span>
                            <span className={`font-bold ${log.level === 'warn' ? 'text-yellow-500' : 'text-brand-cyan'}`}>{log.module}</span>
                            <span className="text-gray-400">{log.message}</span>
                          </motion.div>
                        ))}
                      </AnimatePresence>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'scaffold' && (
            <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="space-y-8">
              <header>
                <h2 className="text-3xl font-bold text-white tracking-tight">System Architecture</h2>
                <p className="text-gray-500 italic">"solo-hunter-pro" — Modular Python Project Structure</p>
              </header>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                 {MODULES.map((m) => (
                   <div key={m.id} className="bg-brand-card border border-white/5 p-6 rounded-2xl relative overflow-hidden group hover:border-brand-cyan/30 transition-all">
                      <div className="absolute top-0 right-0 p-4 opacity-5 group-hover:opacity-10 transition-opacity">
                         <Database size={64} className="text-brand-cyan" />
                      </div>
                      <div className="flex items-start justify-between mb-4">
                        <div className="p-2 bg-white/5 rounded-lg">
                           {getModuleIcon(m.id)}
                        </div>
                        <span className="text-[10px] font-mono p-1 px-2 border border-brand-cyan/20 text-brand-cyan rounded">Active</span>
                      </div>
                      <h4 className="text-white font-bold text-lg">{m.name}</h4>
                      <p className="text-xs text-gray-500 font-mono mt-1">/{m.file}</p>
                      
                      <div className="mt-4 pt-4 border-t border-white/5">
                        <ul className="space-y-2">
                           <li className="flex items-center gap-2 text-xs text-gray-400">
                             <ChevronRight size={12} className="text-brand-cyan" />
                             <span>Async Event Loop Ready</span>
                           </li>
                           <li className="flex items-center gap-2 text-xs text-gray-400">
                             <ChevronRight size={12} className="text-brand-cyan" />
                             <span>Production Docstrings</span>
                           </li>
                        </ul>
                      </div>
                   </div>
                 ))}
              </div>

              <div className="bg-brand-cyan/5 border border-brand-cyan/20 p-6 rounded-2xl">
                 <div className="flex gap-4 items-center">
                    <ShieldCheck className="text-brand-cyan" />
                    <div>
                       <h5 className="text-white font-bold">Project Scaffold Generated</h5>
                       <p className="text-sm text-gray-400">All directory paths and file templates have been created in the local file system under <code className="text-brand-cyan">/solo-hunter-pro/</code>.</p>
                    </div>
                 </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'wallet' && (
             <div className="flex flex-col items-center justify-center py-24 text-center space-y-6">
                <div className="p-6 bg-white/5 rounded-full border border-white/10 animate-pulse">
                  <Wallet size={64} className="text-gray-600" />
                </div>
                <div className="space-y-2">
                  <h2 className="text-2xl font-bold text-white">Wallet Connection Encrypted</h2>
                  <p className="max-w-md text-gray-500">The wallet module is isolated in the backend core. For security, private keys are never exposed to the frontend.</p>
                </div>
                <div className="flex gap-4">
                  <button className="px-8 py-2 bg-white text-black font-bold rounded">Connect Phantom</button>
                  <button className="px-8 py-2 border border-white/10 text-white font-bold rounded">Manual Key</button>
                </div>
             </div>
          )}

          {activeTab === 'settings' && (
             <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <section className="space-y-4">
                   <h3 className="text-xl font-bold text-white">Sniper Settings</h3>
                   <div className="space-y-4 bg-brand-card p-6 border border-white/5 rounded-2xl">
                      <InputGroup label="Snipe Amount (SOL)" value="0.1" />
                      <InputGroup label="Max Slippage (%)" value="5.0" />
                      <InputGroup label="Priority Fee" value="0.0005" />
                   </div>
                </section>
                <section className="space-y-4">
                   <h3 className="text-xl font-bold text-white">Advanced Filter</h3>
                   <div className="space-y-4 bg-brand-card p-6 border border-white/5 rounded-2xl">
                      <ToggleGroup label="RugCheck Verification" active={true} />
                      <ToggleGroup label="Freeze Authority Check" active={true} />
                      <ToggleGroup label="LP Burnt Required" active={false} />
                   </div>
                </section>
             </div>
          )}
        </div>
      </main>

      {/* Decorative Gradient Overlay */}
      <div className="fixed top-0 right-0 w-[500px] h-[500px] bg-brand-cyan/5 blur-[120px] pointer-events-none rounded-full -translate-y-1/2 translate-x-1/2"></div>
      <div className="fixed bottom-0 left-0 w-[500px] h-[500px] bg-brand-purple/5 blur-[120px] pointer-events-none rounded-full translate-y-1/2 -translate-x-1/2"></div>
    </div>
  );
}

function NavItem({ active, onClick, icon, label }: { active: boolean, onClick: () => void, icon: React.ReactNode, label: string }) {
  return (
    <button 
      onClick={onClick}
      className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${active ? 'bg-white/10 text-brand-cyan' : 'text-gray-500 hover:text-white hover:bg-white/5'}`}
    >
      {icon}
      <span className="text-sm font-medium">{label}</span>
      {active && <motion.div layoutId="nav-pill" className="ml-auto w-1 h-4 bg-brand-cyan rounded-full" />}
    </button>
  );
}

function StatCard({ label, value, change, icon, subValue }: { label: string, value: string, change?: string, icon: React.ReactNode, subValue?: string }) {
  return (
    <div className="bg-brand-card border border-white/5 p-5 rounded-2xl hover:border-white/10 transition-colors">
      <div className="flex items-center justify-between mb-3 text-gray-500">
        <span className="text-xs font-bold uppercase tracking-widest">{label}</span>
        {icon}
      </div>
      <div className="flex items-baseline gap-2">
        <span className="text-2xl font-bold text-white">{value}</span>
        {change && <span className="text-[10px] font-bold text-emerald-400">{change}</span>}
        {subValue && <span className="text-xs text-gray-600">{subValue}</span>}
      </div>
    </div>
  );
}

function InputGroup({ label, value }: { label: string, value: string }) {
  return (
    <div className="space-y-2">
      <label className="text-xs text-gray-500 uppercase font-bold tracking-wider">{label}</label>
      <input type="text" defaultValue={value} className="w-full bg-black border border-white/10 px-4 py-2 rounded-lg text-white font-mono focus:border-brand-cyan outline-none transition-colors" />
    </div>
  );
}

function ToggleGroup({ label, active }: { label: string, active: boolean }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-sm text-gray-300">{label}</span>
      <button className={`w-10 h-5 rounded-full relative transition-colors ${active ? 'bg-brand-cyan' : 'bg-white/10'}`}>
        <div className={`absolute top-1 w-3 h-3 rounded-full bg-white transition-all ${active ? 'right-1' : 'left-1'}`}></div>
      </button>
    </div>
  );
}

function getModuleIcon(id: string) {
  switch(id) {
    case 'core': return <Cpu size={20} className="text-brand-cyan" />;
    case 'sources': return <Activity size={20} className="text-brand-cyan" />;
    case 'analysis': return <Target size={20} className="text-brand-cyan" />;
    case 'execution': return <Zap size={20} className="text-brand-cyan" />;
    case 'wallet': return <Wallet size={20} className="text-brand-cyan" />;
    case 'config': return <Settings size={20} className="text-brand-cyan" />;
    default: return <Database size={20} className="text-brand-cyan" />;
  }
}
