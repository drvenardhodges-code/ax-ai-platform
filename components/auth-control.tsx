"use client";

import { FormEvent, useEffect, useState } from "react";
import type { User } from "@supabase/supabase-js";
import { supabase } from "@/lib/supabase/client";

export default function AuthControl() {
  const [user, setUser] = useState<User | null>(null);
  const [open, setOpen] = useState(false);
  const [signup, setSignup] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!supabase) return;
    supabase.auth.getUser().then(({ data }) => setUser(data.user));
    const { data: listener } = supabase.auth.onAuthStateChange((_event, session) => setUser(session?.user ?? null));
    return () => listener.subscription.unsubscribe();
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!supabase) { setMessage("Supabase environment variables are missing."); return; }
    setBusy(true);
    setMessage("");
    const result = signup
      ? await supabase.auth.signUp({ email, password })
      : await supabase.auth.signInWithPassword({ email, password });
    setBusy(false);
    if (result.error) { setMessage(result.error.message); return; }
    if (signup && !result.data.session) setMessage("Check your email to confirm your AX account.");
    else { setMessage("You're signed in."); setOpen(false); }
  }

  async function signOut() {
    if (!supabase) return;
    await supabase.auth.signOut();
    setOpen(false);
  }

  return (
    <div className="auth-control">
      <button className="account-btn" onClick={() => setOpen(!open)}>{user ? (user.email?.split("@")[0] ?? "Account") : "Sign in"}</button>
      {open && <div className="auth-popover">
        <div className="auth-heading"><b>{user ? "Your AX account" : signup ? "Create your AX account" : "Welcome back"}</b><button type="button" onClick={() => setOpen(false)} aria-label="Close account panel">×</button></div>
        {user ? <><p className="auth-copy">{user.email}</p><button className="auth-submit" onClick={signOut}>Sign out</button></> : <form onSubmit={submit}>
          <p className="auth-copy">Save your workspace and keep your conversations together.</p>
          <label>Email<input type="email" autoComplete="email" required value={email} onChange={e => setEmail(e.target.value)} /></label>
          <label>Password<input type="password" autoComplete={signup ? "new-password" : "current-password"} minLength={8} required value={password} onChange={e => setPassword(e.target.value)} /></label>
          <button className="auth-submit" disabled={busy}>{busy ? "Please wait..." : signup ? "Create account" : "Sign in"}</button>
          <button type="button" className="auth-switch" onClick={() => {setSignup(!signup);setMessage("");}}>{signup ? "Already have an account? Sign in" : "New to AX? Create an account"}</button>
          {message && <p className="auth-message">{message}</p>}
        </form>}
      </div>}
    </div>
  );
}
