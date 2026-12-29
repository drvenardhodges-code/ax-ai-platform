"use client";

import { useState } from "react";
import { ArrowUp, AudioLines, ChevronDown, Code2, Compass, FileText, Globe2, ImagePlus, Menu, MessageSquare, Moon, Paperclip, Plus, Search, Sparkles, Sun, WandSparkles, X } from "lucide-react";
import AuthControl from "@/components/auth-control";

const tools = [
  { icon: Compass, name: "Explore", detail: "Find answers and ideas" },
  { icon: Search, name: "Research", detail: "Dig deeper into a topic" },
  { icon: FileText, name: "Write", detail: "Create and refine content" },
  { icon: Code2, name: "Code", detail: "Build and debug software" },
  { icon: ImagePlus, name: "Create", detail: "Turn ideas into visuals" }
];

export default function Home() {
  const [dark, setDark] = useState(true);
  const [message, setMessage] = useState("");
  const [active, setActive] = useState("Chat");
  const [sidebar, setSidebar] = useState(true);
  const [sent, setSent] = useState<string[]>([]);
  const [mode, setMode] = useState("AX Core");
  const [notice, setNotice] = useState("AX is ready for your ideas.");
  const send = () => {
    if (!message.trim()) return;
    setSent([...sent, message.trim()]);
    setMessage("");
    setNotice("Connect an AI provider to enable live responses.");
  };
  return (
    <main className={dark ? "shell dark" : "shell light"}>
      <aside className={sidebar ? "sidebar" : "sidebar hidden"}>
        <div className="brand"><div className="brand-mark">A<span>X</span></div><span className="brand-name">AX <small>INTELLIGENCE</small></span><button className="icon-btn close-sidebar" onClick={() => setSidebar(false)} aria-label="Close sidebar"><X size={17}/></button></div>
        <button className="new-chat" onClick={() => {setSent([]);setActive("Chat");setNotice("A fresh conversation. What's on your mind?");}}><Plus size={17}/> New conversation <span>⌘ K</span></button>
        <div className="side-label">WORKSPACE</div>
        {["Chat", "Discover", "Library"].map((item, i) => <button key={item} className={active === item ? "nav-item selected" : "nav-item"} onClick={() => setActive(item)}>{i===0?<MessageSquare size={17}/>:i===1?<Compass size={17}/>:<FileText size={17}/>} {item}</button>)}
        <div className="side-label tools-label">AI TOOLS</div>
        {tools.map(({icon: Icon,name,detail}) => <button key={name} className={active === name ? "tool-item selected" : "tool-item"} onClick={() => {setActive(name);setNotice(detail + ". Tell AX what you want to do.");}}><span className="tool-icon"><Icon size={16}/></span><span>{name}</span></button>)}
        <div className="sidebar-bottom"><div className="plan-card"><div className="plan-top"><Sparkles size={15}/> AX Free</div><p>Your workspace is just getting started.</p><div className="plan-line"><span/></div><small>Free foundation · Provider connection pending</small></div><button className="profile"><div className="avatar">A</div><span><b>AX Workspace</b><small>Free plan</small></span><ChevronDown size={15}/></button></div>
      </aside>
      <section className="main-panel">
        <header className="topbar"><div className="top-left">{!sidebar && <button className="icon-btn" onClick={() => setSidebar(true)} aria-label="Open sidebar"><Menu size={19}/></button>}<span className="breadcrumb">{active}</span><span className="slash">/</span><span className="muted">Workspace</span></div><div className="top-actions"><AuthControl/><span className="status"><i/> Systems ready</span><button className="icon-btn theme-toggle" onClick={() => setDark(!dark)} aria-label="Toggle theme">{dark?<Sun size={17}/>:<Moon size={17}/>}</button><div className="top-avatar">A</div></div></header>
        <div className="content">
          <div className="intro"><div className="eyebrow"><span className="eyebrow-line"/> YOUR INTELLIGENCE, AMPLIFIED</div><h1>Make room for<br/><span>what's possible.</span></h1><p>Think clearly. Create boldly. Get more done.<br className="desktop-break"/> One workspace for everything on your mind.</p></div>
          <div className="composer-wrap"><div className="composer"><textarea value={message} onChange={e=>setMessage(e.target.value)} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send();}}} placeholder="Ask AX anything, or tell it what you're working on..." rows={2}/><div className="composer-footer"><div className="composer-tools"><button className="round-tool" aria-label="Attach file" onClick={()=>setNotice("File uploads will be enabled in the next build.")}><Paperclip size={17}/></button><button className="mode-select" onClick={()=>setMode(mode==="AX Core"?"AX Reasoning":"AX Core")}><Sparkles size={14}/>{mode}<ChevronDown size={13}/></button></div><div className="composer-actions"><button className="round-tool" aria-label="Voice input" onClick={()=>setNotice("Voice input will be connected in a later build.")}><AudioLines size={17}/></button><button className="send-btn" onClick={send} aria-label="Send message"><ArrowUp size={18}/></button></div></div></div><div className="composer-hint">AX can make mistakes. Check important information.</div></div>
          {sent.length>0 && <div className="conversation"><div className="conversation-label">YOUR MESSAGE</div>{sent.map((s,i)=><div className="user-message" key={i}>{s}</div>)}<div className="system-note"><Sparkles size={16}/>{notice}</div></div>}
          {sent.length===0 && <><div className="section-heading"><span>START WITH A DIRECTION</span><span className="section-caption">A little inspiration</span></div><div className="tool-grid">{tools.slice(0,4).map(({icon:Icon,name,detail},i)=><button className="suggestion" key={name} onClick={()=>{setActive(name);setMessage(name==="Code"?"Help me build a clean, modern web application.":name==="Write"?"Help me write something compelling.":name==="Research"?"Research this topic for me: ":"Help me explore an idea: ");}}><div className={"suggestion-icon tone-"+i}><Icon size={18}/></div><b>{name}</b><span>{detail}</span><span className="suggestion-arrow">↗</span></button>)}</div><div className="bottom-note"><div className="note-icon"><WandSparkles size={16}/></div><div><b>A single space. Many possibilities.</b><span>Chat, research, write, code and create — all from AX.</span></div><Globe2 size={17} className="note-globe"/></div></>}
          <div className="notice">{notice}</div>
        </div>
        <footer className="footer"><span>AX INTELLIGENCE</span><span>BUILT FOR WHAT'S NEXT <span className="footer-dot">•</span> 2026</span></footer>
      </section>
    </main>
  );
}