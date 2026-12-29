"use client";

import { useEffect, useState } from "react";
import type { User } from "@supabase/supabase-js";
import { supabase } from "@/lib/supabase/client";
import { ArrowUp, AudioLines, ChevronDown, Code2, Compass, FileText, Globe2, ImagePlus, Menu, MessageSquare, Moon, Paperclip, Plus, Search, Sparkles, Sun, WandSparkles, X } from "lucide-react";
import AuthControl from "@/components/auth-control";

const tools = [
  { icon: Compass, name: "Explore", detail: "Find answers and ideas" },
  { icon: Search, name: "Research", detail: "Dig deeper into a topic" },
  { icon: FileText, name: "Write", detail: "Create and refine content" },
  { icon: Code2, name: "Code", detail: "Build and debug software" },
  { icon: ImagePlus, name: "Create", detail: "Turn ideas into visuals" }
];

type ConversationRow = { id: string; title: string; updated_at: string };

export default function Home() {
  const [dark, setDark] = useState(true);
  const [message, setMessage] = useState("");
  const [active, setActive] = useState("Chat");
  const [sidebar, setSidebar] = useState(true);
  const [sent, setSent] = useState<string[]>([]);
  const [user, setUser] = useState<User | null>(null);
  const [conversations, setConversations] = useState<ConversationRow[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [mode, setMode] = useState("AX Core");
  const [notice, setNotice] = useState("AX is ready for your ideas.");
  useEffect(() => {
    if (!supabase) return;
    let alive = true;
    supabase.auth.getUser().then(({ data }) => { if (alive) setUser(data.user); });
    const { data: listener } = supabase.auth.onAuthStateChange((_event, session) => {
      if (!alive) return;
      setUser(session?.user ?? null);
      if (!session?.user) { setConversations([]); setCurrentConversationId(null); }
      else { void loadConversations(session.user.id); }
    });
    return () => { alive = false; listener.subscription.unsubscribe(); };
  }, []);

  async function loadConversations(userId: string) {
    if (!supabase) return;
    const { data, error } = await supabase.from("ax_conversations").select("id,title,updated_at").eq("user_id", userId).order("updated_at", { ascending: false });
    if (!error && data) setConversations(data as ConversationRow[]);
  }

  async function openConversation(conversation: ConversationRow) {
    if (!supabase || !user) return;
    const { data, error } = await supabase.from("ax_messages").select("content,role").eq("conversation_id", conversation.id).eq("user_id", user.id).order("created_at", { ascending: true });
    if (error) { setNotice("Could not load this conversation. Please try again."); return; }
    setCurrentConversationId(conversation.id);
    setSent((data ?? []).filter(row => row.role === "user").map(row => row.content));
    setActive("Chat");
    setNotice("Your saved conversation is open. AX responses are not connected yet.");
  }

  async function send() {
    const content = message.trim();
    if (!content || saving) return;
    setMessage("");
    setSent(previous => [...previous, content]);
    setNotice("Connect the AX model backend to enable live responses.");
    if (!supabase || !user) return;
    setSaving(true);
    try {
      let conversationId = currentConversationId;
      if (!conversationId) {
        const title = content.length > 48 ? content.slice(0, 48).trimEnd() + "…" : content;
        const { data, error } = await supabase.from("ax_conversations").insert({ user_id: user.id, title }).select("id,title,updated_at").single();
        if (error) throw error;
        conversationId = data.id;
        setCurrentConversationId(conversationId);
        setConversations(previous => [data as ConversationRow, ...previous]);
      }
      const { error: messageError } = await supabase.from("ax_messages").insert({ conversation_id: conversationId, user_id: user.id, role: "user", content });
      if (messageError) throw messageError;
      await supabase.from("ax_conversations").update({ updated_at: new Date().toISOString() }).eq("id", conversationId);
      await loadConversations(user.id);
    } catch {
      setNotice("Message shown, but saving failed. Check your Supabase tables and account permissions.");
    } finally { setSaving(false); }
  }
  return (
    <main className={dark ? "shell dark" : "shell light"}>
      <aside className={sidebar ? "sidebar" : "sidebar hidden"}>
        <div className="brand"><div className="brand-mark">A<span>X</span></div><span className="brand-name">AX <small>INTELLIGENCE</small></span><button className="icon-btn close-sidebar" onClick={() => setSidebar(false)} aria-label="Close sidebar"><X size={17}/></button></div>
        <button className="new-chat" onClick={() => {setSent([]);setCurrentConversationId(null);setActive("Chat");setNotice("A fresh conversation. What's on your mind?");}}><Plus size={17}/> New conversation <span>⌘ K</span></button>
        <div className="side-label">WORKSPACE</div>
        {["Chat", "Discover", "Library"].map((item, i) => <button key={item} className={active === item ? "nav-item selected" : "nav-item"} onClick={() => setActive(item)}>{i===0?<MessageSquare size={17}/>:i===1?<Compass size={17}/>:<FileText size={17}/>} {item}</button>)}
        {user && <><div className="side-label">RECENT CONVERSATIONS</div><div className="conversation-history">{conversations.length === 0 ? <small className="muted">Your saved chats will appear here.</small> : conversations.map(item => <button key={item.id} className={currentConversationId === item.id ? "nav-item selected" : "nav-item"} title={item.title} onClick={() => void openConversation(item)}><MessageSquare size={15}/><span>{item.title}</span></button>)}</div></>}
        <div className="side-label tools-label">AI TOOLS</div>
        {tools.map(({icon: Icon,name,detail}) => <button key={name} className={active === name ? "tool-item selected" : "tool-item"} onClick={() => {setActive(name);setNotice(detail + ". Tell AX what you want to do.");}}><span className="tool-icon"><Icon size={16}/></span><span>{name}</span></button>)}
        <div className="sidebar-bottom"><div className="plan-card"><div className="plan-top"><Sparkles size={15}/> AX Free</div><p>Your workspace is just getting started.</p><div className="plan-line"><span/></div><small>Free foundation · Provider connection pending</small></div><button className="profile"><div className="avatar">A</div><span><b>AX Workspace</b><small>Free plan</small></span><ChevronDown size={15}/></button></div>
      </aside>
      <section className="main-panel">
        <header className="topbar"><div className="top-left">{!sidebar && <button className="icon-btn" onClick={() => setSidebar(true)} aria-label="Open sidebar"><Menu size={19}/></button>}<span className="breadcrumb">{active}</span><span className="slash">/</span><span className="muted">Workspace</span></div><div className="top-actions"><AuthControl/><span className="status"><i/> Systems ready</span><button className="icon-btn theme-toggle" onClick={() => setDark(!dark)} aria-label="Toggle theme">{dark?<Sun size={17}/>:<Moon size={17}/>}</button><div className="top-avatar">A</div></div></header>
        <div className="content">
          <div className="intro"><div className="eyebrow"><span className="eyebrow-line"/> YOUR INTELLIGENCE, AMPLIFIED</div><h1>Make room for<br/><span>what's possible.</span></h1><p>Think clearly. Create boldly. Get more done.<br className="desktop-break"/> One workspace for everything on your mind.</p></div>
          <div className="composer-wrap"><div className="composer"><textarea value={message} onChange={e=>setMessage(e.target.value)} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();send();}}} placeholder="Ask AX anything, or tell it what you're working on..." rows={2}/><div className="composer-footer"><div className="composer-tools"><button className="round-tool" aria-label="Attach file" onClick={()=>setNotice("File uploads will be enabled in the next build.")}><Paperclip size={17}/></button><button className="mode-select" onClick={()=>setMode(mode==="AX Core"?"AX Reasoning":"AX Core")}><Sparkles size={14}/>{mode}<ChevronDown size={13}/></button></div><div className="composer-actions"><button className="round-tool" aria-label="Voice input" onClick={()=>setNotice("Voice input will be connected in a later build.")}><AudioLines size={17}/></button><button className="send-btn" onClick={send} disabled={saving} aria-label="Send message"><ArrowUp size={18}/></button></div></div></div><div className="composer-hint">AX can make mistakes. Check important information.</div></div>
          {sent.length>0 && <div className="conversation"><div className="conversation-label">YOUR MESSAGE</div>{sent.map((s,i)=><div className="user-message" key={i}>{s}</div>)}<div className="system-note"><Sparkles size={16}/>{notice}</div></div>}
          {sent.length===0 && <><div className="section-heading"><span>START WITH A DIRECTION</span><span className="section-caption">A little inspiration</span></div><div className="tool-grid">{tools.slice(0,4).map(({icon:Icon,name,detail},i)=><button className="suggestion" key={name} onClick={()=>{setActive(name);setMessage(name==="Code"?"Help me build a clean, modern web application.":name==="Write"?"Help me write something compelling.":name==="Research"?"Research this topic for me: ":"Help me explore an idea: ");}}><div className={"suggestion-icon tone-"+i}><Icon size={18}/></div><b>{name}</b><span>{detail}</span><span className="suggestion-arrow">↗</span></button>)}</div><div className="bottom-note"><div className="note-icon"><WandSparkles size={16}/></div><div><b>A single space. Many possibilities.</b><span>Chat, research, write, code and create — all from AX.</span></div><Globe2 size={17} className="note-globe"/></div></>}
          <div className="notice">{notice}</div>
        </div>
        <footer className="footer"><span>AX INTELLIGENCE</span><span>BUILT FOR WHAT'S NEXT <span className="footer-dot">•</span> 2026</span></footer>
      </section>
    </main>
  );
}