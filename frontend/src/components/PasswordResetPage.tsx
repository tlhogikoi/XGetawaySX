import { FormEvent, useState } from "react";
import { ArrowRight, KeyRound, ShieldCheck } from "lucide-react";

const API = (import.meta as ImportMeta & { env: Record<string, string | undefined> }).env.VITE_API_BASE_URL ?? "";

export default function PasswordResetPage({ confirm = false }: { confirm?: boolean }) {
  const params = new URLSearchParams(window.location.search);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError(""); setNotice("");
    try {
      const endpoint = confirm ? "/api/v1/accounts/password-reset/confirm/" : "/api/v1/accounts/password-reset/";
      const payload = confirm
        ? { uid: params.get("uid") ?? "", token: params.get("token") ?? "", password }
        : { email };
      if (confirm && password !== confirmPassword) throw new Error("The passwords do not match.");
      const response = await fetch(`${API}${endpoint}`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || Object.values(data).flat().join(" ") || "Please check your details and try again.");
      setNotice(data.detail);
      if (!confirm) setEmail("");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Something went wrong. Please try again.");
    } finally { setBusy(false); }
  }

  return <main className="customer-account-shell">
    <header className="account-topbar"><a href="/" className="account-wordmark"><span>X</span>GETAWAYS<span>X</span></a><a href="/account" className="account-back">Back to sign in <ArrowRight size={15}/></a></header>
    <section className="account-reset-layout">
      <form className="account-auth-card" onSubmit={submit}>
        <div className="account-auth-heading"><KeyRound size={21}/><div><p className="eyebrow">ACCOUNT SECURITY</p><h2>{confirm ? "Choose a new password" : "Forgot your password?"}</h2></div></div>
        <p className="account-reset-copy">{confirm ? "Choose a strong new password to secure your XGetawaySX account." : "Enter the email address linked to your account. If it exists, we will send you a secure reset link."}</p>
        {notice && <p className="account-notice" role="status">{notice}</p>}
        {error && <p className="account-error" role="alert">{error}</p>}
        {!confirm && <label>Email address<input type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label>}
        {confirm && <><label>New password<input type="password" autoComplete="new-password" minLength={8} value={password} onChange={e=>setPassword(e.target.value)} required/></label><label>Confirm new password<input type="password" autoComplete="new-password" minLength={8} value={confirmPassword} onChange={e=>setConfirmPassword(e.target.value)} required/></label></>}
        <button className="account-submit" disabled={busy}>{busy ? "Please wait…" : confirm ? "Reset password" : "Send reset link"} <ArrowRight size={17}/></button>
        <div className="account-trust"><ShieldCheck size={16}/> Secure password recovery for your account.</div>
      </form>
    </section>
    <footer className="account-footer"><a href="/account">Back to XGetawaySX account</a><span>TRAVEL THROUGH US.</span></footer>
  </main>;
}
